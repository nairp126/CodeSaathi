"""
Lambda handler for Interview Bot API

This handler manages multi-turn technical interview sessions,
including starting interviews, submitting answers, and requesting hints.

Requirements: 7.1, 7.2, 7.3, 7.4, 7.5, 7.6, 7.7, 7.8, 9.4, 9.7, 12.1, 12.2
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

from interview_bot_service import InterviewBotService
from bedrock_client import BedrockClient
from translate_client import TranslateClient
from cache_service import CacheService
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
cache_service = CacheService()
dynamodb_client = DynamoDBClient()
model_selector = ModelSelector()

interview_service = InterviewBotService(
    bedrock_client=bedrock_client,
    translate_client=translate_client,
    dynamodb_client=dynamodb_client,
    cache_service=cache_service,
    model_selector=model_selector
)

SUPPORTED_LANGUAGES = ['hi', 'ta', 'te', 'bn', 'mr', 'gu', 'en']


def create_response(status_code: int, body: Dict[str, Any]) -> Dict[str, Any]:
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
    """Main Lambda handler for interview bot operations"""
    start_time = time.time()
    
    try:
        add_annotation('service', 'interview_bot')
        
        # Parse request
        path = event.get('path', '')
        body = json.loads(event.get('body', '{}'))
        
        # Route to appropriate handler
        if '/start' in path:
            return handle_start_interview(body, context, start_time)
        elif '/answer' in path:
            return handle_submit_answer(body, context, start_time)
        elif '/hint' in path:
            return handle_request_hint(body, context, start_time)
        else:
            return create_response(404, {
                'error': {
                    'code': 'NOT_FOUND',
                    'message': 'Endpoint not found'
                }
            })
            
    except json.JSONDecodeError:
        return create_response(400, {
            'error': {
                'code': 'INVALID_JSON',
                'message': 'Request body must be valid JSON'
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


def handle_start_interview(body: Dict[str, Any], context: Any, start_time: float) -> Dict[str, Any]:
    """Handle starting a new interview"""
    try:
        # Validate required fields
        required = ['user_id', 'topic', 'language']
        missing = [f for f in required if f not in body]
        if missing:
            return create_response(400, {
                'error': {
                    'code': 'VALIDATION_ERROR',
                    'message': f'Missing required fields: {", ".join(missing)}'
                }
            })
        
        user_id = body['user_id']
        topic = body['topic']
        language = body['language']
        skill_level = body.get('skill_level', body.get('difficulty', 'intermediate'))  # Support both names
        
        # Start interview
        response = interview_service.start_interview(
            user_id=user_id,
            topic=topic,
            language=language,
            skill_level=skill_level
        )
        
        latency_ms = (time.time() - start_time) * 1000
        
        # Save to history
        try:
            query_id = str(uuid.uuid4())
            dynamodb_client.save_query_history({
                'query_id': query_id,
                'user_id': user_id,
                'query_type': 'interview_start',
                'topic': topic,
                'language': language,
                'difficulty': difficulty,
                'interview_id': response.interview_id,
                'timestamp': datetime.utcnow().isoformat()
            })
        except Exception as e:
            logger.error(f"Failed to save query history: {str(e)}")
        
        return create_response(200, {
            'data': response.to_dict(),
            'metadata': {
                'latency_ms': latency_ms,
                'request_id': context.aws_request_id if context else None
            }
        })
        
    except ValueError as e:
        return create_response(400, {
            'error': {
                'code': 'VALIDATION_ERROR',
                'message': str(e)
            }
        })


def handle_submit_answer(body: Dict[str, Any], context: Any, start_time: float) -> Dict[str, Any]:
    """Handle submitting an answer"""
    try:
        required = ['interview_id', 'user_id', 'answer']
        missing = [f for f in required if f not in body]
        if missing:
            return create_response(400, {
                'error': {
                    'code': 'VALIDATION_ERROR',
                    'message': f'Missing required fields: {", ".join(missing)}'
                }
            })
        
        response = interview_service.submit_answer(
            interview_id=body['interview_id'],
            user_id=body['user_id'],
            answer=body['answer']
        )
        
        latency_ms = (time.time() - start_time) * 1000
        
        return create_response(200, {
            'data': response.to_dict(),
            'metadata': {
                'latency_ms': latency_ms,
                'request_id': context.aws_request_id if context else None
            }
        })
        
    except ValueError as e:
        return create_response(400, {
            'error': {
                'code': 'VALIDATION_ERROR',
                'message': str(e)
            }
        })


def handle_request_hint(body: Dict[str, Any], context: Any, start_time: float) -> Dict[str, Any]:
    """Handle requesting a hint"""
    try:
        required = ['interview_id', 'user_id']
        missing = [f for f in required if f not in body]
        if missing:
            return create_response(400, {
                'error': {
                    'code': 'VALIDATION_ERROR',
                    'message': f'Missing required fields: {", ".join(missing)}'
                }
            })
        
        # Request hint using the service method
        response = interview_service.submit_answer(
            interview_id=body['interview_id'],
            user_id=body['user_id'],
            answer='',  # Empty answer means hint request
            request_hint=True
        )
        
        latency_ms = (time.time() - start_time) * 1000
        
        # Convert InterviewResponse to dict
        response_dict = response.to_dict()
        
        return create_response(200, {
            'data': response_dict,
            'metadata': {
                'latency_ms': latency_ms,
                'request_id': context.aws_request_id if context else None
            }
        })
        
    except Exception as e:
        logger.error(f"Error generating hint: {str(e)}", exc_info=True)
        return create_response(500, {
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'Failed to generate hint'
            }
        })
