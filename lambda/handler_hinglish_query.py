"""
Lambda handler for Hinglish Query API

This handler receives code-switched queries, validates inputs,
calls HinglishQueryParser, and returns solution with explanation.
Publishes CloudWatch metrics for monitoring.

Requirements: 3.1, 3.4, 9.4, 9.7, 12.1, 12.2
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

from hinglish_query_parser import HinglishQueryParser, SolutionResponse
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
MAX_QUERY_SIZE = 2048  # 2KB


def validate_input(body: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate input schema for Hinglish query request.
    
    Args:
        body: Request body
        
    Returns:
        Validation result with 'valid' boolean and 'errors' list
    """
    errors = []
    
    # Check required fields
    if 'query' not in body:
        errors.append("Missing required field: query")
    elif not isinstance(body['query'], str):
        errors.append("Field 'query' must be a string")
    elif len(body['query']) > MAX_QUERY_SIZE:
        errors.append(f"Query exceeds maximum size of {MAX_QUERY_SIZE} bytes (2KB)")
    elif len(body['query'].strip()) == 0:
        errors.append("Field 'query' cannot be empty")
    
    if 'language' not in body:
        errors.append("Missing required field: language")
    elif not isinstance(body['language'], str):
        errors.append("Field 'language' must be a string")
    elif body['language'] not in SUPPORTED_LANGUAGES:
        errors.append(
            f"Unsupported language: {body['language']}. "
            f"Supported languages: {', '.join(SUPPORTED_LANGUAGES)}"
        )
    
    # Optional user_language validation
    if 'user_language' in body:
        if not isinstance(body['user_language'], str):
            errors.append("Field 'user_language' must be a string")
        elif body['user_language'] not in SUPPORTED_LANGUAGES:
            errors.append(
                f"Unsupported user_language: {body['user_language']}. "
                f"Supported languages: {', '.join(SUPPORTED_LANGUAGES)}"
            )
    
    return {
        'valid': len(errors) == 0,
        'errors': errors
    }


def publish_metrics(
    latency_ms: float,
    cache_hit: bool,
    success: bool,
    model_used: Optional[str] = None
) -> None:
    """
    Publish CloudWatch metrics for monitoring.
    
    Args:
        latency_ms: Request latency in milliseconds
        cache_hit: Whether response was from cache
        success: Whether request succeeded
        model_used: Model used for generation (if applicable)
    """
    try:
        metrics = [
            {
                'MetricName': 'HinglishQueryLatency',
                'Value': latency_ms,
                'Unit': 'Milliseconds',
                'Timestamp': time.time()
            },
            {
                'MetricName': 'HinglishQueryCacheHitRate',
                'Value': 1.0 if cache_hit else 0.0,
                'Unit': 'None',
                'Timestamp': time.time()
            },
            {
                'MetricName': 'HinglishQuerySuccess',
                'Value': 1.0 if success else 0.0,
                'Unit': 'None',
                'Timestamp': time.time()
            }
        ]
        
        if model_used:
            metrics.append({
                'MetricName': f'HinglishQueryModel_{model_used}',
                'Value': 1.0,
                'Unit': 'Count',
                'Timestamp': time.time()
            })
        
        cloudwatch.put_metric_data(
            Namespace='CodeSaathi/HinglishQuery',
            MetricData=metrics
        )
        
        logger.info(f"Published metrics: latency={latency_ms}ms, cache_hit={cache_hit}, success={success}")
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
    Lambda handler for Hinglish query API.
    
    Args:
        event: API Gateway event
        context: Lambda context
        
    Returns:
        API Gateway response
    """
    start_time = time.time()
    
    try:
        # Add X-Ray annotations
        add_annotation('service', 'hinglish_query')
        add_annotation('operation', 'parse_and_solve')
        
        # Log request
        logger.info(f"Received Hinglish query request: {json.dumps(event)}")
        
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
        query = body['query']
        language = body['language']
        user_language = body.get('user_language', language)  # Default to target language
        user_id = body.get('user_id', 'anonymous')  # Extract user_id for query history
        
        # Add metadata
        add_metadata('request', 'language', language)
        add_metadata('request', 'user_language', user_language)
        add_metadata('request', 'query_length', len(query))
        
        # Initialize service
        service = HinglishQueryParser()
        
        # Parse query and generate solution
        logger.info(f"Processing Hinglish query in language {language}")
        
        # First parse the query to extract intent
        with xray_recorder.capture('parse_query'):
            intent = service.parse_query(
                query=query,
                user_language=user_language
            )
        
        # Add intent metadata
        add_metadata('intent', 'programming_task', intent.programming_task)
        add_metadata('intent', 'programming_language', intent.programming_language)
        add_metadata('intent', 'difficulty_level', intent.difficulty_level)
        
        # Then generate solution based on intent
        with xray_recorder.capture('generate_solution'):
            response = service.generate_solution(
                intent=intent,
                language=language
            )
        
        # Add result metadata
        add_annotation('cached', str(response.cached))
        add_annotation('model_used', response.model_used or 'unknown')
        add_metadata('response', 'cached', response.cached)
        add_metadata('response', 'model_used', response.model_used)
        
        # Calculate latency
        latency_ms = (time.time() - start_time) * 1000
        
        # Publish metrics
        with xray_recorder.capture('publish_metrics'):
            publish_metrics(
                latency_ms=latency_ms,
                cache_hit=response.cached,
                success=True,
                model_used=response.model_used
            )
        
        # Save query history
        try:
            with xray_recorder.capture('save_query_history'):
                query_id = str(uuid.uuid4())
                dynamodb_client.save_query_history({
                    'query_id': query_id,
                    'user_id': user_id,
                    'query_type': 'hinglish_query',
                    'query_text': query,
                    'language': language,
                    'model_used': response.model_used,
                    'cached': response.cached,
                    'timestamp': datetime.utcnow().isoformat()
                })
                logger.info(f"Saved query history: {query_id}")
        except Exception as e:
            # Don't fail the request if history save fails
            logger.error(f"Failed to save query history: {str(e)}")
        
        # Return success response
        logger.info(
            f"Successfully processed Hinglish query "
            f"(latency: {latency_ms:.2f}ms, cached: {response.cached}, model: {response.model_used})"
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
        publish_metrics(latency_ms=latency_ms, cache_hit=False, success=False)
        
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
        publish_metrics(latency_ms=latency_ms, cache_hit=False, success=False)
        
        return create_response(500, {
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An unexpected error occurred while processing your request',
                'request_id': context.aws_request_id if context else None
            }
        })
