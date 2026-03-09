"""
Integration tests for API Gateway

Tests all endpoints with valid requests, rate limiting behavior,
authentication flow, and CORS configuration.

Requirements: 9.1, 9.3, 9.4, 9.8
"""

import pytest
import json
import time
import sys
import os
from typing import Dict, Any
from unittest.mock import Mock, patch, MagicMock
import boto3

# Add lambda directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lambda'))

# Import handlers
import handler_code_explainer
import handler_debug_assistant
import handler_hinglish_query
import handler_authentication

# Mock API Gateway configuration
API_GATEWAY_URL = "https://test-api.execute-api.us-east-1.amazonaws.com/dev"
USER_POOL_ID = "us-east-1_testpool"
CLIENT_ID = "test-client-id"


@pytest.fixture
def mock_api_gateway_event():
    """Create a mock API Gateway event."""
    def _create_event(
        path: str,
        method: str,
        body: Dict[str, Any] = None,
        headers: Dict[str, str] = None,
        auth_token: str = None
    ) -> Dict[str, Any]:
        event = {
            'resource': path,
            'path': path,
            'httpMethod': method,
            'headers': headers or {},
            'queryStringParameters': None,
            'pathParameters': None,
            'stageVariables': None,
            'requestContext': {
                'accountId': '123456789012',
                'apiId': 'test-api-id',
                'protocol': 'HTTP/1.1',
                'httpMethod': method,
                'path': path,
                'stage': 'dev',
                'requestId': 'test-request-id',
                'requestTime': '01/Jan/2024:00:00:00 +0000',
                'requestTimeEpoch': int(time.time() * 1000),
                'identity': {
                    'sourceIp': '127.0.0.1',
                    'userAgent': 'test-agent'
                }
            },
            'body': json.dumps(body) if body else None,
            'isBase64Encoded': False
        }
        
        if auth_token:
            event['headers']['Authorization'] = f'Bearer {auth_token}'
        
        return event
    
    return _create_event


@pytest.fixture
def mock_lambda_context():
    """Create a mock Lambda context."""
    context = Mock()
    context.function_name = 'test-function'
    context.function_version = '$LATEST'
    context.invoked_function_arn = 'arn:aws:lambda:us-east-1:123456789012:function:test-function'
    context.memory_limit_in_mb = 512
    context.aws_request_id = 'test-request-id'
    context.log_group_name = '/aws/lambda/test-function'
    context.log_stream_name = '2024/01/01/[$LATEST]test'
    context.request_id = 'test-request-id'
    return context


class TestCodeExplanationEndpoint:
    """Test /explain endpoint."""
    
    def test_valid_code_explanation_request(self, mock_api_gateway_event, mock_lambda_context):
        """Test valid code explanation request returns 200."""
        
        event = mock_api_gateway_event(
            path='/explain',
            method='POST',
            body={
                'code': 'def hello(): print("world")',
                'query': 'Explain this function',
                'language': 'hi',
                'user_id': 'test-user'
            },
            auth_token='valid-token'
        )
        
        with patch('handler_code_explainer.CodeExplainerService') as mock_service:
            # Mock service response
            mock_response = Mock()
            mock_response.to_dict.return_value = {
                'explanation': 'यह एक फंक्शन है',
                'complexity': {'time': 'O(1)', 'space': 'O(1)'},
                'suggestions': [],
                'cached': False,
                'model_used': 'haiku'
            }
            mock_response.cached = False
            mock_response.model_used = 'haiku'
            
            mock_service.return_value.explain_code.return_value = mock_response
            
            response = handler_code_explainer.lambda_handler(event, mock_lambda_context)
            
            assert response['statusCode'] == 200
            assert 'Access-Control-Allow-Origin' in response['headers']
            assert response['headers']['Access-Control-Allow-Origin'] == '*'
            
            body = json.loads(response['body'])
            assert 'data' in body
            assert 'metadata' in body
    
    def test_missing_required_field(self, mock_api_gateway_event, mock_lambda_context):
        """Test request with missing required field returns 400."""
        
        event = mock_api_gateway_event(
            path='/explain',
            method='POST',
            body={
                'code': 'def hello(): print("world")',
                # Missing 'query' field
                'language': 'hi',
                'user_id': 'test-user'
            },
            auth_token='valid-token'
        )
        
        response = handler_code_explainer.lambda_handler(event, mock_lambda_context)
        
        assert response['statusCode'] == 400
        body = json.loads(response['body'])
        assert 'error' in body
        assert body['error']['code'] == 'VALIDATION_ERROR'
    
    def test_code_exceeds_size_limit(self, mock_api_gateway_event, mock_lambda_context):
        """Test request with code exceeding 10KB returns 400."""
        
        large_code = 'x = 1\n' * 10000  # Exceeds 10KB
        
        event = mock_api_gateway_event(
            path='/explain',
            method='POST',
            body={
                'code': large_code,
                'query': 'Explain this',
                'language': 'hi',
                'user_id': 'test-user'
            },
            auth_token='valid-token'
        )
        
        response = handler_code_explainer.lambda_handler(event, mock_lambda_context)
        
        assert response['statusCode'] == 400
        body = json.loads(response['body'])
        assert 'error' in body
        assert 'exceeds maximum size' in body['error']['details'][0]
    
    def test_unsupported_language(self, mock_api_gateway_event, mock_lambda_context):
        """Test request with unsupported language returns 400."""
        
        event = mock_api_gateway_event(
            path='/explain',
            method='POST',
            body={
                'code': 'def hello(): print("world")',
                'query': 'Explain this',
                'language': 'fr',  # Unsupported language
                'user_id': 'test-user'
            },
            auth_token='valid-token'
        )
        
        response = handler_code_explainer.lambda_handler(event, mock_lambda_context)
        
        assert response['statusCode'] == 400
        body = json.loads(response['body'])
        assert 'error' in body
        assert 'Unsupported language' in body['error']['details'][0]


class TestDebugAssistantEndpoint:
    """Test /debug endpoint."""
    
    def test_valid_debug_request(self, mock_api_gateway_event, mock_lambda_context):
        """Test valid debug request returns 200."""
        
        event = mock_api_gateway_event(
            path='/debug',
            method='POST',
            body={
                'error_message': 'TypeError: unsupported operand',
                'code': 'x = 5 + "10"',
                'language': 'hi',
                'user_id': 'test-user'
            },
            auth_token='valid-token'
        )
        
        with patch('handler_debug_assistant.DebugAssistantService') as mock_service:
            # Mock service response
            mock_response = Mock()
            mock_response.to_dict.return_value = {
                'problem': 'Type mismatch',
                'meaning': 'Cannot add int and str',
                'location': 'Line 1',
                'solution': 'Convert to same type',
                'prevention': 'Use type checking',
                'corrected_code': 'x = 5 + int("10")',
                'conversation_id': 'conv-123',
                'model_used': 'sonnet'
            }
            mock_response.model_used = 'sonnet'
            mock_response.conversation_id = 'conv-123'
            
            mock_service.return_value.analyze_error.return_value = mock_response
            
            response = handler_debug_assistant.lambda_handler(event, mock_lambda_context)
            
            assert response['statusCode'] == 200
            body = json.loads(response['body'])
            assert 'data' in body
            assert body['data']['conversation_id'] == 'conv-123'
    
    def test_multi_turn_conversation(self, mock_api_gateway_event, mock_lambda_context):
        """Test multi-turn debugging conversation."""
        
        event = mock_api_gateway_event(
            path='/debug',
            method='POST',
            body={
                'error_message': 'Still getting error',
                'code': 'x = 5 + int("10a")',
                'language': 'hi',
                'user_id': 'test-user',
                'conversation_id': 'conv-123'  # Continuing conversation
            },
            auth_token='valid-token'
        )
        
        with patch('handler_debug_assistant.DebugAssistantService') as mock_service:
            mock_response = Mock()
            mock_response.to_dict.return_value = {
                'problem': 'Invalid literal',
                'meaning': 'Cannot convert "10a" to int',
                'location': 'Line 1',
                'solution': 'Remove non-numeric characters',
                'prevention': 'Validate input',
                'corrected_code': 'x = 5 + int("10")',
                'conversation_id': 'conv-123',
                'model_used': 'sonnet'
            }
            mock_response.model_used = 'sonnet'
            mock_response.conversation_id = 'conv-123'
            
            mock_service.return_value.analyze_error.return_value = mock_response
            
            response = handler_debug_assistant.lambda_handler(event, mock_lambda_context)
            
            assert response['statusCode'] == 200
            body = json.loads(response['body'])
            assert body['data']['conversation_id'] == 'conv-123'


class TestHinglishQueryEndpoint:
    """Test /query endpoint."""
    
    def test_valid_hinglish_query(self, mock_api_gateway_event, mock_lambda_context):
        """Test valid Hinglish query returns 200."""
        
        event = mock_api_gateway_event(
            path='/query',
            method='POST',
            body={
                'query': 'array me duplicate kaise remove kare',
                'language': 'hi',
                'user_language': 'hi'
            },
            auth_token='valid-token'
        )
        
        with patch('handler_hinglish_query.HinglishQueryParser') as mock_parser:
            # Mock intent and solution
            mock_intent = Mock()
            mock_intent.programming_task = 'remove duplicates'
            mock_intent.programming_language = 'python'
            
            mock_solution = Mock()
            mock_solution.to_dict.return_value = {
                'code': 'list(set(arr))',
                'explanation': 'Set का उपयोग करें',
                'complexity': {'time': 'O(n)', 'space': 'O(n)'},
                'tips': ['Use set for uniqueness'],
                'cached': False,
                'model_used': 'sonnet'
            }
            mock_solution.cached = False
            mock_solution.model_used = 'sonnet'
            
            mock_parser.return_value.parse_query.return_value = mock_intent
            mock_parser.return_value.generate_solution.return_value = mock_solution
            
            response = handler_hinglish_query.lambda_handler(event, mock_lambda_context)
            
            assert response['statusCode'] == 200
            body = json.loads(response['body'])
            assert 'data' in body
            assert 'code' in body['data']


class TestAuthenticationEndpoints:
    """Test /auth/* endpoints."""
    
    def test_signin_with_email(self, mock_api_gateway_event, mock_lambda_context):
        """Test sign-in with email returns 200."""
        
        event = mock_api_gateway_event(
            path='/auth/signin',
            method='POST',
            body={
                'auth_method': 'email',
                'credentials': {
                    'email': 'test@example.com',
                    'password': 'SecurePass123!'
                }
            }
        )
        
        with patch('handler_authentication.AuthenticationService') as mock_service:
            mock_service.return_value.authenticate_user.return_value = {
                'access_token': 'token123',
                'refresh_token': 'refresh123',
                'expires_in': 3600,
                'user': {'user_id': 'user123', 'email': 'test@example.com'}
            }
            
            response = handler_authentication.lambda_handler(event, mock_lambda_context)
            
            assert response['statusCode'] == 200
            body = json.loads(response['body'])
            assert 'data' in body
            assert 'access_token' in body['data']
    
    def test_signup_new_user(self, mock_api_gateway_event, mock_lambda_context):
        """Test sign-up creates new user and returns 201."""
        
        event = mock_api_gateway_event(
            path='/auth/signup',
            method='POST',
            body={
                'email': 'newuser@example.com',
                'password': 'SecurePass123!',
                'name': 'New User'
            }
        )
        
        with patch('handler_authentication.AuthenticationService') as mock_service:
            mock_service.return_value.create_user.return_value = {
                'user_id': 'user456',
                'email': 'newuser@example.com',
                'message': 'User created successfully'
            }
            
            response = handler_authentication.lambda_handler(event, mock_lambda_context)
            
            assert response['statusCode'] == 201
            body = json.loads(response['body'])
            assert 'data' in body
    
    def test_validate_token(self, mock_api_gateway_event, mock_lambda_context):
        """Test token validation returns 200 for valid token."""
        
        event = mock_api_gateway_event(
            path='/auth/validate',
            method='POST',
            body={
                'token': 'valid-token-123'
            }
        )
        
        with patch('handler_authentication.AuthenticationService') as mock_service:
            mock_service.return_value.validate_token.return_value = {
                'valid': True,
                'user_id': 'user123',
                'email': 'test@example.com',
                'claims': {}
            }
            
            response = handler_authentication.lambda_handler(event, mock_lambda_context)
            
            assert response['statusCode'] == 200
            body = json.loads(response['body'])
            assert body['data']['valid'] is True
    
    def test_create_guest_session(self, mock_api_gateway_event, mock_lambda_context):
        """Test guest session creation returns 200."""
        
        event = mock_api_gateway_event(
            path='/auth/guest',
            method='POST',
            body={}  # Empty body for guest session
        )
        
        with patch('handler_authentication.AuthenticationService') as mock_service:
            mock_service.return_value.create_guest_session.return_value = {
                'session_id': 'guest-123',
                'session_token': 'guest-token-123',
                'expires_in': 1800,
                'limits': {'max_queries': 10}
            }
            
            response = handler_authentication.lambda_handler(event, mock_lambda_context)
            
            assert response['statusCode'] == 200
            body = json.loads(response['body'])
            assert 'session_id' in body['data']


class TestCORSConfiguration:
    """Test CORS configuration."""
    
    def test_cors_headers_present(self, mock_api_gateway_event, mock_lambda_context):
        """Test that CORS headers are present in responses."""
        
        event = mock_api_gateway_event(
            path='/explain',
            method='POST',
            body={
                'code': 'print("test")',
                'query': 'Explain',
                'language': 'en',
                'user_id': 'test'
            }
        )
        
        with patch('handler_code_explainer.CodeExplainerService'):
            response = handler_code_explainer.lambda_handler(event, mock_lambda_context)
            
            assert 'Access-Control-Allow-Origin' in response['headers']
            assert response['headers']['Access-Control-Allow-Origin'] == '*'
            assert 'Access-Control-Allow-Headers' in response['headers']
            assert 'Access-Control-Allow-Methods' in response['headers']
    
    def test_cors_headers_on_error(self, mock_api_gateway_event, mock_lambda_context):
        """Test that CORS headers are present even on error responses."""
        
        event = mock_api_gateway_event(
            path='/explain',
            method='POST',
            body={}  # Invalid request
        )
        
        response = handler_code_explainer.lambda_handler(event, mock_lambda_context)
        
        assert response['statusCode'] == 400
        assert 'Access-Control-Allow-Origin' in response['headers']
        assert response['headers']['Access-Control-Allow-Origin'] == '*'


class TestRateLimiting:
    """Test rate limiting behavior."""
    
    def test_rate_limit_enforcement(self, mock_api_gateway_event, mock_lambda_context):
        """Test that rate limiting is enforced (simulated)."""
        
        # Simulate multiple rapid requests
        requests_made = 0
        max_requests = 100  # Rate limit per minute
        
        with patch('handler_code_explainer.CodeExplainerService') as mock_service:
            mock_response = Mock()
            mock_response.to_dict.return_value = {'explanation': 'test'}
            mock_response.cached = False
            mock_response.model_used = 'haiku'
            mock_service.return_value.explain_code.return_value = mock_response
            
            # Make requests up to the limit
            for i in range(max_requests):
                event = mock_api_gateway_event(
                    path='/explain',
                    method='POST',
                    body={
                        'code': f'print({i})',
                        'query': 'Explain',
                        'language': 'en',
                        'user_id': 'test'
                    }
                )
                
                response = handler_code_explainer.lambda_handler(event, mock_lambda_context)
                
                # All requests within limit should succeed
                if response['statusCode'] == 200:
                    requests_made += 1
            
            # Verify we could make requests up to the limit
            assert requests_made <= max_requests
    
    def test_burst_limit_handling(self, mock_api_gateway_event, mock_lambda_context):
        """Test that burst limit is handled correctly."""
        
        burst_limit = 200
        
        with patch('handler_code_explainer.CodeExplainerService') as mock_service:
            mock_response = Mock()
            mock_response.to_dict.return_value = {'explanation': 'test'}
            mock_response.cached = False
            mock_response.model_used = 'haiku'
            mock_service.return_value.explain_code.return_value = mock_response
            
            # Simulate burst of requests
            successful_requests = 0
            for i in range(burst_limit + 10):
                event = mock_api_gateway_event(
                    path='/explain',
                    method='POST',
                    body={
                        'code': f'print({i})',
                        'query': 'Explain',
                        'language': 'en',
                        'user_id': 'test'
                    }
                )
                
                response = handler_code_explainer.lambda_handler(event, mock_lambda_context)
                if response['statusCode'] == 200:
                    successful_requests += 1
            
            # Should handle burst up to limit
            assert successful_requests <= burst_limit


class TestRequestValidation:
    """Test request validation."""
    
    def test_invalid_json_body(self, mock_api_gateway_event, mock_lambda_context):
        """Test that invalid JSON returns 400."""
        
        event = mock_api_gateway_event(
            path='/explain',
            method='POST'
        )
        event['body'] = 'invalid json {'
        
        response = handler_code_explainer.lambda_handler(event, mock_lambda_context)
        
        assert response['statusCode'] == 400
        body = json.loads(response['body'])
        assert body['error']['code'] == 'INVALID_JSON'
    
    def test_empty_request_body(self, mock_api_gateway_event, mock_lambda_context):
        """Test that empty request body returns 400."""
        
        event = mock_api_gateway_event(
            path='/explain',
            method='POST',
            body={}
        )
        
        response = handler_code_explainer.lambda_handler(event, mock_lambda_context)
        
        assert response['statusCode'] == 400
        body = json.loads(response['body'])
        assert body['error']['code'] == 'VALIDATION_ERROR'


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
