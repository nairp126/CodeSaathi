"""
Unit tests for Lambda handlers

Tests input validation, error response formats, CloudWatch metrics publication,
and integration with services for all Lambda handlers.

Requirements: 9.4, 9.7, 12.1
"""

import json
import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime

# Import handlers
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lambda'))

from handler_code_explainer import (
    lambda_handler as code_explainer_handler,
    validate_input as validate_code_explainer_input,
    publish_metrics as publish_code_explainer_metrics
)
from handler_debug_assistant import (
    lambda_handler as debug_assistant_handler,
    validate_input as validate_debug_input,
    publish_metrics as publish_debug_metrics
)
from handler_hinglish_query import (
    lambda_handler as hinglish_query_handler,
    validate_input as validate_hinglish_input,
    publish_metrics as publish_hinglish_metrics
)
from handler_authentication import (
    lambda_handler as authentication_handler,
    validate_signin_input,
    validate_signup_input,
    validate_token_input,
    publish_metrics as publish_auth_metrics
)


class TestCodeExplainerHandler:
    """Tests for Code Explainer Lambda handler"""
    
    def test_validate_input_success(self):
        """Test successful input validation"""
        body = {
            'code': 'def hello(): pass',
            'query': 'Explain this function',
            'language': 'hi',
            'user_id': 'user123'
        }
        
        result = validate_code_explainer_input(body)
        
        assert result['valid'] is True
        assert len(result['errors']) == 0
    
    def test_validate_input_missing_code(self):
        """Test validation fails when code is missing"""
        body = {
            'query': 'Explain this',
            'language': 'hi',
            'user_id': 'user123'
        }
        
        result = validate_code_explainer_input(body)
        
        assert result['valid'] is False
        assert any('code' in error.lower() for error in result['errors'])
    
    def test_validate_input_code_too_large(self):
        """Test validation fails when code exceeds size limit"""
        body = {
            'code': 'x' * 11000,  # Exceeds 10KB limit
            'query': 'Explain this',
            'language': 'hi',
            'user_id': 'user123'
        }
        
        result = validate_code_explainer_input(body)
        
        assert result['valid'] is False
        assert any('exceeds' in error.lower() for error in result['errors'])
    
    def test_validate_input_unsupported_language(self):
        """Test validation fails for unsupported language"""
        body = {
            'code': 'def hello(): pass',
            'query': 'Explain this',
            'language': 'fr',  # French not supported
            'user_id': 'user123'
        }
        
        result = validate_code_explainer_input(body)
        
        assert result['valid'] is False
        assert any('unsupported language' in error.lower() for error in result['errors'])
    
    def test_validate_input_empty_code(self):
        """Test validation fails for empty code"""
        body = {
            'code': '   ',
            'query': 'Explain this',
            'language': 'hi',
            'user_id': 'user123'
        }
        
        result = validate_code_explainer_input(body)
        
        assert result['valid'] is False
        assert any('empty' in error.lower() for error in result['errors'])
    
    @patch('handler_code_explainer.CodeExplainerService')
    @patch('handler_code_explainer.cloudwatch')
    def test_handler_success(self, mock_cloudwatch, mock_service_class):
        """Test successful code explanation request"""
        # Mock service response
        mock_service = Mock()
        mock_response = Mock()
        mock_response.to_dict.return_value = {
            'explanation': 'This is a function',
            'complexity': 'O(1)',
            'suggestions': None,
            'model_used': 'haiku',
            'cached': False,
            'language': 'hi'
        }
        mock_response.cached = False
        mock_response.model_used = 'haiku'
        mock_service.explain_code.return_value = mock_response
        mock_service_class.return_value = mock_service
        
        # Create event
        event = {
            'body': json.dumps({
                'code': 'def hello(): pass',
                'query': 'Explain this function',
                'language': 'hi',
                'user_id': 'user123'
            })
        }
        context = Mock()
        context.request_id = 'req123'
        
        # Call handler
        response = code_explainer_handler(event, context)
        
        # Verify response
        assert response['statusCode'] == 200
        body = json.loads(response['body'])
        assert 'data' in body
        assert 'metadata' in body
        assert body['data']['explanation'] == 'This is a function'
        
        # Verify service was called
        mock_service.explain_code.assert_called_once()
        
        # Verify metrics were published
        mock_cloudwatch.put_metric_data.assert_called_once()
    
    @patch('handler_code_explainer.CodeExplainerService')
    @patch('handler_code_explainer.cloudwatch')
    def test_handler_validation_error(self, mock_cloudwatch, mock_service_class):
        """Test handler returns 400 for validation errors"""
        event = {
            'body': json.dumps({
                'code': 'def hello(): pass',
                # Missing query field
                'language': 'hi',
                'user_id': 'user123'
            })
        }
        context = Mock()
        
        response = code_explainer_handler(event, context)
        
        assert response['statusCode'] == 400
        body = json.loads(response['body'])
        assert 'error' in body
        assert body['error']['code'] == 'VALIDATION_ERROR'
    
    @patch('handler_code_explainer.CodeExplainerService')
    @patch('handler_code_explainer.cloudwatch')
    def test_handler_invalid_json(self, mock_cloudwatch, mock_service_class):
        """Test handler returns 400 for invalid JSON"""
        event = {
            'body': 'invalid json {'
        }
        context = Mock()
        
        response = code_explainer_handler(event, context)
        
        assert response['statusCode'] == 400
        body = json.loads(response['body'])
        assert body['error']['code'] == 'INVALID_JSON'
    
    @patch('handler_code_explainer.CodeExplainerService')
    @patch('handler_code_explainer.cloudwatch')
    def test_handler_service_error(self, mock_cloudwatch, mock_service_class):
        """Test handler returns 500 for service errors"""
        mock_service = Mock()
        mock_service.explain_code.side_effect = Exception("Service error")
        mock_service_class.return_value = mock_service
        
        event = {
            'body': json.dumps({
                'code': 'def hello(): pass',
                'query': 'Explain this',
                'language': 'hi',
                'user_id': 'user123'
            })
        }
        context = Mock()
        context.request_id = 'req123'
        
        response = code_explainer_handler(event, context)
        
        assert response['statusCode'] == 500
        body = json.loads(response['body'])
        assert body['error']['code'] == 'INTERNAL_ERROR'


class TestDebugAssistantHandler:
    """Tests for Debug Assistant Lambda handler"""
    
    def test_validate_input_success(self):
        """Test successful input validation"""
        body = {
            'error_message': 'NameError: name x is not defined',
            'code': 'print(x)',
            'language': 'hi',
            'user_id': 'user123'
        }
        
        result = validate_debug_input(body)
        
        assert result['valid'] is True
        assert len(result['errors']) == 0
    
    def test_validate_input_with_conversation_id(self):
        """Test validation with optional conversation_id"""
        body = {
            'error_message': 'NameError: name x is not defined',
            'code': 'print(x)',
            'language': 'hi',
            'user_id': 'user123',
            'conversation_id': 'conv123'
        }
        
        result = validate_debug_input(body)
        
        assert result['valid'] is True
    
    def test_validate_input_missing_error_message(self):
        """Test validation fails when error_message is missing"""
        body = {
            'code': 'print(x)',
            'language': 'hi',
            'user_id': 'user123'
        }
        
        result = validate_debug_input(body)
        
        assert result['valid'] is False
        assert any('error_message' in error.lower() for error in result['errors'])
    
    @patch('handler_debug_assistant.DebugAssistantService')
    @patch('handler_debug_assistant.cloudwatch')
    def test_handler_success(self, mock_cloudwatch, mock_service_class):
        """Test successful debug request"""
        mock_service = Mock()
        mock_response = Mock()
        mock_response.to_dict.return_value = {
            'problem': 'Variable not defined',
            'meaning': 'You are using a variable before defining it',
            'location': 'Line 1',
            'fix': 'Define x before using it',
            'prevention': 'Always define variables first',
            'corrected_code': 'x = 5\nprint(x)',
            'conversation_id': 'conv123',
            'model_used': 'sonnet',
            'language': 'hi'
        }
        mock_response.conversation_id = 'conv123'
        mock_response.model_used = 'sonnet'
        mock_service.analyze_error.return_value = mock_response
        mock_service_class.return_value = mock_service
        
        event = {
            'body': json.dumps({
                'error_message': 'NameError: name x is not defined',
                'code': 'print(x)',
                'language': 'hi',
                'user_id': 'user123'
            })
        }
        context = Mock()
        context.request_id = 'req123'
        
        response = debug_assistant_handler(event, context)
        
        assert response['statusCode'] == 200
        body = json.loads(response['body'])
        assert 'data' in body
        assert body['data']['problem'] == 'Variable not defined'
        
        # Verify metrics were published
        mock_cloudwatch.put_metric_data.assert_called_once()


class TestHinglishQueryHandler:
    """Tests for Hinglish Query Lambda handler"""
    
    def test_validate_input_success(self):
        """Test successful input validation"""
        body = {
            'query': 'array me duplicate kaise remove kare',
            'language': 'hi'
        }
        
        result = validate_hinglish_input(body)
        
        assert result['valid'] is True
        assert len(result['errors']) == 0
    
    def test_validate_input_with_user_language(self):
        """Test validation with optional user_language"""
        body = {
            'query': 'array me duplicate kaise remove kare',
            'language': 'hi',
            'user_language': 'en'
        }
        
        result = validate_hinglish_input(body)
        
        assert result['valid'] is True
    
    def test_validate_input_missing_query(self):
        """Test validation fails when query is missing"""
        body = {
            'language': 'hi'
        }
        
        result = validate_hinglish_input(body)
        
        assert result['valid'] is False
        assert any('query' in error.lower() for error in result['errors'])
    
    def test_validate_input_query_too_large(self):
        """Test validation fails when query exceeds size limit"""
        body = {
            'query': 'x' * 3000,  # Exceeds 2KB limit
            'language': 'hi'
        }
        
        result = validate_hinglish_input(body)
        
        assert result['valid'] is False
        assert any('exceeds' in error.lower() for error in result['errors'])
    
    @patch('handler_hinglish_query.HinglishQueryParser')
    @patch('handler_hinglish_query.cloudwatch')
    def test_handler_success(self, mock_cloudwatch, mock_service_class):
        """Test successful Hinglish query request"""
        mock_service = Mock()
        
        # Mock intent
        mock_intent = Mock()
        mock_intent.programming_task = 'Remove duplicates from array'
        mock_intent.programming_language = 'python'
        mock_intent.difficulty_level = 'beginner'
        mock_intent.concepts = ['arrays', 'sets']
        
        # Mock solution response with proper serializable intent
        mock_response = Mock()
        mock_response.to_dict.return_value = {
            'code': 'arr = list(set(arr))',
            'explanation': 'Use set to remove duplicates',
            'complexity': 'O(n)',
            'common_pitfalls': 'Order may not be preserved',
            'intent': {
                'programming_task': 'Remove duplicates from array',
                'programming_language': 'python',
                'difficulty_level': 'beginner',
                'concepts': ['arrays', 'sets']
            },
            'model_used': 'sonnet',
            'cached': False,
            'language': 'hi'
        }
        mock_response.cached = False
        mock_response.model_used = 'sonnet'
        
        mock_service.parse_query.return_value = mock_intent
        mock_service.generate_solution.return_value = mock_response
        mock_service_class.return_value = mock_service
        
        event = {
            'body': json.dumps({
                'query': 'array me duplicate kaise remove kare',
                'language': 'hi'
            })
        }
        context = Mock()
        context.request_id = 'req123'
        
        response = hinglish_query_handler(event, context)
        
        assert response['statusCode'] == 200
        body = json.loads(response['body'])
        assert 'data' in body
        assert body['data']['code'] == 'arr = list(set(arr))'
        
        # Verify metrics were published
        mock_cloudwatch.put_metric_data.assert_called_once()


class TestAuthenticationHandler:
    """Tests for Authentication Lambda handler"""
    
    def test_validate_signin_input_email(self):
        """Test successful sign-in validation for email"""
        body = {
            'auth_method': 'email',
            'credentials': {
                'email': 'user@example.com',
                'password': 'password123'
            }
        }
        
        result = validate_signin_input(body)
        
        assert result['valid'] is True
        assert len(result['errors']) == 0
    
    def test_validate_signin_input_google(self):
        """Test successful sign-in validation for Google OAuth"""
        body = {
            'auth_method': 'google',
            'credentials': {
                'id_token': 'google_token_123'
            }
        }
        
        result = validate_signin_input(body)
        
        assert result['valid'] is True
    
    def test_validate_signin_input_phone(self):
        """Test successful sign-in validation for phone"""
        body = {
            'auth_method': 'phone',
            'credentials': {
                'phone_number': '+919876543210',
                'code': '123456'
            }
        }
        
        result = validate_signin_input(body)
        
        assert result['valid'] is True
    
    def test_validate_signin_input_invalid_method(self):
        """Test validation fails for invalid auth method"""
        body = {
            'auth_method': 'invalid',
            'credentials': {}
        }
        
        result = validate_signin_input(body)
        
        assert result['valid'] is False
        assert any('auth_method' in error.lower() for error in result['errors'])
    
    def test_validate_signup_input_success(self):
        """Test successful sign-up validation"""
        body = {
            'email': 'user@example.com',
            'password': 'password123',
            'name': 'Test User'
        }
        
        result = validate_signup_input(body)
        
        assert result['valid'] is True
        assert len(result['errors']) == 0
    
    def test_validate_signup_input_short_password(self):
        """Test validation fails for short password"""
        body = {
            'email': 'user@example.com',
            'password': 'short',
            'name': 'Test User'
        }
        
        result = validate_signup_input(body)
        
        assert result['valid'] is False
        assert any('8 characters' in error.lower() for error in result['errors'])
    
    def test_validate_signup_input_invalid_email(self):
        """Test validation fails for invalid email"""
        body = {
            'email': 'invalid-email',
            'password': 'password123',
            'name': 'Test User'
        }
        
        result = validate_signup_input(body)
        
        assert result['valid'] is False
        assert any('email' in error.lower() for error in result['errors'])
    
    def test_validate_token_input_success(self):
        """Test successful token validation"""
        body = {
            'token': 'jwt_token_123'
        }
        
        result = validate_token_input(body)
        
        assert result['valid'] is True
    
    def test_validate_token_input_missing_token(self):
        """Test validation fails when token is missing"""
        body = {}
        
        result = validate_token_input(body)
        
        assert result['valid'] is False
        assert any('token' in error.lower() for error in result['errors'])
    
    @patch('handler_authentication.AuthenticationService')
    @patch('handler_authentication.cloudwatch')
    def test_handler_signin_success(self, mock_cloudwatch, mock_service_class):
        """Test successful sign-in request"""
        mock_service = Mock()
        mock_service.authenticate_user.return_value = {
            'token': 'jwt_token_123',
            'user_id': 'user123',
            'email': 'user@example.com'
        }
        mock_service_class.return_value = mock_service
        
        event = {
            'path': '/auth/signin',
            'body': json.dumps({
                'auth_method': 'email',
                'credentials': {
                    'email': 'user@example.com',
                    'password': 'password123'
                }
            })
        }
        context = Mock()
        context.request_id = 'req123'
        
        response = authentication_handler(event, context)
        
        assert response['statusCode'] == 200
        body = json.loads(response['body'])
        assert 'data' in body
        assert body['data']['token'] == 'jwt_token_123'
        
        # Verify metrics were published
        mock_cloudwatch.put_metric_data.assert_called_once()
    
    @patch('handler_authentication.AuthenticationService')
    @patch('handler_authentication.cloudwatch')
    def test_handler_guest_success(self, mock_cloudwatch, mock_service_class):
        """Test successful guest session creation"""
        mock_service = Mock()
        mock_service.create_guest_session.return_value = {
            'session_id': 'guest123',
            'queries_remaining': 10
        }
        mock_service_class.return_value = mock_service
        
        event = {
            'path': '/auth/guest',
            'body': json.dumps({})
        }
        context = Mock()
        
        response = authentication_handler(event, context)
        
        assert response['statusCode'] == 200
        body = json.loads(response['body'])
        assert 'data' in body
        assert body['data']['session_id'] == 'guest123'


class TestMetricsPublication:
    """Tests for CloudWatch metrics publication"""
    
    @patch('handler_code_explainer.cloudwatch')
    def test_publish_code_explainer_metrics(self, mock_cloudwatch):
        """Test metrics are published correctly for code explainer"""
        publish_code_explainer_metrics(
            latency_ms=150.5,
            cache_hit=True,
            success=True,
            model_used='haiku'
        )
        
        mock_cloudwatch.put_metric_data.assert_called_once()
        call_args = mock_cloudwatch.put_metric_data.call_args
        
        assert call_args[1]['Namespace'] == 'CodeSaathi/CodeExplainer'
        metrics = call_args[1]['MetricData']
        
        # Verify all expected metrics are present
        metric_names = [m['MetricName'] for m in metrics]
        assert 'CodeExplanationLatency' in metric_names
        assert 'CodeExplanationCacheHitRate' in metric_names
        assert 'CodeExplanationSuccess' in metric_names
        assert 'CodeExplanationModel_haiku' in metric_names
    
    @patch('handler_debug_assistant.cloudwatch')
    def test_publish_debug_metrics(self, mock_cloudwatch):
        """Test metrics are published correctly for debug assistant"""
        publish_debug_metrics(
            latency_ms=200.0,
            success=True,
            multi_turn=True,
            model_used='sonnet'
        )
        
        mock_cloudwatch.put_metric_data.assert_called_once()
        call_args = mock_cloudwatch.put_metric_data.call_args
        
        assert call_args[1]['Namespace'] == 'CodeSaathi/DebugAssistant'
        metrics = call_args[1]['MetricData']
        
        metric_names = [m['MetricName'] for m in metrics]
        assert 'DebugAssistantLatency' in metric_names
        assert 'DebugAssistantSuccess' in metric_names
        assert 'DebugAssistantMultiTurn' in metric_names
    
    @patch('handler_authentication.cloudwatch')
    def test_publish_auth_metrics(self, mock_cloudwatch):
        """Test metrics are published correctly for authentication"""
        publish_auth_metrics(
            operation='signin',
            success=True,
            latency_ms=100.0,
            auth_method='email'
        )
        
        mock_cloudwatch.put_metric_data.assert_called_once()
        call_args = mock_cloudwatch.put_metric_data.call_args
        
        assert call_args[1]['Namespace'] == 'CodeSaathi/Authentication'
        metrics = call_args[1]['MetricData']
        
        metric_names = [m['MetricName'] for m in metrics]
        assert 'Authentication_Signin' in metric_names
        assert 'Authentication_Signin_Success' in metric_names
        assert 'Authentication_Method_email' in metric_names


class TestErrorResponseFormats:
    """Tests for consistent error response formats"""
    
    @patch('handler_code_explainer.CodeExplainerService')
    @patch('handler_code_explainer.cloudwatch')
    def test_validation_error_format(self, mock_cloudwatch, mock_service_class):
        """Test validation error response format"""
        event = {
            'body': json.dumps({
                'code': 'def hello(): pass'
                # Missing required fields
            })
        }
        context = Mock()
        
        response = code_explainer_handler(event, context)
        
        assert response['statusCode'] == 400
        body = json.loads(response['body'])
        
        # Verify error structure
        assert 'error' in body
        assert 'code' in body['error']
        assert 'message' in body['error']
        assert 'details' in body['error']
        assert isinstance(body['error']['details'], list)
    
    @patch('handler_code_explainer.CodeExplainerService')
    @patch('handler_code_explainer.cloudwatch')
    def test_internal_error_format(self, mock_cloudwatch, mock_service_class):
        """Test internal error response format"""
        mock_service = Mock()
        mock_service.explain_code.side_effect = Exception("Unexpected error")
        mock_service_class.return_value = mock_service
        
        event = {
            'body': json.dumps({
                'code': 'def hello(): pass',
                'query': 'Explain',
                'language': 'hi',
                'user_id': 'user123'
            })
        }
        context = Mock()
        context.request_id = 'req123'
        
        response = code_explainer_handler(event, context)
        
        assert response['statusCode'] == 500
        body = json.loads(response['body'])
        
        # Verify error structure
        assert 'error' in body
        assert body['error']['code'] == 'INTERNAL_ERROR'
        assert 'message' in body['error']
        assert 'request_id' in body['error']
        assert body['error']['request_id'] == 'req123'
    
    def test_cors_headers_present(self):
        """Test CORS headers are present in all responses"""
        event = {
            'body': json.dumps({})
        }
        context = Mock()
        
        response = code_explainer_handler(event, context)
        
        # Verify CORS headers
        assert 'headers' in response
        assert 'Access-Control-Allow-Origin' in response['headers']
        assert response['headers']['Access-Control-Allow-Origin'] == '*'
        assert 'Access-Control-Allow-Headers' in response['headers']
        assert 'Access-Control-Allow-Methods' in response['headers']
