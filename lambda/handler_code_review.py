"""
Lambda handler for Code Review API

This handler receives code review requests, validates inputs,
calls CodeReviewService, and returns structured JSON responses.
Publishes CloudWatch metrics for monitoring.

Requirements: 6.1, 6.2, 6.3, 6.4, 9.4, 9.7, 12.1, 12.2
"""

import json
import logging
import time
import uuid
from typing import Dict, Any, Optional
from datetime import datetime
import boto3

# X-Ray instrumentation
from xray_instrumentation import xray_recorder, add_annotation, add_metadata

from code_review_service import CodeReviewService
from bedrock_client import BedrockClient
from translate_client import TranslateClient
from cache_service import CacheService
from dynamodb_client import DynamoDBClient
from model_selector import ModelSelector

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# CloudWatch client for metrics
cloudwatch = boto3.client('cloudwatch')

# Initialize services
bedrock_client = BedrockClient()
translate_client = TranslateClient()
cache_service = CacheService()
dynamodb_client = DynamoDBClient()
model_selector = ModelSelector()

# Initialize Code Review Service
code_review_service = CodeReviewService(
    bedrock_client=bedrock_client,
    translate_client=translate_client,
    cache_service=cache_service,
    dynamodb_client=dynamodb_client,
    model_selector=model_selector
)

# Supported languages
SUPPORTED_LANGUAGES = ['hi', 'ta', 'te', 'bn', 'mr', 'gu', 'en']
SUPPORTED_PROG_LANGUAGES = ['python', 'javascript', 'java', 'cpp', 'c', 'go', 'rust', 'typescript', 'ruby', 'php']

# Input size limits
MAX_CODE_SIZE = 10240  # 10KB


def validate_input(body: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate input schema for code review request.
    
    Args:
        body: Request body
        
    Returns:
        Validation result with 'valid' boolean and 'errors' list
    """
    errors = []
    
    # Check required fields
    if 'code' not in body:
        errors.append("Missing required field: code")
    elif not isinstance(body['code'], str):
        errors.append("Field 'code' must be a string")
    elif len(body['code']) > MAX_CODE_SIZE:
        errors.append(f"Code exceeds maximum size of {MAX_CODE_SIZE} bytes (10KB)")
    elif len(body['code'].strip()) == 0:
        errors.append("Field 'code' cannot be empty")
    
    if 'programming_language' not in body:
        errors.append("Missing required field: programming_language")
    elif not isinstance(body['programming_language'], str):
        errors.append("Field 'programming_language' must be a string")
    elif body['programming_language'].lower() not in SUPPORTED_PROG_LANGUAGES:
        errors.append(
            f"Unsupported programming language: {body['programming_language']}. "
            f"Supported languages: {', '.join(SUPPORTED_PROG_LANGUAGES)}"
        )
    
    if 'review_language' not in body:
        errors.append("Missing required field: review_language")
    elif not isinstance(body['review_language'], str):
        errors.append("Field 'review_language' must be a string")
    elif body['review_language'] not in SUPPORTED_LANGUAGES:
        errors.append(
            f"Unsupported review language: {body['review_language']}. "
            f"Supported languages: {', '.join(SUPPORTED_LANGUAGES)}"
        )
    
    if 'user_id' not in body:
        errors.append("Missing required field: user_id")
    elif not isinstance(body['user_id'], str):
        errors.append("Field 'user_id' must be a string")
    elif len(body['user_id'].strip()) == 0:
        errors.append("Field 'user_id' cannot be empty")
    
    return {
        'valid': len(errors) == 0,
        'errors': errors
    }


def publish_metrics(
    latency_ms: float,
    success: bool,
    cached: bool,
    model_used: Optional[str] = None
) -> None:
    """
    Publish CloudWatch metrics for monitoring.
    
    Args:
        latency_ms: Request latency in milliseconds
        success: Whether request succeeded
        cached: Whether response was from cache
        model_used: Model used for generation (if applicable)
    """
    try:
        metrics = [
            {
                'MetricName': 'CodeReviewLatency',
                'Value': latency_ms,
                'Unit': 'Milliseconds',
                'Timestamp': time.time()
            },
            {
                'MetricName': 'CodeReviewSuccess',
                'Value': 1.0 if success else 0.0,
                'Unit': 'None',
                'Timestamp': time.time()
            },
            {
                'MetricName': 'CodeReviewCacheHitRate',
                'Value': 1.0 if cached else 0.0,
                'Unit': 'None',
                'Timestamp': time.time()
            }
        ]
        
        if model_used:
            metrics.append({
                'MetricName': f'CodeReviewModel_{model_used}',
                'Value': 1.0,
                'Unit': 'Count',
                'Timestamp': time.time()
            })
        
        cloudwatch.put_metric_data(
            Namespace='CodeSaathi/CodeReview',
            MetricData=metrics
        )
        
        logger.info(f"Published metrics: latency={latency_ms}ms, success={success}, cached={cached}")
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
    Lambda handler for code review API.
    
    Args:
        event: API Gateway event
        context: Lambda context
        
    Returns:
        API Gateway response
    """
    start_time = time.time()
    
    try:
        # Add X-Ray annotations
        add_annotation('service', 'code_review')
        add_annotation('operation', 'review_code')
        
        # Log request
        logger.info(f"Received code review request: {json.dumps(event)}")
        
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
        code = body['code']
        programming_language = body['programming_language'].lower()
        review_language = body['review_language']
        user_id = body['user_id']
        
        # Add metadata
        add_metadata('request', 'programming_language', programming_language)
        add_metadata('request', 'review_language', review_language)
        add_metadata('request', 'user_id', user_id)
        add_metadata('request', 'code_length', len(code))
        
        # Review code
        logger.info(
            f"Reviewing {programming_language} code for user {user_id} "
            f"in language {review_language}"
        )
        with xray_recorder.capture('review_code'):
            response = code_review_service.review_code(
                code=code,
                programming_language=programming_language,
                review_language=review_language,
                user_id=user_id
            )
        
        # Add result metadata
        add_annotation('cached', str(response.cached))
        add_metadata('response', 'cached', response.cached)
        
        # Calculate latency
        latency_ms = (time.time() - start_time) * 1000
        
        # Publish metrics
        with xray_recorder.capture('publish_metrics'):
            publish_metrics(
                latency_ms=latency_ms,
                success=True,
                cached=response.cached
            )
        
        # Save query history
        try:
            with xray_recorder.capture('save_query_history'):
                query_id = str(uuid.uuid4())
                dynamodb_client.save_query_history({
                    'query_id': query_id,
                    'user_id': user_id,
                    'query_type': 'code_review',
                    'code_snippet': code[:500],  # Save first 500 chars
                    'programming_language': programming_language,
                    'review_language': review_language,
                    'cached': response.cached,
                    'timestamp': datetime.utcnow().isoformat()
                })
                logger.info(f"Saved query history: {query_id}")
        except Exception as e:
            # Don't fail the request if history save fails
            logger.error(f"Failed to save query history: {str(e)}")
        
        # Return success response
        logger.info(
            f"Successfully reviewed code "
            f"(latency: {latency_ms:.2f}ms, cached: {response.cached})"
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
        publish_metrics(latency_ms=latency_ms, success=False, cached=False)
        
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
        publish_metrics(latency_ms=latency_ms, success=False, cached=False)
        
        return create_response(500, {
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An unexpected error occurred while processing your request',
                'request_id': context.aws_request_id if context else None
            }
        })
