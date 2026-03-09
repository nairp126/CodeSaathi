"""
Lambda handler for Learning Path API

This handler queues learning path generation requests to SQS for async processing
and retrieves existing paths.

Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7, 5.8, 9.4, 9.7, 12.1, 12.2
"""

import json
import logging
import time
import uuid
import os
from typing import Dict, Any, Optional
from datetime import datetime
import boto3

# X-Ray instrumentation
from xray_instrumentation import xray_recorder, add_annotation, add_metadata

from dynamodb_client import DynamoDBClient

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# SQS client
sqs = boto3.client('sqs')
LEARNING_PATH_QUEUE_URL = os.environ.get('LEARNING_PATH_QUEUE_URL')

# DynamoDB client
dynamodb_client = DynamoDBClient()

SUPPORTED_LANGUAGES = ['hi', 'ta', 'te', 'bn', 'mr', 'gu', 'en']
SKILL_LEVELS = ['beginner', 'intermediate', 'advanced']


def create_response(status_code: int, body: Dict[str, Any]) -> Dict[str, Any]:
    return {
        'statusCode': status_code,
        'headers': {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Headers': 'Content-Type,Authorization',
            'Access-Control-Allow-Methods': 'GET,POST,OPTIONS'
        },
        'body': json.dumps(body)
    }


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """Main Lambda handler for learning path operations"""
    start_time = time.time()
    
    try:
        add_annotation('service', 'learning_path')
        
        http_method = event.get('httpMethod', '')
        path_parameters = event.get('pathParameters') or {}
        
        if http_method == 'POST':
            return handle_generate_path(event, context, start_time)
        elif http_method == 'GET' and 'pathId' in path_parameters:
            return handle_get_path(path_parameters['pathId'], context, start_time)
        else:
            return create_response(404, {
                'error': {
                    'code': 'NOT_FOUND',
                    'message': 'Endpoint not found'
                }
            })
            
    except Exception as e:
        logger.error(f"Unexpected error in lambda_handler: {str(e)}", exc_info=True)
        return create_response(500, {
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An unexpected error occurred',
                'details': str(e)  # Include error details for debugging
            }
        })


def handle_generate_path(event: Dict[str, Any], context: Any, start_time: float) -> Dict[str, Any]:
    """Handle generating a new learning path (async via SQS)"""
    try:
        body = json.loads(event.get('body', '{}'))
        
        # Validate required fields
        required = ['user_id', 'target_skill', 'current_level', 'language']
        missing = [f for f in required if f not in body]
        if missing:
            return create_response(400, {
                'error': {
                    'code': 'VALIDATION_ERROR',
                    'message': f'Missing required fields: {", ".join(missing)}'
                }
            })
        
        user_id = body['user_id']
        target_skill = body['target_skill']
        current_level = body['current_level']
        language = body['language']
        hours_per_week = body.get('hours_per_week', 10)
        
        # Validate inputs
        if current_level not in SKILL_LEVELS:
            return create_response(400, {
                'error': {
                    'code': 'VALIDATION_ERROR',
                    'message': f'Invalid skill level. Must be one of: {", ".join(SKILL_LEVELS)}'
                }
            })
        
        if language not in SUPPORTED_LANGUAGES:
            return create_response(400, {
                'error': {
                    'code': 'VALIDATION_ERROR',
                    'message': f'Unsupported language. Supported: {", ".join(SUPPORTED_LANGUAGES)}'
                }
            })
        
        # Generate path ID
        path_id = str(uuid.uuid4())
        
        logger.info(f"Queuing learning path generation for user {user_id}: {target_skill} ({current_level})")
        
        # Create initial record with "queued" status
        dynamodb_client.save_learning_path({
            'path_id': path_id,
            'user_id': user_id,
            'status': 'queued',
            'target_skill': target_skill,
            'current_level': current_level,
            'language': language,
            'hours_per_week': hours_per_week,
            'created_at': datetime.utcnow().isoformat()
        })
        
        # Send message to SQS for async processing
        message = {
            'path_id': path_id,
            'user_id': user_id,
            'target_skill': target_skill,
            'current_level': current_level,
            'language': language,
            'hours_per_week': hours_per_week
        }
        
        sqs.send_message(
            QueueUrl=LEARNING_PATH_QUEUE_URL,
            MessageBody=json.dumps(message)
        )
        
        latency_ms = (time.time() - start_time) * 1000
        
        # Return 202 Accepted with path_id
        return create_response(202, {
            'data': {
                'path_id': path_id,
                'status': 'queued',
                'message': 'Learning path generation started. Check status using the path_id.'
            },
            'metadata': {
                'latency_ms': latency_ms,
                'request_id': context.aws_request_id if context else None
            }
        })
        
    except json.JSONDecodeError:
        return create_response(400, {
            'error': {
                'code': 'INVALID_JSON',
                'message': 'Request body must be valid JSON'
            }
        })
    except ValueError as e:
        logger.error(f"Validation error: {str(e)}")
        return create_response(400, {
            'error': {
                'code': 'VALIDATION_ERROR',
                'message': str(e)
            }
        })
    except Exception as e:
        logger.error(f"Error queuing learning path: {str(e)}", exc_info=True)
        return create_response(500, {
            'error': {
                'code': 'QUEUE_ERROR',
                'message': 'Failed to queue learning path generation',
                'details': str(e)
            }
        })


def handle_get_path(path_id: str, context: Any, start_time: float) -> Dict[str, Any]:
    """Handle retrieving an existing learning path"""
    try:
        # Get path from DynamoDB
        path_data = dynamodb_client.get_learning_path(path_id)
        
        if not path_data:
            return create_response(404, {
                'error': {
                    'code': 'NOT_FOUND',
                    'message': 'Learning path not found'
                }
            })
        
        latency_ms = (time.time() - start_time) * 1000
        
        return create_response(200, {
            'data': path_data,
            'metadata': {
                'latency_ms': latency_ms,
                'request_id': context.aws_request_id if context else None
            }
        })
        
    except Exception as e:
        logger.error(f"Error retrieving learning path: {str(e)}", exc_info=True)
        return create_response(500, {
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'Failed to retrieve learning path'
            }
        })
