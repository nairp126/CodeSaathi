"""
Lambda handler for Debug Assistant API

This handler receives error analysis requests, validates inputs,
calls DebugAssistantService, and returns structured JSON responses.
Supports multi-turn conversations and publishes CloudWatch metrics.

Requirements: 2.1, 9.4, 9.7, 12.1, 12.2
"""

import json
import logging
import time
import uuid
from typing import Dict, Any, Optional
from datetime import datetime
import boto3

# X-Ray instrumentation
from xray_instrumentation import xray_recorder, trace_subsegment, add_annotation, add_metadata

from debug_assistant_service import DebugAssistantService, DebugResponse
from dynamodb_client import DynamoDBClient

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# CloudWatch client for metrics
cloudwatch = boto3.client('cloudwatch')

# DynamoDB client for query history
dynamodb_client = DynamoDBClient()

# Supported languages
SUPPORTED_LANGUAGES = ['hi', 'ta', 'te', 'bn', 'mr', 'gu', 'en']

# Input size limits
MAX_CODE_SIZE = 10240  # 10KB
MAX_ERROR_MESSAGE_SIZE = 2048  # 2KB


def validate_input(body: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate input schema for debug request.
    
    Args:
        body: Request body
        
    Returns:
        Validation result with 'valid' boolean and 'errors' list
    """
    errors = []
    
    # Check required fields
    if 'error_message' not in body:
        errors.append("Missing required field: error_message")
    elif not isinstance(body['error_message'], str):
        errors.append("Field 'error_message' must be a string")
    elif len(body['error_message']) > MAX_ERROR_MESSAGE_SIZE:
        errors.append(f"Error message exceeds maximum size of {MAX_ERROR_MESSAGE_SIZE} bytes (2KB)")
    elif len(body['error_message'].strip()) == 0:
        errors.append("Field 'error_message' cannot be empty")
    
    if 'code' not in body:
        errors.append("Missing required field: code")
    elif not isinstance(body['code'], str):
        errors.append("Field 'code' must be a string")
    elif len(body['code']) > MAX_CODE_SIZE:
        errors.append(f"Code exceeds maximum size of {MAX_CODE_SIZE} bytes (10KB)")
    elif len(body['code'].strip()) == 0:
        errors.append("Field 'code' cannot be empty")
    
    if 'language' not in body:
        errors.append("Missing required field: language")
    elif not isinstance(body['language'], str):
        errors.append("Field 'language' must be a string")
    elif body['language'] not in SUPPORTED_LANGUAGES:
        errors.append(
            f"Unsupported language: {body['language']}. "
            f"Supported languages: {', '.join(SUPPORTED_LANGUAGES)}"
        )
    
    if 'user_id' not in body:
        errors.append("Missing required field: user_id")
    elif not isinstance(body['user_id'], str):
        errors.append("Field 'user_id' must be a string")
    elif len(body['user_id'].strip()) == 0:
        errors.append("Field 'user_id' cannot be empty")
    
    # Optional conversation_id validation
    if 'conversation_id' in body:
        if not isinstance(body['conversation_id'], str):
            errors.append("Field 'conversation_id' must be a string")
        elif len(body['conversation_id'].strip()) == 0:
            errors.append("Field 'conversation_id' cannot be empty")
    
    return {
        'valid': len(errors) == 0,
        'errors': errors
    }


def publish_metrics(
    latency_ms: float,
    success: bool,
    multi_turn: bool,
    model_used: Optional[str] = None
) -> None:
    """
    Publish CloudWatch metrics for monitoring.
    
    Args:
        latency_ms: Request latency in milliseconds
        success: Whether request succeeded
        multi_turn: Whether this is a multi-turn conversation
        model_used: Model used for generation (if applicable)
    """
    try:
        metrics = [
            {
                'MetricName': 'DebugAssistantLatency',
                'Value': latency_ms,
                'Unit': 'Milliseconds',
                'Timestamp': time.time()
            },
            {
                'MetricName': 'DebugAssistantSuccess',
                'Value': 1.0 if success else 0.0,
                'Unit': 'None',
                'Timestamp': time.time()
            },
            {
                'MetricName': 'DebugAssistantMultiTurn',
                'Value': 1.0 if multi_turn else 0.0,
                'Unit': 'None',
                'Timestamp': time.time()
            }
        ]
        
        if model_used:
            metrics.append({
                'MetricName': f'DebugAssistantModel_{model_used}',
                'Value': 1.0,
                'Unit': 'Count',
                'Timestamp': time.time()
            })
        
        cloudwatch.put_metric_data(
            Namespace='CodeSaathi/DebugAssistant',
            MetricData=metrics
        )
        
        logger.info(f"Published metrics: latency={latency_ms}ms, success={success}, multi_turn={multi_turn}")
    except Exception as e:
        logger.error(f"Failed to publish metrics: {str(e)}")


def create_response(status_code: int, body: Dict[str, Any]) -> Dict[str, Any]:
    """
    Create API Gateway response.
    
    Args:
        status_code: HTTP status code
        body: Response body
        
    Returns:
        API Gateway response format
    """
    return {
        'statusCode': status_code,
        'headers': {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Headers': 'Content-Type,Authorization',
            'Access-Control-Allow-Methods': 'POST,OPTIONS'
        },
        'body': json.dumps(body)
    }


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Lambda handler for debug assistant API.
    
    Args:
        event: API Gateway event
        context: Lambda context
        
    Returns:
        API Gateway response
    """
    start_time = time.time()
    
    try:
        # Add X-Ray annotations
        add_annotation('service', 'debug_assistant')
        add_annotation('operation', 'analyze_error')
        
        # Log request
        logger.info(f"Received debug assistant request: {json.dumps(event)}")
        
        # Parse request body
        with xray_recorder.capture('parse_request'):
            try:
                body = json.loads(event.get('body', '{}'))
            except json.JSONDecodeError as e:
                logger.error(f"Invalid JSON in request body: {str(e)}")
                return create_response(400, {
                    'error': {
                        'code': 'INVALID_JSON',
                        'message': 'Request body must be valid JSON'
                    }
                })
        
        # Validate input
        with xray_recorder.capture('validate_input'):
            validation = validate_input(body)
            if not validation['valid']:
                logger.warning(f"Input validation failed: {validation['errors']}")
                add_annotation('validation_failed', 'true')
                return create_response(400, {
                    'error': {
                        'code': 'VALIDATION_ERROR',
                        'message': 'Input validation failed',
                        'details': validation['errors']
                    }
                })
        
        # Extract parameters
        error_message = body['error_message']
        code = body['code']
        language = body['language']
        user_id = body['user_id']
        conversation_id = body.get('conversation_id')  # Optional
        
        # Add metadata
        add_metadata('request', 'language', language)
        add_metadata('request', 'user_id', user_id)
        add_metadata('request', 'multi_turn', conversation_id is not None)
        add_annotation('multi_turn', str(conversation_id is not None))
        
        # Initialize service
        service = DebugAssistantService()
        
        # Analyze error
        logger.info(
            f"Analyzing error for user {user_id} in language {language} "
            f"(conversation: {conversation_id or 'new'})"
        )
        with xray_recorder.capture('analyze_error'):
            response = service.analyze_error(
                error_message=error_message,
                code=code,
                language=language,
                user_id=user_id,
                conversation_id=conversation_id
            )
        
        # Add result metadata
        add_annotation('model_used', response.model_used or 'unknown')
        add_metadata('response', 'conversation_id', response.conversation_id)
        add_metadata('response', 'model_used', response.model_used)
        
        # Calculate latency
        latency_ms = (time.time() - start_time) * 1000
        
        # Publish metrics
        with xray_recorder.capture('publish_metrics'):
            publish_metrics(
                latency_ms=latency_ms,
                success=True,
                multi_turn=conversation_id is not None,
                model_used=response.model_used
            )
        
        # Save query history
        try:
            with xray_recorder.capture('save_query_history'):
                query_id = str(uuid.uuid4())
                dynamodb_client.save_query_history({
                    'query_id': query_id,
                    'user_id': user_id,
                    'query_type': 'debug_assistant',
                    'query_text': error_message,
                    'code_snippet': code[:500],  # Save first 500 chars
                    'language': language,
                    'model_used': response.model_used,
                    'conversation_id': response.conversation_id,
                    'timestamp': datetime.utcnow().isoformat()
                })
                logger.info(f"Saved query history: {query_id}")
        except Exception as e:
            # Don't fail the request if history save fails
            logger.error(f"Failed to save query history: {str(e)}")
        
        # Return success response
        logger.info(
            f"Successfully analyzed error "
            f"(latency: {latency_ms:.2f}ms, conversation: {response.conversation_id}, model: {response.model_used})"
        )
        
        return create_response(200, {
            'data': response.to_dict(),
            'metadata': {
                'latency_ms': latency_ms,
                'request_id': context.aws_request_id if context else None
            }
        })
        
    except ValueError as e:
        # Input validation error from service
        logger.error(f"Validation error: {str(e)}")
        add_annotation('error', 'validation_error')
        latency_ms = (time.time() - start_time) * 1000
        publish_metrics(latency_ms=latency_ms, success=False, multi_turn=False)
        
        return create_response(400, {
            'error': {
                'code': 'VALIDATION_ERROR',
                'message': str(e)
            }
        })
        
    except Exception as e:
        # Unexpected error
        logger.error(f"Unexpected error: {str(e)}", exc_info=True)
        add_annotation('error', 'internal_error')
        add_metadata('error', 'exception', str(e))
        latency_ms = (time.time() - start_time) * 1000
        publish_metrics(latency_ms=latency_ms, success=False, multi_turn=False)
        
        return create_response(500, {
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An unexpected error occurred while processing your request',
                'request_id': context.aws_request_id if context else None
            }
        })
