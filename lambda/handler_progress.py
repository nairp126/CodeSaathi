"""
Lambda handler for Progress Tracking API

This handler tracks user progress through learning modules and assessments.

Requirements: 5.5, 5.6, 5.7, 5.8, 9.4, 9.7, 12.1, 12.2
"""

import json
import logging
import time
from typing import Dict, Any
from datetime import datetime
import boto3

# X-Ray instrumentation
from xray_instrumentation import xray_recorder, add_annotation, add_metadata

from learning_path_engine import LearningPathEngine
from bedrock_client import BedrockClient
from translate_client import TranslateClient
from dynamodb_client import DynamoDBClient
from model_selector import ModelSelector

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# CloudWatch client
cloudwatch = boto3.client('cloudwatch')

# Initialize services
bedrock_client = BedrockClient()
translate_client = TranslateClient()
dynamodb_client = DynamoDBClient()
model_selector = ModelSelector()

learning_path_engine = LearningPathEngine(
    bedrock_client=bedrock_client,
    translate_client=translate_client,
    dynamodb_client=dynamodb_client,
    model_selector=model_selector
)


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
    """Main Lambda handler for progress tracking operations"""
    start_time = time.time()
    
    try:
        add_annotation('service', 'progress_tracking')
        
        http_method = event.get('httpMethod', '')
        path_parameters = event.get('pathParameters') or {}
        
        if http_method == 'POST':
            return handle_update_progress(event, context, start_time)
        elif http_method == 'GET' and 'userId' in path_parameters:
            return handle_get_progress(path_parameters['userId'], context, start_time)
        else:
            return create_response(404, {
                'error': {
                    'code': 'NOT_FOUND',
                    'message': 'Endpoint not found'
                }
            })
            
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}", exc_info=True)
        return create_response(500, {
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An unexpected error occurred'
            }
        })


def handle_update_progress(event: Dict[str, Any], context: Any, start_time: float) -> Dict[str, Any]:
    """Handle updating module progress"""
    try:
        body = json.loads(event.get('body', '{}'))
        
        # Validate required fields
        required = ['user_id', 'module_id', 'completed', 'assessment_score']
        missing = [f for f in required if f not in body]
        if missing:
            return create_response(400, {
                'error': {
                    'code': 'VALIDATION_ERROR',
                    'message': f'Missing required fields: {", ".join(missing)}'
                }
            })
        
        user_id = body['user_id']
        module_id = body['module_id']
        completed = body['completed']
        assessment_score = body['assessment_score']
        
        # Validate assessment score
        if not isinstance(assessment_score, (int, float)) or assessment_score < 0 or assessment_score > 100:
            return create_response(400, {
                'error': {
                    'code': 'VALIDATION_ERROR',
                    'message': 'Assessment score must be a number between 0 and 100'
                }
            })
        
        # Update progress
        logger.info(f"Updating progress for user {user_id}, module {module_id}")
        
        result = learning_path_engine.update_progress(
            user_id=user_id,
            module_id=module_id,
            completed=completed,
            assessment_score=assessment_score
        )
        
        latency_ms = (time.time() - start_time) * 1000
        
        return create_response(200, {
            'data': result,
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
        return create_response(400, {
            'error': {
                'code': 'VALIDATION_ERROR',
                'message': str(e)
            }
        })


def handle_get_progress(user_id: str, context: Any, start_time: float) -> Dict[str, Any]:
    """Handle retrieving user progress"""
    try:
        # Get user context which includes progress
        user_context = dynamodb_client.get_user_context(user_id)
        
        if not user_context:
            return create_response(404, {
                'error': {
                    'code': 'NOT_FOUND',
                    'message': 'User progress not found'
                }
            })
        
        # Extract progress information
        progress_data = {
            'user_id': user_id,
            'completed_topics': user_context.get('completed_topics', []),
            'weak_areas': user_context.get('weak_areas', []),
            'skill_level': user_context.get('skill_level', 'beginner'),
            'total_modules_completed': len(user_context.get('completed_topics', [])),
            'last_updated': user_context.get('last_updated', datetime.utcnow().isoformat())
        }
        
        latency_ms = (time.time() - start_time) * 1000
        
        return create_response(200, {
            'data': progress_data,
            'metadata': {
                'latency_ms': latency_ms,
                'request_id': context.aws_request_id if context else None
            }
        })
        
    except Exception as e:
        logger.error(f"Error retrieving progress: {str(e)}", exc_info=True)
        return create_response(500, {
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'Failed to retrieve progress'
            }
        })
