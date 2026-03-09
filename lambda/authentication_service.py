"""
Authentication Service with Amazon Cognito integration.

This module provides authentication and authorization services including
email/password, Google OAuth, phone OTP, JWT validation, guest sessions,
and role-based access control.
"""

import json
import logging
import time
import uuid
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
from enum import Enum

import boto3
from botocore.exceptions import ClientError

from cache_service import CacheService, CacheType

logger = logging.getLogger(__name__)


class UserRole(Enum):
    """User subscription tiers."""
    GUEST = "guest"
    FREE = "free"
    PRO = "pro"


class AuthMethod(Enum):
    """Authentication methods."""
    EMAIL = "email"
    GOOGLE = "google"
    PHONE = "phone"


class AuthenticationError(Exception):
    """Base exception for authentication errors."""
    pass


class InvalidTokenError(AuthenticationError):
    """Raised when token is invalid."""
    pass


class TokenExpiredError(AuthenticationError):
    """Raised when token has expired."""
    pass


class UnauthorizedError(AuthenticationError):
    """Raised when user is not authorized for an action."""
    pass


class AuthenticationService:
    """
    Authentication service with Cognito integration.
    
    Provides user authentication via email, Google OAuth, and phone OTP,
    JWT token validation, guest sessions, and role-based access control.
    """
    
    # Guest session limits
    GUEST_QUERY_LIMIT = 10
    GUEST_SESSION_TTL = 1800  # 30 minutes
    
    # Token TTL
    TOKEN_TTL = 1800  # 30 minutes
    
    def __init__(
        self,
        user_pool_id: str,
        client_id: str,
        region_name: str = "us-east-1",
        cache_service: Optional[CacheService] = None
    ):
        """
        Initialize authentication service.
        
        Args:
            user_pool_id: Cognito User Pool ID
            client_id: Cognito App Client ID
            region_name: AWS region
            cache_service: Optional cache service for session management
        """
        self.user_pool_id = user_pool_id
        self.client_id = client_id
        self.region_name = region_name
        
        self.cognito_client = boto3.client(
            'cognito-idp',
            region_name=region_name
        )
        
        self.cache_service = cache_service
        
        logger.info(
            f"Initialized AuthenticationService with pool {user_pool_id}"
        )
    
    def create_user(
        self,
        email: str,
        password: str,
        name: str,
        preferred_language: str = 'en'
    ) -> Dict[str, Any]:
        """
        Create a new user in Cognito User Pool.
        
        Args:
            email: User's email address
            password: User's password
            name: User's full name
            preferred_language: User's preferred language (default: 'en')
        
        Returns:
            User creation response with user details
            {
                'user_id': str,
                'email': str,
                'name': str,
                'email_verified': bool,
                'message': str
            }
        
        Raises:
            AuthenticationError: If user creation fails
        """
        try:
            logger.info(f"Creating new user with email: {email}")
            
            # Create user in Cognito
            response = self.cognito_client.sign_up(
                ClientId=self.client_id,
                Username=email,
                Password=password,
                UserAttributes=[
                    {'Name': 'email', 'Value': email},
                    {'Name': 'name', 'Value': name},
                    {'Name': 'custom:preferred_language', 'Value': preferred_language}
                ]
            )
            
            user_sub = response['UserSub']
            
            logger.info(f"User created successfully: {user_sub}")
            
            return {
                'user_id': user_sub,
                'email': email,
                'name': name,
                'email_verified': False,
                'message': 'User created successfully. Please check your email for verification code.'
            }
            
        except self.cognito_client.exceptions.UsernameExistsException:
            logger.warning(f"User already exists: {email}")
            raise AuthenticationError("User with this email already exists")
        
        except self.cognito_client.exceptions.InvalidPasswordException as e:
            logger.warning(f"Invalid password for user: {email}")
            raise AuthenticationError(f"Invalid password: {str(e)}")
        
        except self.cognito_client.exceptions.InvalidParameterException as e:
            logger.warning(f"Invalid parameter for user creation: {email}")
            raise AuthenticationError(f"Invalid parameter: {str(e)}")
        
        except Exception as e:
            logger.error(f"Failed to create user {email}: {str(e)}", exc_info=True)
            raise AuthenticationError(f"Failed to create user: {str(e)}")
    
    def verify_email(
        self,
        email: str,
        confirmation_code: str
    ) -> Dict[str, Any]:
        """
        Verify user's email with confirmation code from Cognito.
        
        Args:
            email: User's email address
            confirmation_code: 6-digit verification code from email
        
        Returns:
            Verification response with user info
            {
                'user_id': str,
                'email': str,
                'name': str,
                'email_verified': bool,
                'message': str
            }
        
        Raises:
            AuthenticationError: If verification fails
        """
        try:
            logger.info(f"Verifying email for user: {email}")
            
            # Confirm sign up with verification code
            self.cognito_client.confirm_sign_up(
                ClientId=self.client_id,
                Username=email,
                ConfirmationCode=confirmation_code
            )
            
            logger.info(f"Email verified successfully for: {email}")
            
            # Get user attributes
            user_response = self.cognito_client.admin_get_user(
                UserPoolId=self.user_pool_id,
                Username=email
            )
            
            # Extract user attributes
            attributes = {attr['Name']: attr['Value'] for attr in user_response['UserAttributes']}
            
            return {
                'user_id': attributes.get('sub', ''),
                'email': email,
                'name': attributes.get('name', ''),
                'email_verified': True,
                'message': 'Email verified successfully! You can now sign in.'
            }
            
        except self.cognito_client.exceptions.CodeMismatchException:
            logger.warning(f"Invalid verification code for user: {email}")
            raise AuthenticationError("Invalid verification code")
        
        except self.cognito_client.exceptions.ExpiredCodeException:
            logger.warning(f"Expired verification code for user: {email}")
            raise AuthenticationError("Verification code has expired. Please request a new one.")
        
        except self.cognito_client.exceptions.NotAuthorizedException:
            logger.warning(f"User not authorized for verification: {email}")
            raise AuthenticationError("User not authorized")
        
        except Exception as e:
            logger.error(f"Failed to verify email for {email}: {str(e)}", exc_info=True)
            raise AuthenticationError(f"Failed to verify email: {str(e)}")
    
    def authenticate_user(
        self,
        auth_method: str,
        credentials: Dict[str, str]
    ) -> Dict[str, Any]:
        """
        Authenticate user via email, Google OAuth, or phone OTP.
        
        Args:
            auth_method: Authentication method (email, google, phone)
            credentials: Authentication credentials
                - For email: {'email': str, 'password': str}
                - For google: {'id_token': str}
                - For phone: {'phone': str, 'code': str}
        
        Returns:
            Authentication response with JWT tokens and user profile
            {
                'access_token': str,
                'id_token': str,
                'refresh_token': str,
                'user_id': str,
                'email': str,
                'role': str,
                'expires_in': int
            }
        
        Raises:
            AuthenticationError: If authentication fails
        """
        try:
            auth_method_enum = AuthMethod(auth_method.lower())
        except ValueError:
            raise AuthenticationError(
                f"Unsupported authentication method: {auth_method}"
            )
        
        if auth_method_enum == AuthMethod.EMAIL:
            return self._authenticate_email(credentials)
        elif auth_method_enum == AuthMethod.GOOGLE:
            return self._authenticate_google(credentials)
        elif auth_method_enum == AuthMethod.PHONE:
            return self._authenticate_phone(credentials)
        else:
            raise AuthenticationError(
                f"Authentication method not implemented: {auth_method}"
            )
    def verify_email(
        self,
        email: str,
        confirmation_code: str
    ) -> Dict[str, Any]:
        """
        Verify user's email with confirmation code from Cognito.

        Args:
            email: User's email address
            confirmation_code: 6-digit verification code from email

        Returns:
            Authentication response with tokens and user info
            {
                'access_token': str,
                'id_token': str,
                'refresh_token': str,
                'user_id': str,
                'email': str,
                'name': str,
                'role': str,
                'expires_in': int
            }

        Raises:
            AuthenticationError: If verification fails
        """
        try:
            logger.info(f"Verifying email for user: {email}")

            # Confirm sign up with verification code
            self.cognito_client.confirm_sign_up(
                ClientId=self.client_id,
                Username=email,
                ConfirmationCode=confirmation_code
            )

            logger.info(f"Email verified successfully for: {email}")

            # After verification, we need to authenticate the user to get tokens
            # We can't use password here, so we'll return a success message
            # and let the user sign in with their credentials

            # Get user attributes
            user_response = self.cognito_client.admin_get_user(
                UserPoolId=self.user_pool_id,
                Username=email
            )

            # Extract user attributes
            attributes = {attr['Name']: attr['Value'] for attr in user_response['UserAttributes']}

            return {
                'user_id': attributes.get('sub', ''),
                'email': email,
                'name': attributes.get('name', ''),
                'email_verified': True,
                'message': 'Email verified successfully! You can now sign in.'
            }

        except self.cognito_client.exceptions.CodeMismatchException:
            logger.warning(f"Invalid verification code for user: {email}")
            raise AuthenticationError("Invalid verification code")

        except self.cognito_client.exceptions.ExpiredCodeException:
            logger.warning(f"Expired verification code for user: {email}")
            raise AuthenticationError("Verification code has expired. Please request a new one.")

        except self.cognito_client.exceptions.NotAuthorizedException:
            logger.warning(f"User not authorized for verification: {email}")
            raise AuthenticationError("User not authorized")

        except Exception as e:
            logger.error(f"Failed to verify email for {email}: {str(e)}", exc_info=True)
            raise AuthenticationError(f"Failed to verify email: {str(e)}")
    
    def _authenticate_email(
        self,
        credentials: Dict[str, str]
    ) -> Dict[str, Any]:
        """
        Authenticate user with email and password.
        
        Args:
            credentials: {'email': str, 'password': str}
        
        Returns:
            Authentication response
        
        Raises:
            AuthenticationError: If authentication fails
        """
        email = credentials.get('email')
        password = credentials.get('password')
        
        if not email or not password:
            raise AuthenticationError("Email and password are required")
        
        try:
            response = self.cognito_client.initiate_auth(
                ClientId=self.client_id,
                AuthFlow='USER_PASSWORD_AUTH',
                AuthParameters={
                    'USERNAME': email,
                    'PASSWORD': password
                }
            )
            
            # Extract tokens
            auth_result = response['AuthenticationResult']
            access_token = auth_result['AccessToken']
            id_token = auth_result['IdToken']
            refresh_token = auth_result.get('RefreshToken')
            
            # Get user attributes
            try:
                user_info = self._get_user_info(access_token)
            except ClientError as e:
                logger.error(f"Failed to get user info: {e}")
                raise AuthenticationError("Failed to retrieve user information")
            
            # Cache session
            if self.cache_service:
                self._cache_session(user_info['user_id'], access_token)
            
            logger.info(f"User authenticated via email: {email}")
            
            return {
                'access_token': access_token,
                'id_token': id_token,
                'refresh_token': refresh_token,
                'user_id': user_info['user_id'],
                'email': user_info['email'],
                'role': user_info.get('role', UserRole.FREE.value),
                'expires_in': auth_result.get('ExpiresIn', self.TOKEN_TTL)
            }
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            
            if error_code == 'NotAuthorizedException':
                raise AuthenticationError("Invalid email or password")
            elif error_code == 'UserNotFoundException':
                raise AuthenticationError("User not found")
            elif error_code == 'UserNotConfirmedException':
                raise AuthenticationError(
                    "User email not confirmed. Please check your email."
                )
            else:
                logger.error(f"Cognito authentication error: {error_code}")
                raise AuthenticationError(
                    f"Authentication failed: {e.response['Error']['Message']}"
                )
    
    def _authenticate_google(
        self,
        credentials: Dict[str, str]
    ) -> Dict[str, Any]:
        """
        Authenticate user with Google OAuth.
        
        Args:
            credentials: {'id_token': str}
        
        Returns:
            Authentication response
        
        Raises:
            AuthenticationError: If authentication fails
        """
        id_token = credentials.get('id_token')
        
        if not id_token:
            raise AuthenticationError("Google ID token is required")
        
        try:
            # Federated sign-in with Google
            response = self.cognito_client.initiate_auth(
                ClientId=self.client_id,
                AuthFlow='CUSTOM_AUTH',
                AuthParameters={
                    'PROVIDER': 'Google',
                    'ID_TOKEN': id_token
                }
            )
            
            # Extract tokens
            auth_result = response['AuthenticationResult']
            access_token = auth_result['AccessToken']
            id_token_cognito = auth_result['IdToken']
            refresh_token = auth_result.get('RefreshToken')
            
            # Get user attributes
            try:
                user_info = self._get_user_info(access_token)
            except ClientError as e:
                logger.error(f"Failed to get user info: {e}")
                raise AuthenticationError("Failed to retrieve user information")
            
            # Cache session
            if self.cache_service:
                self._cache_session(user_info['user_id'], access_token)
            
            logger.info(f"User authenticated via Google: {user_info['email']}")
            
            return {
                'access_token': access_token,
                'id_token': id_token_cognito,
                'refresh_token': refresh_token,
                'user_id': user_info['user_id'],
                'email': user_info['email'],
                'role': user_info.get('role', UserRole.FREE.value),
                'expires_in': auth_result.get('ExpiresIn', self.TOKEN_TTL)
            }
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            logger.error(f"Google authentication error: {error_code}")
            raise AuthenticationError(
                f"Google authentication failed: {e.response['Error']['Message']}"
            )
    
    def _authenticate_phone(
        self,
        credentials: Dict[str, str]
    ) -> Dict[str, Any]:
        """
        Authenticate user with phone OTP.
        
        Args:
            credentials: {'phone': str, 'code': str}
        
        Returns:
            Authentication response
        
        Raises:
            AuthenticationError: If authentication fails
        """
        phone = credentials.get('phone')
        code = credentials.get('code')
        
        if not phone or not code:
            raise AuthenticationError("Phone number and verification code are required")
        
        try:
            # Verify SMS code
            response = self.cognito_client.initiate_auth(
                ClientId=self.client_id,
                AuthFlow='CUSTOM_AUTH',
                AuthParameters={
                    'USERNAME': phone,
                    'ANSWER': code
                }
            )
            
            # Extract tokens
            auth_result = response['AuthenticationResult']
            access_token = auth_result['AccessToken']
            id_token = auth_result['IdToken']
            refresh_token = auth_result.get('RefreshToken')
            
            # Get user attributes
            try:
                user_info = self._get_user_info(access_token)
            except ClientError as e:
                logger.error(f"Failed to get user info: {e}")
                raise AuthenticationError("Failed to retrieve user information")
            
            # Cache session
            if self.cache_service:
                self._cache_session(user_info['user_id'], access_token)
            
            logger.info(f"User authenticated via phone: {phone}")
            
            return {
                'access_token': access_token,
                'id_token': id_token,
                'refresh_token': refresh_token,
                'user_id': user_info['user_id'],
                'email': user_info.get('email', ''),
                'role': user_info.get('role', UserRole.FREE.value),
                'expires_in': auth_result.get('ExpiresIn', self.TOKEN_TTL)
            }
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            
            if error_code == 'CodeMismatchException':
                raise AuthenticationError("Invalid verification code")
            elif error_code == 'ExpiredCodeException':
                raise AuthenticationError("Verification code has expired")
            else:
                logger.error(f"Phone authentication error: {error_code}")
                raise AuthenticationError(
                    f"Phone authentication failed: {e.response['Error']['Message']}"
                )
    
    def _get_user_info(self, access_token: str) -> Dict[str, Any]:
        """
        Get user information from access token.
        
        Args:
            access_token: Cognito access token
        
        Returns:
            User information dictionary
        
        Raises:
            ClientError: Propagates Cognito errors for proper handling
        """
        response = self.cognito_client.get_user(
            AccessToken=access_token
        )
        
        # Extract user attributes
        attributes = {
            attr['Name']: attr['Value']
            for attr in response['UserAttributes']
        }
        
        return {
            'user_id': response['Username'],
            'email': attributes.get('email', ''),
            'email_verified': attributes.get('email_verified') == 'true',
            'phone': attributes.get('phone_number', ''),
            'role': attributes.get('custom:role', UserRole.FREE.value)
        }
    
    def validate_token(self, token: str) -> Dict[str, Any]:
        """
        Validate JWT token and return user claims.
        
        Args:
            token: JWT access token
        
        Returns:
            Token validation result with user claims
            {
                'valid': bool,
                'user_id': str,
                'email': str,
                'role': str,
                'expires_at': str
            }
        
        Raises:
            InvalidTokenError: If token is invalid
            TokenExpiredError: If token has expired
        """
        # Check cache first
        if self.cache_service:
            cached = self._get_cached_session(token)
            if cached:
                logger.debug("Token validated from cache")
                return cached
        
        try:
            # Get user info to validate token
            user_info = self._get_user_info(token)
            
            validation_result = {
                'valid': True,
                'user_id': user_info['user_id'],
                'email': user_info['email'],
                'role': user_info.get('role', UserRole.FREE.value),
                'expires_at': (
                    datetime.utcnow() + timedelta(seconds=self.TOKEN_TTL)
                ).isoformat()
            }
            
            # Cache validation result
            if self.cache_service:
                self._cache_session(user_info['user_id'], token, validation_result)
            
            return validation_result
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            
            if error_code == 'NotAuthorizedException':
                raise InvalidTokenError("Invalid authentication token")
            elif error_code == 'ExpiredTokenException':
                raise TokenExpiredError("Token expired, please refresh")
            else:
                logger.error(f"Token validation error: {error_code}")
                raise InvalidTokenError(
                    f"Token validation failed: {e.response['Error']['Message']}"
                )
    
    def create_guest_session(self) -> Dict[str, Any]:
        """
        Create anonymous guest session with limited features.
        
        Returns:
            Guest session information
            {
                'session_id': str,
                'role': str,
                'query_limit': int,
                'queries_used': int,
                'expires_at': str
            }
        """
        session_id = f"guest_{uuid.uuid4().hex}"
        
        expires_at = datetime.utcnow() + timedelta(seconds=self.GUEST_SESSION_TTL)
        
        session_data = {
            'session_id': session_id,
            'role': UserRole.GUEST.value,
            'query_limit': self.GUEST_QUERY_LIMIT,
            'queries_used': 0,
            'created_at': datetime.utcnow().isoformat(),
            'expires_at': expires_at.isoformat()
        }
        
        # Cache guest session
        if self.cache_service:
            self.cache_service.set(
                CacheType.SESSION,
                json.dumps(session_data),
                session_id,
                ttl=self.GUEST_SESSION_TTL
            )
        
        logger.info(f"Created guest session: {session_id}")
        
        return session_data
    
    def get_guest_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Get guest session information.
        
        Args:
            session_id: Guest session ID
        
        Returns:
            Guest session data or None if not found/expired
        """
        if not self.cache_service:
            return None
        
        cached = self.cache_service.get(CacheType.SESSION, session_id)
        
        if cached:
            try:
                session_data = json.loads(cached)
                logger.debug(f"Retrieved guest session: {session_id}")
                return session_data
            except json.JSONDecodeError:
                logger.warning(f"Invalid guest session data: {session_id}")
                return None
        
        return None
    
    def increment_guest_queries(self, session_id: str) -> bool:
        """
        Increment query count for guest session.
        
        Args:
            session_id: Guest session ID
        
        Returns:
            True if increment successful, False if limit reached
        """
        session_data = self.get_guest_session(session_id)
        
        if not session_data:
            logger.warning(f"Guest session not found: {session_id}")
            return False
        
        # Check if limit reached
        if session_data['queries_used'] >= session_data['query_limit']:
            logger.info(f"Guest session limit reached: {session_id}")
            return False
        
        # Increment count
        session_data['queries_used'] += 1
        
        # Update cache
        if self.cache_service:
            # Calculate remaining TTL
            expires_at = datetime.fromisoformat(session_data['expires_at'])
            remaining_ttl = int((expires_at - datetime.utcnow()).total_seconds())
            
            if remaining_ttl > 0:
                self.cache_service.set(
                    CacheType.SESSION,
                    json.dumps(session_data),
                    session_id,
                    ttl=remaining_ttl
                )
        
        return True
    
    def check_role_access(
        self,
        user_role: str,
        required_role: str
    ) -> bool:
        """
        Check if user role has access to required role level.
        
        Args:
            user_role: User's current role
            required_role: Required role for access
        
        Returns:
            True if user has access, False otherwise
        """
        role_hierarchy = {
            UserRole.GUEST.value: 0,
            UserRole.FREE.value: 1,
            UserRole.PRO.value: 2
        }
        
        user_level = role_hierarchy.get(user_role, 0)
        required_level = role_hierarchy.get(required_role, 0)
        
        has_access = user_level >= required_level
        
        if not has_access:
            logger.warning(
                f"Access denied: user role {user_role} < required {required_role}"
            )
        
        return has_access
    
    def refresh_token(self, refresh_token: str) -> Dict[str, Any]:
        """
        Refresh access token using refresh token.
        
        Args:
            refresh_token: Cognito refresh token
        
        Returns:
            New authentication tokens
        
        Raises:
            AuthenticationError: If refresh fails
        """
        try:
            response = self.cognito_client.initiate_auth(
                ClientId=self.client_id,
                AuthFlow='REFRESH_TOKEN_AUTH',
                AuthParameters={
                    'REFRESH_TOKEN': refresh_token
                }
            )
            
            auth_result = response['AuthenticationResult']
            access_token = auth_result['AccessToken']
            id_token = auth_result['IdToken']
            
            # Get user info
            try:
                user_info = self._get_user_info(access_token)
            except ClientError as e:
                logger.error(f"Failed to get user info: {e}")
                raise AuthenticationError("Failed to retrieve user information")
            
            # Cache new session
            if self.cache_service:
                self._cache_session(user_info['user_id'], access_token)
            
            logger.info(f"Token refreshed for user: {user_info['user_id']}")
            
            return {
                'access_token': access_token,
                'id_token': id_token,
                'user_id': user_info['user_id'],
                'expires_in': auth_result.get('ExpiresIn', self.TOKEN_TTL)
            }
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            logger.error(f"Token refresh error: {error_code}")
            raise AuthenticationError(
                f"Token refresh failed: {e.response['Error']['Message']}"
            )
    
    def _cache_session(
        self,
        user_id: str,
        token: str,
        validation_result: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Cache session token for fast validation.
        
        Args:
            user_id: User identifier
            token: Access token
            validation_result: Optional validation result to cache
        """
        if not self.cache_service:
            return
        
        if validation_result is None:
            validation_result = {
                'user_id': user_id,
                'cached_at': datetime.utcnow().isoformat()
            }
        
        # Cache with token as key
        cache_key = f"token_{token[:16]}"  # Use token prefix as key
        
        self.cache_service.set(
            CacheType.SESSION,
            json.dumps(validation_result),
            cache_key,
            ttl=self.TOKEN_TTL
        )
    
    def _get_cached_session(self, token: str) -> Optional[Dict[str, Any]]:
        """
        Get cached session validation result.
        
        Args:
            token: Access token
        
        Returns:
            Cached validation result or None
        """
        if not self.cache_service:
            return None
        
        cache_key = f"token_{token[:16]}"
        
        cached = self.cache_service.get(CacheType.SESSION, cache_key)
        
        if cached:
            try:
                return json.loads(cached)
            except json.JSONDecodeError:
                return None
        
        return None
    
    def sign_out(self, access_token: str) -> bool:
        """
        Sign out user and invalidate token.
        
        Args:
            access_token: User's access token
        
        Returns:
            True if sign out successful
        """
        try:
            self.cognito_client.global_sign_out(
                AccessToken=access_token
            )
            
            # Remove from cache
            if self.cache_service:
                cache_key = f"token_{access_token[:16]}"
                self.cache_service.delete(CacheType.SESSION, cache_key)
            
            logger.info("User signed out successfully")
            return True
            
        except ClientError as e:
            logger.error(f"Sign out error: {e}")
            return False
