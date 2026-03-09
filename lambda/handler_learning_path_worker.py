"""
Lambda worker for async learning path generation

This worker processes SQS messages to generate learning paths asynchronously,
avoiding API Gateway timeout limitations.

Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7, 5.8
"""

import json
import logging
import uuid
from typing import Dict, Any
from datetime import datetime

from learning_path_engine import LearningPathEngine
from bedrock_client import BedrockClient
from translate_client import TranslateClient
from dynamodb_client import DynamoDBClient
from model_selector import ModelSelector

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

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


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Process SQS messages for learning path generation.
    
    Args:
        event: SQS event with messages
        context: Lambda context
        
    Returns:
        Batch item failures for retry
    """
    batch_item_failures = []
    
    for record in event['Records']:
        try:
            # Parse message
            message_body = json.loads(record['body'])
            path_id = message_body['path_id']
            user_id = message_body['user_id']
            target_skill = message_body['target_skill']
            current_level = message_body['current_level']
            language = message_body['language']
            hours_per_week = message_body.get('hours_per_week', 10)
            
            logger.info(f"Processing learning path generation for {path_id}")
            
            # Update status to processing
            dynamodb_client.save_learning_path({
                'path_id': path_id,
                'user_id': user_id,
                'status': 'processing',
                'target_skill': target_skill,
                'current_level': current_level,
                'language': language,
                'created_at': datetime.utcnow().isoformat()
            })
            
            # Generate learning path
            learning_path = learning_path_engine.generate_path(
                user_id=user_id,
                target_skill=target_skill,
                current_level=current_level,
                language=language,
                hours_per_week=hours_per_week
            )
            
            # Override path_id with the one from the message
            learning_path.path_id = path_id
            
            # Save completed learning path
            path_data = learning_path.to_dict()
            path_data['status'] = 'completed'
            path_data['completed_at'] = datetime.utcnow().isoformat()
            
            dynamodb_client.save_learning_path(path_data)
            
            logger.info(f"Successfully generated learning path {path_id}")
            
            # Save to query history
            try:
                query_id = str(uuid.uuid4())
                dynamodb_client.save_query_history({
                    'query_id': query_id,
                    'user_id': user_id,
                    'query_type': 'learning_path_generation',
                    'target_skill': target_skill,
                    'current_level': current_level,
                    'language': language,
                    'path_id': path_id,
                    'timestamp': datetime.utcnow().isoformat()
                })
            except Exception as e:
                logger.error(f"Failed to save query history: {str(e)}")
            
        except Exception as e:
            logger.error(f"Error processing message: {str(e)}", exc_info=True)
            
            # Mark as failed for retry
            batch_item_failures.append({
                'itemIdentifier': record['messageId']
            })
            
            # Update status to failed
            try:
                if 'path_id' in locals():
                    dynamodb_client.save_learning_path({
                        'path_id': path_id,
                        'user_id': user_id,
                        'status': 'failed',
                        'error': str(e),
                        'failed_at': datetime.utcnow().isoformat()
                    })
            except Exception as update_error:
                logger.error(f"Failed to update error status: {str(update_error)}")
    
    return {
        'batchItemFailures': batch_item_failures
    }
