"""
Lambda handler for Query History API

This handler retrieves query history for authenticated users.
"""

import json
import logging
import os
from typing import Dict, Any
import boto3

from dynamodb_client import DynamoDBClient

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# DynamoDB client
dynamodb_client = DynamoDBClient()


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
            'Access-Control-Allow-Methods': 'GET,OPTIONS'
        },
        'body': json.dumps(body)
    }


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Lambda handler for query history API.
    
    Args:
        event: API Gateway event
        context: Lambda context
        
    Returns:
        API Gateway response
    """
    try:
        # Log request
        logger.info(f"Received query history request: {json.dumps(event)}")
        
        # Get user_id from Cognito authorizer
        user_id = event['requestContext']['authorizer']['claims']['sub']
        
        # Get limit from query parameters
        query_params = event.get('queryStringParameters') or {}
        limit = int(query_params.get('limit', 50))
        
        # Validate limit
        if limit < 1 or limit > 100:
            return create_response(400, {
                'error': {
                    'code': 'VALIDATION_ERROR',
                    'message': 'Limit must be between 1 and 100'
                }
            })
        
        # Retrieve query history
        logger.info(f"Retrieving query history for user {user_id} (limit: {limit})")
        queries = dynamodb_client.get_user_query_history(user_id, limit)
        
        # Return success response
        logger.info(f"Retrieved {len(queries)} queries for user {user_id}")
        
        return create_response(200, {
            'data': {
                'queries': queries
            },
            'metadata': {
                'count': len(queries),
                'request_id': context.aws_request_id if context else None
            }
        })
        
    except Exception as e:
        # Unexpected error
        logger.error(f"Unexpected error: {str(e)}", exc_info=True)
        
        return create_response(500, {
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An unexpected error occurred while retrieving query history',
                'request_id': context.aws_request_id if context else None
            }
        })
