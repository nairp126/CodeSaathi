"""
Lambda handler for Authentication API

This handler manages sign-in, sign-up, token validation, and guest sessions.
Integrates with AuthenticationService and returns JWT tokens.

Requirements: 8.1, 8.4, 8.6, 9.7, 12.2
"""

import json
import logging
import time
import os
from typing import Dict, Any, Optional
import boto3

# X-Ray instrumentation
from xray_instrumentation import xray_recorder, trace_subsegment, add_annotation, add_metadata

from authentication_service import (
    AuthenticationService,
    AuthMethod,
    AuthenticationError,
    InvalidTokenError,
    TokenExpiredError,
    UnauthorizedError
)

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# CloudWatch client for metrics
cloudwatch = boto3.client('cloudwatch')

# Get Cognito configuration from environment variables
USER_POOL_ID = os.environ.get('COGNITO_USER_POOL_ID', '')
CLIENT_ID = os.environ.get('COGNITO_CLIENT_ID', '')
REGION = os.environ.get('AWS_REGION', 'us-east-1')


def validate_signin_input(body: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate input for sign-in request.
    
    Args:
        body: Request body
        
    Returns:
        Validation result with 'valid' boolean and 'errors' list
    """
    errors = []
    
    if 'auth_method' not in body:
        errors.append("Missing required field: auth_method")
    elif body['auth_method'] not in ['email', 'google', 'phone']:
        errors.append(f"Invalid auth_method: {body['auth_method']}. Must be 'email', 'google', or 'phone'")
    
    if 'credentials' not in body:
        errors.append("Missing required field: credentials")
    elif not isinstance(body['credentials'], dict):
        errors.append("Field 'credentials' must be an object")
    else:
        credentials = body['credentials']
        auth_method = body.get('auth_method')
        
        if auth_method == 'email':
            if 'email' not in credentials:
                errors.append("Missing credential: email")
            if 'password' not in credentials:
                errors.append("Missing credential: password")
        elif auth_method == 'google':
            if 'id_token' not in credentials:
                errors.append("Missing credential: id_token")
        elif auth_method == 'phone':
            if 'phone_number' not in credentials:
                errors.append("Missing credential: phone_number")
            if 'code' not in credentials:
                errors.append("Missing credential: code")
    
    return {
        'valid': len(errors) == 0,
        'errors': errors
    }


def validate_signup_input(body: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate input for sign-up request.
    
    Args:
        body: Request body
        
    Returns:
        Validation result with 'valid' boolean and 'errors' list
    """
    errors = []
    
    if 'email' not in body:
        errors.append("Missing required field: email")
    elif not isinstance(body['email'], str) or '@' not in body['email']:
        errors.append("Invalid email format")
    
    if 'password' not in body:
        errors.append("Missing required field: password")
    elif len(body['password']) < 8:
        errors.append("Password must be at least 8 characters")
    
    if 'name' not in body:
        errors.append("Missing required field: name")
    elif not isinstance(body['name'], str) or len(body['name'].strip()) == 0:
        errors.append("Name cannot be empty")
    
    return {
        'valid': len(errors) == 0,
        'errors': errors
    }


def validate_token_input(body: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate input for token validation request.
    
    Args:
        body: Request body
        
    Returns:
        Validation result with 'valid' boolean and 'errors' list
    """
    errors = []
    
    if 'token' not in body:
        errors.append("Missing required field: token")
    elif not isinstance(body['token'], str) or len(body['token'].strip()) == 0:
        errors.append("Token cannot be empty")
    
    return {
        'valid': len(errors) == 0,
        'errors': errors
    }


def publish_metrics(
    operation: str,
    success: bool,
    latency_ms: float,
    auth_method: Optional[str] = None
) -> None:
    """
    Publish CloudWatch metrics for monitoring.
    
    Args:
        operation: Operation type (signin, signup, validate, guest)
        success: Whether operation succeeded
        latency_ms: Request latency in milliseconds
        auth_method: Authentication method used (if applicable)
    """
    try:
        metrics = [
            {
                'MetricName': f'Authentication_{operation.capitalize()}',
                'Value': 1.0,
                'Unit': 'Count',
                'Timestamp': time.time()
            },
            {
                'MetricName': f'Authentication_{operation.capitalize()}_Success',
                'Value': 1.0 if success else 0.0,
                'Unit': 'None',
                'Timestamp': time.time()
            },
            {
                'MetricName': f'Authentication_{operation.capitalize()}_Latency',
                'Value': latency_ms,
                'Unit': 'Milliseconds',
                'Timestamp': time.time()
            }
        ]
        
        if auth_method:
            metrics.append({
                'MetricName': f'Authentication_Method_{auth_method}',
                'Value': 1.0,
                'Unit': 'Count',
                'Timestamp': time.time()
            })
        
        cloudwatch.put_metric_data(
            Namespace='CodeSaathi/Authentication',
            MetricData=metrics
        )
        
        logger.info(f"Published metrics: operation={operation}, success={success}, latency={latency_ms}ms")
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


def handle_signin(service: AuthenticationService, body: Dict[str, Any]) -> Dict[str, Any]:
    """Handle sign-in request."""
    validation = validate_signin_input(body)
    if not validation['valid']:
        return create_response(400, {
            'error': {
                'code': 'VALIDATION_ERROR',
                'message': 'Input validation failed',
                'details': validation['errors']
            }
        })
    
    auth_method = body['auth_method']
    credentials = body['credentials']
    
    try:
        result = service.authenticate_user(auth_method, credentials)
        return create_response(200, {
            'data': result
        })
    except AuthenticationError as e:
        return create_response(401, {
            'error': {
                'code': 'AUTHENTICATION_FAILED',
                'message': str(e)
            }
        })


def handle_signup(service: AuthenticationService, body: Dict[str, Any]) -> Dict[str, Any]:
    """Handle sign-up request."""
    validation = validate_signup_input(body)
    if not validation['valid']:
        return create_response(400, {
            'error': {
                'code': 'VALIDATION_ERROR',
                'message': 'Input validation failed',
                'details': validation['errors']
            }
        })
    
    email = body['email']
    password = body['password']
    name = body['name']
    
    try:
        result = service.create_user(email, password, name)
        return create_response(201, {
            'data': result
        })
    except AuthenticationError as e:
        return create_response(400, {
            'error': {
                'code': 'SIGNUP_FAILED',
                'message': str(e)
            }
        })


def handle_verify(service: AuthenticationService, body: Dict[str, Any]) -> Dict[str, Any]:
    """Handle email verification request."""
    # Validate input
    if 'email' not in body or 'code' not in body:
        return create_response(400, {
            'error': {
                'code': 'VALIDATION_ERROR',
                'message': 'Email and code are required'
            }
        })
    
    email = body['email']
    code = body['code']
    
    try:
        result = service.verify_email(email, code)
        return create_response(200, {
            'data': result
        })
    except AuthenticationError as e:
        return create_response(400, {
            'error': {
                'code': 'VERIFICATION_FAILED',
                'message': str(e)
            }
        })


def handle_validate(service: AuthenticationService, body: Dict[str, Any]) -> Dict[str, Any]:
    """Handle token validation request."""
    validation = validate_token_input(body)
    if not validation['valid']:
        return create_response(400, {
            'error': {
                'code': 'VALIDATION_ERROR',
                'message': 'Input validation failed',
                'details': validation['errors']
            }
        })
    
    token = body['token']
    
    try:
        result = service.validate_token(token)
        return create_response(200, {
            'data': result
        })
    except TokenExpiredError as e:
        return create_response(401, {
            'error': {
                'code': 'TOKEN_EXPIRED',
                'message': 'Token has expired, please refresh'
            }
        })
    except InvalidTokenError as e:
        return create_response(401, {
            'error': {
                'code': 'INVALID_TOKEN',
                'message': 'Invalid authentication token'
            }
        })


def handle_guest(service: AuthenticationService) -> Dict[str, Any]:
    """Handle guest session creation request."""
    try:
        result = service.create_guest_session()
        return create_response(200, {
            'data': result
        })
    except Exception as e:
        return create_response(500, {
            'error': {
                'code': 'GUEST_SESSION_FAILED',
                'message': str(e)
            }
        })


def handle_refresh(service: AuthenticationService, body: Dict[str, Any]) -> Dict[str, Any]:
    """Handle token refresh request."""
    # Validate input
    if 'refresh_token' not in body:
        return create_response(400, {
            'error': {
                'code': 'VALIDATION_ERROR',
                'message': 'Refresh token is required'
            }
        })
    
    refresh_token = body['refresh_token']
    
    try:
        result = service.refresh_token(refresh_token)
        return create_response(200, {
            'data': result
        })
    except AuthenticationError as e:
        return create_response(401, {
            'error': {
                'code': 'REFRESH_FAILED',
                'message': str(e)
            }
        })


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Lambda handler for authentication API.
    
    Supports operations: signin, signup, validate, guest
    
    Args:
        event: API Gateway event
        context: Lambda context
        
    Returns:
        API Gateway response
    """
    start_time = time.time()
    
    try:
        # Add X-Ray annotations
        add_annotation('service', 'authentication')
        
        # Log request
        logger.info(f"Received authentication request: {json.dumps(event)}")
        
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
        
        # Get operation from path or body
        path = event.get('path', '')
        operation = body.get('operation')
        
        # Determine operation from path
        if '/signin' in path or operation == 'signin':
            operation = 'signin'
        elif '/signup' in path or operation == 'signup':
            operation = 'signup'
        elif '/verify' in path or operation == 'verify':
            operation = 'verify'
        elif '/validate' in path or operation == 'validate':
            operation = 'validate'
        elif '/guest' in path or operation == 'guest':
            operation = 'guest'
        elif '/refresh' in path or operation == 'refresh':
            operation = 'refresh'
        else:
            return create_response(400, {
                'error': {
                    'code': 'INVALID_OPERATION',
                    'message': 'Invalid operation. Must be signin, signup, verify, validate, guest, or refresh'
                }
            })
        
        # Add operation annotation
        add_annotation('operation', operation)
        add_metadata('request', 'operation', operation)
        
        # Initialize service
        service = AuthenticationService(
            user_pool_id=USER_POOL_ID,
            client_id=CLIENT_ID,
            region_name=REGION
        )
        
        # Route to appropriate handler
        logger.info(f"Processing {operation} request")
        
        with xray_recorder.capture(f'handle_{operation}'):
            if operation == 'signin':
                response = handle_signin(service, body)
                auth_method = body.get('auth_method')
                add_annotation('auth_method', auth_method or 'unknown')
            elif operation == 'signup':
                response = handle_signup(service, body)
                auth_method = 'email'
                add_annotation('auth_method', 'email')
            elif operation == 'verify':
                response = handle_verify(service, body)
                auth_method = 'email'
                add_annotation('auth_method', 'email')
            elif operation == 'validate':
                response = handle_validate(service, body)
                auth_method = None
            elif operation == 'guest':
                response = handle_guest(service)
                auth_method = 'guest'
                add_annotation('auth_method', 'guest')
            elif operation == 'refresh':
                response = handle_refresh(service, body)
                auth_method = 'refresh'
                add_annotation('auth_method', 'refresh')
        
        # Calculate latency
        latency_ms = (time.time() - start_time) * 1000
        
        # Publish metrics
        success = response['statusCode'] < 400
        add_annotation('success', str(success))
        add_metadata('response', 'status_code', response['statusCode'])
        add_metadata('response', 'latency_ms', latency_ms)
        
        with xray_recorder.capture('publish_metrics'):
            publish_metrics(
                operation=operation,
                success=success,
                latency_ms=latency_ms,
                auth_method=auth_method
            )
        
        logger.info(f"Completed {operation} request (latency: {latency_ms:.2f}ms, success: {success})")
        
        return response
        
    except Exception as e:
        # Unexpected error
        logger.error(f"Unexpected error: {str(e)}", exc_info=True)
        add_annotation('error', 'internal_error')
        add_metadata('error', 'exception', str(e))
        latency_ms = (time.time() - start_time) * 1000
        
        return create_response(500, {
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An unexpected error occurred while processing your request',
                'request_id': context.aws_request_id if context else None
            }
        })
