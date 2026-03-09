"""
DynamoDB client wrapper with single-table design.

This module provides a client for DynamoDB operations with error handling
for throttling and conditional check failures, supporting user profiles,
context, and query history.
"""

import os
import time
import random
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
from decimal import Decimal

import boto3
from boto3.dynamodb.conditions import Key, Attr
from botocore.exceptions import ClientError

logger = logging.getLogger(__name__)


class DynamoDBClientError(Exception):
    """Base exception for DynamoDB client errors."""
    pass


class DynamoDBThrottlingError(DynamoDBClientError):
    """Raised when DynamoDB is throttling requests."""
    pass


class DynamoDBConditionalCheckError(DynamoDBClientError):
    """Raised when a conditional check fails."""
    pass


class DynamoDBClient:
    """
    DynamoDB client wrapper with single-table design.
    
    This client provides methods for managing user profiles, context, and query history
    with built-in error handling and retry logic.
    """
    
    def __init__(self, region_name: str = "ap-south-1", max_retries: int = 3):  # Changed from us-east-1 to ap-south-1 for VPC endpoint compatibility
        """
        Initialize DynamoDB client.
        
        Args:
            region_name: AWS region for DynamoDB
            max_retries: Maximum number of retry attempts for throttling
        """
        self.region_name = region_name
        self.max_retries = max_retries
        
        # Table names from environment variables
        self.USERS_TABLE = os.environ.get('USERS_TABLE', 'codesaathi-users-dev')
        self.CONTEXT_TABLE = os.environ.get('CONTEXT_TABLE', 'codesaathi-context-dev')
        self.QUERIES_TABLE = os.environ.get('QUERIES_TABLE', 'codesaathi-queries-dev')
        
        self.dynamodb = boto3.resource('dynamodb', region_name=region_name)
        
        logger.info(f"Initialized DynamoDBClient in region {region_name}")
    
    def _exponential_backoff(self, attempt: int) -> float:
        """
        Calculate exponential backoff with jitter.
        
        Args:
            attempt: Current retry attempt number (0-indexed)
            
        Returns:
            Wait time in seconds
        """
        base_wait = 2 ** attempt
        jitter = random.uniform(0, 0.5)
        wait_time = base_wait + jitter
        return min(wait_time, 10)  # Cap at 10 seconds
    
    def _handle_client_error(self, error: ClientError, attempt: int) -> None:
        """
        Handle DynamoDB client errors with retry logic.
        
        Args:
            error: The ClientError from boto3
            attempt: Current retry attempt number
            
        Raises:
            DynamoDBThrottlingError: If throttling persists
            DynamoDBConditionalCheckError: If conditional check fails
            DynamoDBClientError: For other errors
        """
        error_code = error.response['Error']['Code']
        
        if error_code == 'ProvisionedThroughputExceededException':
            if attempt < self.max_retries - 1:
                wait_time = self._exponential_backoff(attempt)
                logger.warning(
                    f"DynamoDB throttling, retrying in {wait_time:.2f}s "
                    f"(attempt {attempt + 1}/{self.max_retries})"
                )
                time.sleep(wait_time)
            else:
                raise DynamoDBThrottlingError(
                    f"DynamoDB throttling after {self.max_retries} retries"
                )
        elif error_code == 'ConditionalCheckFailedException':
            raise DynamoDBConditionalCheckError(
                "Conditional check failed - item may have been modified"
            )
        else:
            raise DynamoDBClientError(
                f"DynamoDB error: {error_code} - {error.response['Error']['Message']}"
            )
    
    def _convert_floats_to_decimal(self, obj: Any) -> Any:
        """
        Convert float values to Decimal for DynamoDB compatibility.
        
        Args:
            obj: Object to convert
            
        Returns:
            Object with floats converted to Decimal
        """
        if isinstance(obj, float):
            return Decimal(str(obj))
        elif isinstance(obj, dict):
            return {k: self._convert_floats_to_decimal(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._convert_floats_to_decimal(item) for item in obj]
        return obj
    
    def _convert_decimals_to_float(self, obj: Any) -> Any:
        """
        Convert Decimal values to float for JSON serialization.
        
        Args:
            obj: Object to convert
            
        Returns:
            Object with Decimals converted to float
        """
        if isinstance(obj, Decimal):
            return float(obj)
        elif isinstance(obj, dict):
            return {k: self._convert_decimals_to_float(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._convert_decimals_to_float(item) for item in obj]
        return obj
    
    # User Profile Operations
    
    def create_user_profile(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a new user profile.
        
        Args:
            user_data: User profile data including user_id, email, name, etc.
            
        Returns:
            Created user profile
            
        Raises:
            DynamoDBClientError: If creation fails
        """
        table = self.dynamodb.Table(self.USERS_TABLE)
        
        # Add timestamps
        now = datetime.utcnow().isoformat()
        user_data['created_at'] = now
        user_data['last_active'] = now
        
        # Convert floats to Decimal
        user_data = self._convert_floats_to_decimal(user_data)
        
        for attempt in range(self.max_retries):
            try:
                table.put_item(
                    Item=user_data,
                    ConditionExpression='attribute_not_exists(user_id)'
                )
                logger.info(f"Created user profile: {user_data['user_id']}")
                return user_data
            except ClientError as e:
                if e.response['Error']['Code'] == 'ConditionalCheckFailedException':
                    raise DynamoDBClientError("User already exists")
                self._handle_client_error(e, attempt)
                if attempt == self.max_retries - 1:
                    raise
        
        raise DynamoDBClientError("Failed to create user profile")
    
    def get_user_profile(self, user_id: str) -> Optional[Dict[str, Any]]:
        """
        Get user profile by user_id.
        
        Args:
            user_id: User identifier
            
        Returns:
            User profile or None if not found
            
        Raises:
            DynamoDBClientError: If retrieval fails
        """
        table = self.dynamodb.Table(self.USERS_TABLE)
        
        for attempt in range(self.max_retries):
            try:
                response = table.get_item(Key={'user_id': user_id})
                item = response.get('Item')
                
                if item:
                    logger.debug(f"Retrieved user profile: {user_id}")
                else:
                    logger.debug(f"User profile not found: {user_id}")
                
                return item
            except ClientError as e:
                self._handle_client_error(e, attempt)
                if attempt == self.max_retries - 1:
                    raise
        
        return None
    
    def update_user_profile(
        self,
        user_id: str,
        updates: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Update user profile fields.
        
        Args:
            user_id: User identifier
            updates: Dictionary of fields to update
            
        Returns:
            Updated user profile
            
        Raises:
            DynamoDBClientError: If update fails
        """
        table = self.dynamodb.Table(self.USERS_TABLE)
        
        # Add last_active timestamp
        updates['last_active'] = datetime.utcnow().isoformat()
        
        # Convert floats to Decimal
        updates = self._convert_floats_to_decimal(updates)
        
        # Build update expression
        update_expr = "SET " + ", ".join(f"#{k} = :{k}" for k in updates.keys())
        expr_attr_names = {f"#{k}": k for k in updates.keys()}
        expr_attr_values = {f":{k}": v for k, v in updates.items()}
        
        for attempt in range(self.max_retries):
            try:
                response = table.update_item(
                    Key={'user_id': user_id},
                    UpdateExpression=update_expr,
                    ExpressionAttributeNames=expr_attr_names,
                    ExpressionAttributeValues=expr_attr_values,
                    ReturnValues='ALL_NEW'
                )
                logger.info(f"Updated user profile: {user_id}")
                return response['Attributes']
            except ClientError as e:
                self._handle_client_error(e, attempt)
                if attempt == self.max_retries - 1:
                    raise
        
        raise DynamoDBClientError("Failed to update user profile")
    
    # User Context Operations
    
    def save_user_context(
        self,
        user_id: str,
        context_type: str,
        context_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Save user context (progress, errors, preferences).
        
        Args:
            user_id: User identifier
            context_type: Type of context (progress, errors, preferences)
            context_data: Context data to save
            
        Returns:
            Saved context item
            
        Raises:
            DynamoDBClientError: If save fails
        """
        table = self.dynamodb.Table(self.CONTEXT_TABLE)
        
        item = {
            'user_id': user_id,
            'context_type': context_type,
            'last_updated': datetime.utcnow().isoformat(),
            **context_data
        }
        
        # Convert floats to Decimal
        item = self._convert_floats_to_decimal(item)
        
        for attempt in range(self.max_retries):
            try:
                table.put_item(Item=item)
                logger.info(f"Saved context for user {user_id}: {context_type}")
                return item
            except ClientError as e:
                self._handle_client_error(e, attempt)
                if attempt == self.max_retries - 1:
                    raise
        
        raise DynamoDBClientError("Failed to save user context")
    
    def get_user_context(
        self,
        user_id: str,
        context_type: str
    ) -> Optional[Dict[str, Any]]:
        """
        Get user context by type.
        
        Args:
            user_id: User identifier
            context_type: Type of context to retrieve
            
        Returns:
            Context data or None if not found
            
        Raises:
            DynamoDBClientError: If retrieval fails
        """
        table = self.dynamodb.Table(self.CONTEXT_TABLE)
        
        for attempt in range(self.max_retries):
            try:
                response = table.get_item(
                    Key={
                        'user_id': user_id,
                        'context_type': context_type
                    }
                )
                item = response.get('Item')
                
                if item:
                    logger.debug(f"Retrieved context for {user_id}: {context_type}")
                else:
                    logger.debug(f"Context not found for {user_id}: {context_type}")
                
                return item
            except ClientError as e:
                self._handle_client_error(e, attempt)
                if attempt == self.max_retries - 1:
                    raise
        
        return None
    
    # Query History Operations
    
    def save_query_history(self, query_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Save query history entry.
        
        Args:
            query_data: Query data including query_id, user_id, query_text, etc.
            
        Returns:
            Saved query entry
            
        Raises:
            DynamoDBClientError: If save fails
        """
        table = self.dynamodb.Table(self.QUERIES_TABLE)
        
        # Add timestamp if not present
        if 'timestamp' not in query_data:
            query_data['timestamp'] = datetime.utcnow().isoformat()
        
        # Convert floats to Decimal
        query_data = self._convert_floats_to_decimal(query_data)
        
        for attempt in range(self.max_retries):
            try:
                table.put_item(Item=query_data)
                logger.info(f"Saved query history: {query_data['query_id']}")
                return query_data
            except ClientError as e:
                self._handle_client_error(e, attempt)
                if attempt == self.max_retries - 1:
                    raise
        
        raise DynamoDBClientError("Failed to save query history")
    
    def get_user_query_history(
        self,
        user_id: str,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """
        Get query history for a user.
        
        Args:
            user_id: User identifier
            limit: Maximum number of queries to return
            
        Returns:
            List of query history entries
            
        Raises:
            DynamoDBClientError: If retrieval fails
        """
        table = self.dynamodb.Table(self.QUERIES_TABLE)
        
        for attempt in range(self.max_retries):
            try:
                # Query using GSI on user_id
                response = table.query(
                    IndexName='user_id-timestamp-index',
                    KeyConditionExpression=Key('user_id').eq(user_id),
                    ScanIndexForward=False,  # Sort descending by timestamp
                    Limit=limit
                )
                
                items = response.get('Items', [])
                logger.debug(f"Retrieved {len(items)} queries for user {user_id}")
                return items
            except ClientError as e:
                self._handle_client_error(e, attempt)
                if attempt == self.max_retries - 1:
                    raise
        
        return []
    
    # Batch Operations
    
    def batch_get_items(
        self,
        table_name: str,
        keys: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Batch get items from a table.
        
        Args:
            table_name: Name of the table
            keys: List of key dictionaries
            
        Returns:
            List of retrieved items
            
        Raises:
            DynamoDBClientError: If batch get fails
        """
        if not keys:
            return []
        
        for attempt in range(self.max_retries):
            try:
                response = self.dynamodb.batch_get_item(
                    RequestItems={
                        table_name: {
                            'Keys': keys
                        }
                    }
                )
                
                items = response.get('Responses', {}).get(table_name, [])
                logger.debug(f"Batch retrieved {len(items)} items from {table_name}")
                return items
            except ClientError as e:
                self._handle_client_error(e, attempt)
                if attempt == self.max_retries - 1:
                    raise
        
        return []
    
    def batch_write_items(
        self,
        table_name: str,
        items: List[Dict[str, Any]]
    ) -> int:
        """
        Batch write items to a table.
        
        Args:
            table_name: Name of the table
            items: List of items to write
            
        Returns:
            Number of items successfully written
            
        Raises:
            DynamoDBClientError: If batch write fails
        """
        if not items:
            return 0
        
        # Convert floats to Decimal
        items = [self._convert_floats_to_decimal(item) for item in items]
        
        # DynamoDB batch write limit is 25 items
        batch_size = 25
        total_written = 0
        
        for i in range(0, len(items), batch_size):
            batch = items[i:i + batch_size]
            
            for attempt in range(self.max_retries):
                try:
                    request_items = {
                        table_name: [
                            {'PutRequest': {'Item': item}} for item in batch
                        ]
                    }
                    
                    self.dynamodb.batch_write_item(RequestItems=request_items)
                    total_written += len(batch)
                    logger.debug(f"Batch wrote {len(batch)} items to {table_name}")
                    break
                except ClientError as e:
                    self._handle_client_error(e, attempt)
                    if attempt == self.max_retries - 1:
                        raise
        
        logger.info(f"Batch wrote {total_written} items to {table_name}")
        return total_written

    
    def save_learning_path(self, learning_path_data: Dict[str, Any]) -> None:
        """
        Save a learning path to the context table.
        
        Args:
            learning_path_data: Learning path data dictionary
            
        Raises:
            DynamoDBClientError: If save fails
        """
        try:
            table = self.dynamodb.Table(self.CONTEXT_TABLE)
            
            # Convert floats to Decimal
            learning_path_data = self._convert_floats_to_decimal(learning_path_data)
            
            # Add context_type for querying
            learning_path_data['context_type'] = 'learning_path'
            learning_path_data['updated_at'] = datetime.utcnow().isoformat()
            
            table.put_item(Item=learning_path_data)
            logger.info(f"Saved learning path {learning_path_data.get('path_id')}")
            
        except ClientError as e:
            logger.error(f"Error saving learning path: {str(e)}")
            raise DynamoDBClientError(f"Failed to save learning path: {str(e)}")
    
    def get_learning_path(self, path_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a learning path by ID.
        
        Args:
            path_id: Learning path identifier
            
        Returns:
            Learning path data or None if not found
        """
        try:
            table = self.dynamodb.Table(self.CONTEXT_TABLE)
            
            logger.info(f"Searching for learning path: {path_id}")
            
            # Query by path_id (we need to scan since path_id is not the key)
            response = table.scan(
                FilterExpression=Attr('path_id').eq(path_id) & Attr('context_type').eq('learning_path')
            )
            
            items = response.get('Items', [])
            logger.info(f"Found {len(items)} items for path_id {path_id}")
            
            if items:
                result = self._convert_decimals_to_float(items[0])
                logger.info(f"Returning learning path with status: {result.get('status')}")
                return result
            
            logger.warning(f"Learning path {path_id} not found in DynamoDB")
            return None
            
        except ClientError as e:
            logger.error(f"Error getting learning path: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error getting learning path: {str(e)}", exc_info=True)
            return None
    
    def get_user_learning_paths(self, user_id: str) -> List[Dict[str, Any]]:
        """
        Get all learning paths for a user.
        
        Args:
            user_id: User identifier
            
        Returns:
            List of learning path data
        """
        try:
            table = self.dynamodb.Table(self.CONTEXT_TABLE)
            
            response = table.query(
                KeyConditionExpression=Key('user_id').eq(user_id) & Key('context_type').eq('learning_path')
            )
            
            items = response.get('Items', [])
            return [self._convert_decimals_to_float(item) for item in items]
            
        except ClientError as e:
            logger.error(f"Error getting user learning paths: {str(e)}")
            return []
    
    def save_user_context(self, context_data: Dict[str, Any]) -> None:
        """
        Save user context (progress, preferences, etc.).
        
        Args:
            context_data: Context data dictionary
            
        Raises:
            DynamoDBClientError: If save fails
        """
        try:
            table = self.dynamodb.Table(self.CONTEXT_TABLE)
            
            # Convert floats to Decimal
            context_data = self._convert_floats_to_decimal(context_data)
            
            # Ensure required fields
            if 'user_id' not in context_data or 'context_type' not in context_data:
                raise ValueError("user_id and context_type are required")
            
            context_data['updated_at'] = datetime.utcnow().isoformat()
            
            table.put_item(Item=context_data)
            logger.info(f"Saved context for user {context_data.get('user_id')}")
            
        except ClientError as e:
            logger.error(f"Error saving user context: {str(e)}")
            raise DynamoDBClientError(f"Failed to save user context: {str(e)}")
    
    def get_user_context(self, user_id: str, context_type: str = 'learning_progress') -> Optional[Dict[str, Any]]:
        """
        Get user context by type.
        
        Args:
            user_id: User identifier
            context_type: Type of context to retrieve
            
        Returns:
            Context data or None if not found
        """
        try:
            table = self.dynamodb.Table(self.CONTEXT_TABLE)
            
            response = table.get_item(
                Key={
                    'user_id': user_id,
                    'context_type': context_type
                }
            )
            
            item = response.get('Item')
            if item:
                return self._convert_decimals_to_float(item)
            
            return None
            
        except ClientError as e:
            logger.error(f"Error getting user context: {str(e)}")
            return None
    
    def save_query_history(self, query_data: Dict[str, Any]) -> None:
        """
        Save query to history table.
        
        Args:
            query_data: Query data dictionary
            
        Raises:
            DynamoDBClientError: If save fails
        """
        try:
            table = self.dynamodb.Table(self.QUERIES_TABLE)
            
            # Convert floats to Decimal
            query_data = self._convert_floats_to_decimal(query_data)
            
            # Ensure required fields
            if 'query_id' not in query_data:
                raise ValueError("query_id is required")
            
            if 'timestamp' not in query_data:
                query_data['timestamp'] = datetime.utcnow().isoformat()
            
            # Add TTL (90 days)
            query_data['ttl'] = int(time.time()) + (90 * 24 * 60 * 60)
            
            table.put_item(Item=query_data)
            logger.debug(f"Saved query {query_data.get('query_id')}")
            
        except ClientError as e:
            logger.error(f"Error saving query history: {str(e)}")
            raise DynamoDBClientError(f"Failed to save query history: {str(e)}")
    
    def get_user_query_history(
        self,
        user_id: str,
        limit: int = 50,
        query_type: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get query history for a user.
        
        Args:
            user_id: User identifier
            limit: Maximum number of queries to return
            query_type: Optional filter by query type
            
        Returns:
            List of query data
        """
        try:
            table = self.dynamodb.Table(self.QUERIES_TABLE)
            
            # Query using GSI
            query_params = {
                'IndexName': 'user_id-timestamp-index',
                'KeyConditionExpression': Key('user_id').eq(user_id),
                'Limit': limit,
                'ScanIndexForward': False  # Most recent first
            }
            
            if query_type:
                query_params['FilterExpression'] = Attr('query_type').eq(query_type)
            
            response = table.query(**query_params)
            
            items = response.get('Items', [])
            return [self._convert_decimals_to_float(item) for item in items]
            
        except ClientError as e:
            logger.error(f"Error getting query history: {str(e)}")
            return []
