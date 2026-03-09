"""
Test handler to diagnose Learning Path issues
"""

import json
import logging
import os
import traceback

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """Test handler to check what's failing"""
    
    try:
        logger.info("=== DIAGNOSTIC TEST START ===")
        
        # Check environment variables
        env_vars = {
            'QUERIES_TABLE': os.environ.get('QUERIES_TABLE'),
            'USERS_TABLE': os.environ.get('USERS_TABLE'),
            'CONTEXT_TABLE': os.environ.get('CONTEXT_TABLE'),
        }
        logger.info(f"Environment variables: {env_vars}")
        
        # Check if tables are set
        missing_vars = [k for k, v in env_vars.items() if not v]
        if missing_vars:
            return {
                'statusCode': 500,
                'body': json.dumps({
                    'error': f'Missing environment variables: {missing_vars}',
                    'env_vars': env_vars
                })
            }
        
        # Try importing modules
        logger.info("Testing imports...")
        
        try:
            from bedrock_client import BedrockClient
            logger.info("✓ bedrock_client imported")
        except Exception as e:
            logger.error(f"✗ bedrock_client import failed: {str(e)}")
            return {
                'statusCode': 500,
                'body': json.dumps({'error': f'bedrock_client import failed: {str(e)}'})
            }
        
        try:
            from translate_client import TranslateClient
            logger.info("✓ translate_client imported")
        except Exception as e:
            logger.error(f"✗ translate_client import failed: {str(e)}")
            return {
                'statusCode': 500,
                'body': json.dumps({'error': f'translate_client import failed: {str(e)}'})
            }
        
        try:
            from dynamodb_client import DynamoDBClient
            logger.info("✓ dynamodb_client imported")
        except Exception as e:
            logger.error(f"✗ dynamodb_client import failed: {str(e)}")
            return {
                'statusCode': 500,
                'body': json.dumps({'error': f'dynamodb_client import failed: {str(e)}'})
            }
        
        try:
            from model_selector import ModelSelector
            logger.info("✓ model_selector imported")
        except Exception as e:
            logger.error(f"✗ model_selector import failed: {str(e)}")
            return {
                'statusCode': 500,
                'body': json.dumps({'error': f'model_selector import failed: {str(e)}'})
            }
        
        try:
            from learning_path_engine import LearningPathEngine
            logger.info("✓ learning_path_engine imported")
        except Exception as e:
            logger.error(f"✗ learning_path_engine import failed: {str(e)}")
            return {
                'statusCode': 500,
                'body': json.dumps({'error': f'learning_path_engine import failed: {str(e)}'})
            }
        
        # Try initializing clients
        logger.info("Testing client initialization...")
        
        try:
            bedrock_client = BedrockClient()
            logger.info("✓ BedrockClient initialized")
        except Exception as e:
            logger.error(f"✗ BedrockClient init failed: {str(e)}")
            return {
                'statusCode': 500,
                'body': json.dumps({'error': f'BedrockClient init failed: {str(e)}'})
            }
        
        try:
            translate_client = TranslateClient()
            logger.info("✓ TranslateClient initialized")
        except Exception as e:
            logger.error(f"✗ TranslateClient init failed: {str(e)}")
            return {
                'statusCode': 500,
                'body': json.dumps({'error': f'TranslateClient init failed: {str(e)}'})
            }
        
        try:
            dynamodb_client = DynamoDBClient()
            logger.info("✓ DynamoDBClient initialized")
        except Exception as e:
            logger.error(f"✗ DynamoDBClient init failed: {str(e)}")
            return {
                'statusCode': 500,
                'body': json.dumps({'error': f'DynamoDBClient init failed: {str(e)}'})
            }
        
        try:
            model_selector = ModelSelector()
            logger.info("✓ ModelSelector initialized")
        except Exception as e:
            logger.error(f"✗ ModelSelector init failed: {str(e)}")
            return {
                'statusCode': 500,
                'body': json.dumps({'error': f'ModelSelector init failed: {str(e)}'})
            }
        
        try:
            learning_path_engine = LearningPathEngine(
                bedrock_client=bedrock_client,
                translate_client=translate_client,
                dynamodb_client=dynamodb_client,
                model_selector=model_selector
            )
            logger.info("✓ LearningPathEngine initialized")
        except Exception as e:
            logger.error(f"✗ LearningPathEngine init failed: {str(e)}")
            logger.error(traceback.format_exc())
            return {
                'statusCode': 500,
                'body': json.dumps({
                    'error': f'LearningPathEngine init failed: {str(e)}',
                    'traceback': traceback.format_exc()
                })
            }
        
        logger.info("=== ALL TESTS PASSED ===")
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'status': 'success',
                'message': 'All components initialized successfully',
                'env_vars': env_vars
            })
        }
        
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        logger.error(traceback.format_exc())
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'error': str(e),
                'traceback': traceback.format_exc()
            })
        }
