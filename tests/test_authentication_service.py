"""
Unit tests for Authentication Service.

Tests authentication flows (email, Google OAuth, phone OTP), token validation,
guest sessions, role-based access control, and token refresh functionality.
"""

import pytest
import json
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime, timedelta
from botocore.exceptions import ClientError

# Import the authentication service
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lambda'))

from authentication_service import (
    AuthenticationService,
    AuthenticationError,
    InvalidTokenError,
    TokenExpiredError,
    UnauthorizedError,
    UserRole,
    AuthMethod
)
from cache_service import CacheService


class TestAuthenticationService:
    """Tests for AuthenticationService."""
    
    @pytest.fixture
    def mock_cognito_client(self):
        """Create mock Cognito client."""
        return Mock()
    
    @pytest.fixture
    def mock_cache_service(self):
        """Create mock cache service."""
        cache = Mock(spec=CacheService)
        cache.get.return_value = None
        cache.set.return_value = None
        return cache
    
    @pytest.fixture
    def auth_service(self, mock_cognito_client, mock_cache_service):
        """Create AuthenticationService with mocked dependencies."""
        with patch('authentication_service.boto3.client', return_value=mock_cognito_client):
            service = AuthenticationService(
                user_pool_id="test-pool-id",
                client_id="test-client-id",
                region_name="us-east-1",
                cache_service=mock_cache_service
            )
            service.cognito_client = mock_cognito_client
            return service
    
    # Email/Password Authentication Tests
    
    def test_email_authentication_success(self, auth_service, mock_cognito_client):
        """Test successful email/password authentication."""
        # Mock Cognito responses
        mock_cognito_client.initiate_auth.return_value = {
            'AuthenticationResult': {
                'AccessToken': 'test-access-token',
                'IdToken': 'test-id-token',
                'RefreshToken': 'test-refresh-token',
                'ExpiresIn': 1800
            }
        }
        
        mock_cognito_client.get_user.return_value = {
            'Username': 'user123',
            'UserAttributes': [
                {'Name': 'email', 'Value': 'test@example.com'},
                {'Name': 'email_verified', 'Value': 'true'},
                {'Name': 'custom:role', 'Value': 'free'}
            ]
        }
        
        # Authenticate
        result = auth_service.authenticate_user(
            auth_method='email',
            credentials={'email': 'test@example.com', 'password': 'password123'}
        )
        
        # Verify result
        assert result['access_token'] == 'test-access-token'
        assert result['id_token'] == 'test-id-token'
        assert result['refresh_token'] == 'test-refresh-token'
        assert result['user_id'] == 'user123'
        assert result['email'] == 'test@example.com'
        assert result['role'] == 'free'
        assert result['expires_in'] == 1800
        
        # Verify Cognito was called correctly
        mock_cognito_client.initiate_auth.assert_called_once()
        call_args = mock_cognito_client.initiate_auth.call_args[1]
        assert call_args['AuthFlow'] == 'USER_PASSWORD_AUTH'
        assert call_args['AuthParameters']['USERNAME'] == 'test@example.com'
        assert call_args['AuthParameters']['PASSWORD'] == 'password123'
    
    def test_email_authentication_invalid_credentials(self, auth_service, mock_cognito_client):
        """Test email authentication with invalid credentials."""
        mock_cognito_client.initiate_auth.side_effect = ClientError(
            {'Error': {'Code': 'NotAuthorizedException', 'Message': 'Invalid credentials'}},
            'initiate_auth'
        )
        
        with pytest.raises(AuthenticationError) as exc_info:
            auth_service.authenticate_user(
                auth_method='email',
                credentials={'email': 'test@example.com', 'password': 'wrong'}
            )
        
        assert "Invalid email or password" in str(exc_info.value)
    
    def test_email_authentication_user_not_found(self, auth_service, mock_cognito_client):
        """Test email authentication with non-existent user."""
        mock_cognito_client.initiate_auth.side_effect = ClientError(
            {'Error': {'Code': 'UserNotFoundException', 'Message': 'User not found'}},
            'initiate_auth'
        )
        
        with pytest.raises(AuthenticationError) as exc_info:
            auth_service.authenticate_user(
                auth_method='email',
                credentials={'email': 'nonexistent@example.com', 'password': 'password'}
            )
        
        assert "User not found" in str(exc_info.value)
    
    def test_email_authentication_unconfirmed_user(self, auth_service, mock_cognito_client):
        """Test email authentication with unconfirmed user."""
        mock_cognito_client.initiate_auth.side_effect = ClientError(
            {'Error': {'Code': 'UserNotConfirmedException', 'Message': 'User not confirmed'}},
            'initiate_auth'
        )
        
        with pytest.raises(AuthenticationError) as exc_info:
            auth_service.authenticate_user(
                auth_method='email',
                credentials={'email': 'test@example.com', 'password': 'password'}
            )
        
        assert "not confirmed" in str(exc_info.value)
    
    def test_email_authentication_missing_credentials(self, auth_service):
        """Test email authentication with missing credentials."""
        with pytest.raises(AuthenticationError) as exc_info:
            auth_service.authenticate_user(
                auth_method='email',
                credentials={'email': 'test@example.com'}  # Missing password
            )
        
        assert "Email and password are required" in str(exc_info.value)
    
    # Google OAuth Tests
    
    def test_google_authentication_success(self, auth_service, mock_cognito_client):
        """Test successful Google OAuth authentication."""
        mock_cognito_client.initiate_auth.return_value = {
            'AuthenticationResult': {
                'AccessToken': 'google-access-token',
                'IdToken': 'google-id-token',
                'RefreshToken': 'google-refresh-token',
                'ExpiresIn': 1800
            }
        }
        
        mock_cognito_client.get_user.return_value = {
            'Username': 'google_user123',
            'UserAttributes': [
                {'Name': 'email', 'Value': 'google@example.com'},
                {'Name': 'email_verified', 'Value': 'true'},
                {'Name': 'custom:role', 'Value': 'free'}
            ]
        }
        
        result = auth_service.authenticate_user(
            auth_method='google',
            credentials={'id_token': 'google-oauth-token'}
        )
        
        assert result['access_token'] == 'google-access-token'
        assert result['user_id'] == 'google_user123'
        assert result['email'] == 'google@example.com'
    
    def test_google_authentication_missing_token(self, auth_service):
        """Test Google authentication with missing ID token."""
        with pytest.raises(AuthenticationError) as exc_info:
            auth_service.authenticate_user(
                auth_method='google',
                credentials={}
            )
        
        assert "Google ID token is required" in str(exc_info.value)
    
    def test_google_authentication_failure(self, auth_service, mock_cognito_client):
        """Test Google authentication failure."""
        mock_cognito_client.initiate_auth.side_effect = ClientError(
            {'Error': {'Code': 'InvalidParameterException', 'Message': 'Invalid token'}},
            'initiate_auth'
        )
        
        with pytest.raises(AuthenticationError) as exc_info:
            auth_service.authenticate_user(
                auth_method='google',
                credentials={'id_token': 'invalid-token'}
            )
        
        assert "Google authentication failed" in str(exc_info.value)
    
    # Phone OTP Tests
    
    def test_phone_authentication_success(self, auth_service, mock_cognito_client):
        """Test successful phone OTP authentication."""
        mock_cognito_client.initiate_auth.return_value = {
            'AuthenticationResult': {
                'AccessToken': 'phone-access-token',
                'IdToken': 'phone-id-token',
                'RefreshToken': 'phone-refresh-token',
                'ExpiresIn': 1800
            }
        }
        
        mock_cognito_client.get_user.return_value = {
            'Username': 'phone_user123',
            'UserAttributes': [
                {'Name': 'phone_number', 'Value': '+919876543210'},
                {'Name': 'custom:role', 'Value': 'free'}
            ]
        }
        
        result = auth_service.authenticate_user(
            auth_method='phone',
            credentials={'phone': '+919876543210', 'code': '123456'}
        )
        
        assert result['access_token'] == 'phone-access-token'
        assert result['user_id'] == 'phone_user123'
    
    def test_phone_authentication_invalid_code(self, auth_service, mock_cognito_client):
        """Test phone authentication with invalid verification code."""
        mock_cognito_client.initiate_auth.side_effect = ClientError(
            {'Error': {'Code': 'CodeMismatchException', 'Message': 'Invalid code'}},
            'initiate_auth'
        )
        
        with pytest.raises(AuthenticationError) as exc_info:
            auth_service.authenticate_user(
                auth_method='phone',
                credentials={'phone': '+919876543210', 'code': 'wrong'}
            )
        
        assert "Invalid verification code" in str(exc_info.value)
    
    def test_phone_authentication_expired_code(self, auth_service, mock_cognito_client):
        """Test phone authentication with expired verification code."""
        mock_cognito_client.initiate_auth.side_effect = ClientError(
            {'Error': {'Code': 'ExpiredCodeException', 'Message': 'Code expired'}},
            'initiate_auth'
        )
        
        with pytest.raises(AuthenticationError) as exc_info:
            auth_service.authenticate_user(
                auth_method='phone',
                credentials={'phone': '+919876543210', 'code': '123456'}
            )
        
        assert "Verification code has expired" in str(exc_info.value)
    
    def test_phone_authentication_missing_credentials(self, auth_service):
        """Test phone authentication with missing credentials."""
        with pytest.raises(AuthenticationError) as exc_info:
            auth_service.authenticate_user(
                auth_method='phone',
                credentials={'phone': '+919876543210'}  # Missing code
            )
        
        assert "Phone number and verification code are required" in str(exc_info.value)
    
    # Token Validation Tests
    
    def test_validate_token_success(self, auth_service, mock_cognito_client):
        """Test successful token validation."""
        mock_cognito_client.get_user.return_value = {
            'Username': 'user123',
            'UserAttributes': [
                {'Name': 'email', 'Value': 'test@example.com'},
                {'Name': 'email_verified', 'Value': 'true'},
                {'Name': 'custom:role', 'Value': 'pro'}
            ]
        }
        
        result = auth_service.validate_token('valid-token')
        
        assert result['valid'] is True
        assert result['user_id'] == 'user123'
        assert result['email'] == 'test@example.com'
        assert result['role'] == 'pro'
        assert 'expires_at' in result
    
    def test_validate_token_invalid(self, auth_service, mock_cognito_client):
        """Test validation of invalid token."""
        mock_cognito_client.get_user.side_effect = ClientError(
            {'Error': {'Code': 'NotAuthorizedException', 'Message': 'Invalid token'}},
            'get_user'
        )
        
        with pytest.raises(InvalidTokenError) as exc_info:
            auth_service.validate_token('invalid-token')
        
        assert "Invalid authentication token" in str(exc_info.value)
    
    def test_validate_token_expired(self, auth_service, mock_cognito_client):
        """Test validation of expired token."""
        mock_cognito_client.get_user.side_effect = ClientError(
            {'Error': {'Code': 'ExpiredTokenException', 'Message': 'Token expired'}},
            'get_user'
        )
        
        with pytest.raises(TokenExpiredError) as exc_info:
            auth_service.validate_token('expired-token')
        
        assert "Token expired" in str(exc_info.value)
    
    def test_validate_token_from_cache(self, auth_service, mock_cache_service):
        """Test token validation from cache."""
        cached_data = {
            'valid': True,
            'user_id': 'cached_user',
            'email': 'cached@example.com',
            'role': 'free',
            'expires_at': (datetime.utcnow() + timedelta(minutes=30)).isoformat()
        }
        
        mock_cache_service.get.return_value = json.dumps(cached_data)
        
        result = auth_service.validate_token('cached-token')
        
        assert result['user_id'] == 'cached_user'
        assert result['email'] == 'cached@example.com'
        # Cognito should not be called
        assert not auth_service.cognito_client.get_user.called
    
    # Guest Session Tests
    
    def test_create_guest_session(self, auth_service):
        """Test guest session creation."""
        session = auth_service.create_guest_session()
        
        assert session['session_id'].startswith('guest_')
        assert session['role'] == UserRole.GUEST.value
        assert session['query_limit'] == 10
        assert session['queries_used'] == 0
        assert 'created_at' in session
        assert 'expires_at' in session
    
    def test_get_guest_session(self, auth_service, mock_cache_service):
        """Test retrieving guest session."""
        session_data = {
            'session_id': 'guest_abc123',
            'role': 'guest',
            'query_limit': 10,
            'queries_used': 3,
            'created_at': datetime.utcnow().isoformat(),
            'expires_at': (datetime.utcnow() + timedelta(minutes=30)).isoformat()
        }
        
        mock_cache_service.get.return_value = json.dumps(session_data)
        
        result = auth_service.get_guest_session('guest_abc123')
        
        assert result['session_id'] == 'guest_abc123'
        assert result['queries_used'] == 3
    
    def test_get_guest_session_not_found(self, auth_service, mock_cache_service):
        """Test retrieving non-existent guest session."""
        mock_cache_service.get.return_value = None
        
        result = auth_service.get_guest_session('nonexistent')
        
        assert result is None
    
    def test_increment_guest_queries_success(self, auth_service, mock_cache_service):
        """Test incrementing guest query count."""
        session_data = {
            'session_id': 'guest_abc123',
            'role': 'guest',
            'query_limit': 10,
            'queries_used': 5,
            'created_at': datetime.utcnow().isoformat(),
            'expires_at': (datetime.utcnow() + timedelta(minutes=30)).isoformat()
        }
        
        mock_cache_service.get.return_value = json.dumps(session_data)
        
        result = auth_service.increment_guest_queries('guest_abc123')
        
        assert result is True
        # Verify cache was updated
        mock_cache_service.set.assert_called()
    
    def test_increment_guest_queries_limit_reached(self, auth_service, mock_cache_service):
        """Test incrementing guest queries when limit is reached."""
        session_data = {
            'session_id': 'guest_abc123',
            'role': 'guest',
            'query_limit': 10,
            'queries_used': 10,  # Already at limit
            'created_at': datetime.utcnow().isoformat(),
            'expires_at': (datetime.utcnow() + timedelta(minutes=30)).isoformat()
        }
        
        mock_cache_service.get.return_value = json.dumps(session_data)
        
        result = auth_service.increment_guest_queries('guest_abc123')
        
        assert result is False
    
    def test_increment_guest_queries_session_not_found(self, auth_service, mock_cache_service):
        """Test incrementing queries for non-existent session."""
        mock_cache_service.get.return_value = None
        
        result = auth_service.increment_guest_queries('nonexistent')
        
        assert result is False
    
    # Role-Based Access Control Tests
    
    def test_check_role_access_guest_to_free(self, auth_service):
        """Test guest cannot access free tier features."""
        has_access = auth_service.check_role_access(
            user_role=UserRole.GUEST.value,
            required_role=UserRole.FREE.value
        )
        
        assert has_access is False
    
    def test_check_role_access_free_to_free(self, auth_service):
        """Test free user can access free tier features."""
        has_access = auth_service.check_role_access(
            user_role=UserRole.FREE.value,
            required_role=UserRole.FREE.value
        )
        
        assert has_access is True
    
    def test_check_role_access_free_to_pro(self, auth_service):
        """Test free user cannot access pro features."""
        has_access = auth_service.check_role_access(
            user_role=UserRole.FREE.value,
            required_role=UserRole.PRO.value
        )
        
        assert has_access is False
    
    def test_check_role_access_pro_to_free(self, auth_service):
        """Test pro user can access free tier features."""
        has_access = auth_service.check_role_access(
            user_role=UserRole.PRO.value,
            required_role=UserRole.FREE.value
        )
        
        assert has_access is True
    
    def test_check_role_access_pro_to_pro(self, auth_service):
        """Test pro user can access pro features."""
        has_access = auth_service.check_role_access(
            user_role=UserRole.PRO.value,
            required_role=UserRole.PRO.value
        )
        
        assert has_access is True
    
    # Token Refresh Tests
    
    def test_refresh_token_success(self, auth_service, mock_cognito_client):
        """Test successful token refresh."""
        mock_cognito_client.initiate_auth.return_value = {
            'AuthenticationResult': {
                'AccessToken': 'new-access-token',
                'IdToken': 'new-id-token',
                'ExpiresIn': 1800
            }
        }
        
        mock_cognito_client.get_user.return_value = {
            'Username': 'user123',
            'UserAttributes': [
                {'Name': 'email', 'Value': 'test@example.com'}
            ]
        }
        
        result = auth_service.refresh_token('refresh-token')
        
        assert result['access_token'] == 'new-access-token'
        assert result['id_token'] == 'new-id-token'
        assert result['user_id'] == 'user123'
        
        # Verify correct auth flow was used
        call_args = mock_cognito_client.initiate_auth.call_args[1]
        assert call_args['AuthFlow'] == 'REFRESH_TOKEN_AUTH'
    
    def test_refresh_token_failure(self, auth_service, mock_cognito_client):
        """Test token refresh failure."""
        mock_cognito_client.initiate_auth.side_effect = ClientError(
            {'Error': {'Code': 'NotAuthorizedException', 'Message': 'Invalid refresh token'}},
            'initiate_auth'
        )
        
        with pytest.raises(AuthenticationError) as exc_info:
            auth_service.refresh_token('invalid-refresh-token')
        
        assert "Token refresh failed" in str(exc_info.value)
    
    # Sign Out Tests
    
    def test_sign_out_success(self, auth_service, mock_cognito_client):
        """Test successful sign out."""
        mock_cognito_client.global_sign_out.return_value = {}
        
        result = auth_service.sign_out('access-token')
        
        assert result is True
        mock_cognito_client.global_sign_out.assert_called_once_with(
            AccessToken='access-token'
        )
    
    def test_sign_out_failure(self, auth_service, mock_cognito_client):
        """Test sign out failure."""
        mock_cognito_client.global_sign_out.side_effect = ClientError(
            {'Error': {'Code': 'NotAuthorizedException', 'Message': 'Invalid token'}},
            'global_sign_out'
        )
        
        result = auth_service.sign_out('invalid-token')
        
        assert result is False
    
    # Unsupported Authentication Method Test
    
    def test_unsupported_auth_method(self, auth_service):
        """Test authentication with unsupported method."""
        with pytest.raises(AuthenticationError) as exc_info:
            auth_service.authenticate_user(
                auth_method='unsupported',
                credentials={}
            )
        
        assert "Unsupported authentication method" in str(exc_info.value)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
