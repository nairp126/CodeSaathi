"""
AWS Bedrock client wrapper with retry logic and streaming support.

This module provides a robust client for interacting with AWS Bedrock's Claude models,
including Claude 3.5 Sonnet and Claude 3 Haiku, with built-in retry logic for handling
throttling and timeout errors.
"""

import time
import random
import logging
from typing import Dict, Any, Optional, Iterator
from enum import Enum

import boto3
from botocore.exceptions import ClientError

logger = logging.getLogger(__name__)


class ModelType(Enum):
    """Supported Bedrock model types."""
    HAIKU = "anthropic.claude-3-haiku-20240307-v1:0"
    # Using Claude 3 Sonnet instead of 3.5 - Claude 3.5 requires inference profiles in ap-south-1
    SONNET = "anthropic.claude-3-sonnet-20240229-v1:0"


class BedrockClientError(Exception):
    """Base exception for Bedrock client errors."""
    pass


class BedrockThrottlingError(BedrockClientError):
    """Raised when Bedrock API is throttling requests."""
    pass


class BedrockTimeoutError(BedrockClientError):
    """Raised when Bedrock API request times out."""
    pass


class BedrockClient:
    """
    AWS Bedrock client wrapper with retry logic and streaming support.
    
    This client provides methods for interacting with Claude 3.5 Sonnet and Claude 3 Haiku
    models with automatic retry logic for throttling and timeout errors.
    """
    
    def __init__(
        self,
        region_name: str = "ap-south-1",  # Changed from us-east-1 to ap-south-1 for VPC endpoint compatibility
        max_retries: int = 3,
        timeout: int = 10,
        guardrail_id: Optional[str] = None,
        guardrail_version: Optional[str] = None
    ):
        """
        Initialize Bedrock client.
        
        Args:
            region_name: AWS region for Bedrock service
            max_retries: Maximum number of retry attempts
            timeout: Request timeout in seconds
            guardrail_id: Optional Bedrock guardrail ID for content filtering
            guardrail_version: Optional guardrail version
        """
        self.region_name = region_name
        self.max_retries = max_retries
        self.timeout = timeout
        self.guardrail_id = guardrail_id
        self.guardrail_version = guardrail_version
        
        self.bedrock_runtime = boto3.client(
            service_name='bedrock-runtime',
            region_name=region_name
        )
        
        if guardrail_id:
            logger.info(
                f"Initialized BedrockClient in region {region_name} "
                f"with guardrail {guardrail_id} version {guardrail_version}"
            )
        else:
            logger.info(f"Initialized BedrockClient in region {region_name}")
    
    def _exponential_backoff(self, attempt: int) -> float:
        """
        Calculate exponential backoff with jitter.
        
        Args:
            attempt: Current retry attempt number (0-indexed)
            
        Returns:
            Wait time in seconds
        """
        base_wait = 2 ** attempt
        jitter = random.uniform(0, 1)
        wait_time = base_wait + jitter
        return min(wait_time, 30)  # Cap at 30 seconds
    
    def _handle_client_error(self, error: ClientError, attempt: int) -> None:
        """
        Handle Bedrock client errors with appropriate retry logic.
        
        Args:
            error: The ClientError from boto3
            attempt: Current retry attempt number
            
        Raises:
            BedrockThrottlingError: If throttling persists after retries
            BedrockTimeoutError: If timeout persists after retries
            BedrockClientError: For other unrecoverable errors
        """
        error_code = error.response['Error']['Code']
        
        if error_code == 'ThrottlingException':
            if attempt < self.max_retries - 1:
                wait_time = self._exponential_backoff(attempt)
                logger.warning(
                    f"Bedrock throttling, retrying in {wait_time:.2f}s "
                    f"(attempt {attempt + 1}/{self.max_retries})"
                )
                time.sleep(wait_time)
            else:
                raise BedrockThrottlingError(
                    f"Bedrock API throttling after {self.max_retries} retries"
                )
        elif error_code in ['TimeoutError', 'RequestTimeout']:
            if attempt < self.max_retries - 1:
                wait_time = self._exponential_backoff(attempt)
                logger.warning(
                    f"Bedrock timeout, retrying in {wait_time:.2f}s "
                    f"(attempt {attempt + 1}/{self.max_retries})"
                )
                time.sleep(wait_time)
            else:
                raise BedrockTimeoutError(
                    f"Bedrock API timeout after {self.max_retries} retries"
                )
        else:
            raise BedrockClientError(
                f"Bedrock API error: {error_code} - {error.response['Error']['Message']}"
            )
    
    def converse(
        self,
        prompt: str,
        model_type: ModelType = ModelType.HAIKU,
        max_tokens: int = 2048,
        temperature: float = 0.7,
        system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Send a conversation request to Bedrock with retry logic.
        
        Args:
            prompt: User prompt/query
            model_type: Model to use (HAIKU or SONNET)
            max_tokens: Maximum tokens in response
            temperature: Sampling temperature (0.0-1.0)
            system_prompt: Optional system prompt for context
            
        Returns:
            Response dictionary with 'content' and 'usage' keys
            
        Raises:
            BedrockClientError: If request fails after retries
        """
        messages = [
            {
                "role": "user",
                "content": [{"text": prompt}]
            }
        ]
        
        inference_config = {
            "maxTokens": max_tokens,
            "temperature": temperature
        }
        
        request_params = {
            "modelId": model_type.value,
            "messages": messages,
            "inferenceConfig": inference_config
        }
        
        if system_prompt:
            request_params["system"] = [{"text": system_prompt}]
        
        # Add guardrail configuration if available
        if self.guardrail_id and self.guardrail_version:
            request_params["guardrailConfig"] = {
                "guardrailIdentifier": self.guardrail_id,
                "guardrailVersion": self.guardrail_version
            }
            logger.debug(f"Using guardrail {self.guardrail_id}")
        
        for attempt in range(self.max_retries):
            try:
                logger.debug(
                    f"Calling Bedrock {model_type.name} "
                    f"(attempt {attempt + 1}/{self.max_retries})"
                )
                
                response = self.bedrock_runtime.converse(**request_params)
                
                # Extract response content
                output_message = response['output']['message']
                content_blocks = output_message['content']
                
                # Combine text from all content blocks
                text_content = ' '.join(
                    block['text'] for block in content_blocks if 'text' in block
                )
                
                result = {
                    'content': text_content,
                    'usage': response.get('usage', {}),
                    'stop_reason': response.get('stopReason', 'unknown')
                }
                
                logger.info(
                    f"Bedrock {model_type.name} response received "
                    f"(tokens: {result['usage'].get('totalTokens', 0)})"
                )
                
                return result
                
            except ClientError as e:
                self._handle_client_error(e, attempt)
                if attempt == self.max_retries - 1:
                    raise
            except Exception as e:
                logger.error(f"Unexpected error calling Bedrock: {e}")
                raise BedrockClientError(f"Unexpected error: {str(e)}")
        
        raise BedrockClientError("Failed to get response after retries")
    
    def converse_stream(
        self,
        prompt: str,
        model_type: ModelType = ModelType.HAIKU,
        max_tokens: int = 2048,
        temperature: float = 0.7,
        system_prompt: Optional[str] = None
    ) -> Iterator[str]:
        """
        Send a streaming conversation request to Bedrock.
        
        Args:
            prompt: User prompt/query
            model_type: Model to use (HAIKU or SONNET)
            max_tokens: Maximum tokens in response
            temperature: Sampling temperature (0.0-1.0)
            system_prompt: Optional system prompt for context
            
        Yields:
            Text chunks as they arrive from the model
            
        Raises:
            BedrockClientError: If request fails after retries
        """
        messages = [
            {
                "role": "user",
                "content": [{"text": prompt}]
            }
        ]
        
        inference_config = {
            "maxTokens": max_tokens,
            "temperature": temperature
        }
        
        request_params = {
            "modelId": model_type.value,
            "messages": messages,
            "inferenceConfig": inference_config
        }
        
        if system_prompt:
            request_params["system"] = [{"text": system_prompt}]
        
        # Add guardrail configuration if available
        if self.guardrail_id and self.guardrail_version:
            request_params["guardrailConfig"] = {
                "guardrailIdentifier": self.guardrail_id,
                "guardrailVersion": self.guardrail_version
            }
            logger.debug(f"Using guardrail {self.guardrail_id}")
        
        for attempt in range(self.max_retries):
            try:
                logger.debug(
                    f"Calling Bedrock {model_type.name} with streaming "
                    f"(attempt {attempt + 1}/{self.max_retries})"
                )
                
                response = self.bedrock_runtime.converse_stream(**request_params)
                stream = response.get('stream')
                
                if not stream:
                    raise BedrockClientError("No stream in response")
                
                for event in stream:
                    if 'contentBlockDelta' in event:
                        delta = event['contentBlockDelta']['delta']
                        if 'text' in delta:
                            yield delta['text']
                    elif 'messageStop' in event:
                        logger.info("Bedrock streaming completed")
                        break
                
                return  # Success, exit retry loop
                
            except ClientError as e:
                self._handle_client_error(e, attempt)
                if attempt == self.max_retries - 1:
                    raise
            except Exception as e:
                logger.error(f"Unexpected error in streaming: {e}")
                raise BedrockClientError(f"Unexpected streaming error: {str(e)}")
        
        raise BedrockClientError("Failed to stream response after retries")
    
    def call_haiku(
        self,
        prompt: str,
        max_tokens: int = 1000,
        temperature: float = 0.5,
        system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Convenience method to call Claude 3 Haiku.
        
        Args:
            prompt: User prompt/query
            max_tokens: Maximum tokens in response
            temperature: Sampling temperature
            system_prompt: Optional system prompt
            
        Returns:
            Response dictionary
        """
        return self.converse(
            prompt=prompt,
            model_type=ModelType.HAIKU,
            max_tokens=max_tokens,
            temperature=temperature,
            system_prompt=system_prompt
        )
    
    def call_sonnet(
        self,
        prompt: str,
        max_tokens: int = 2048,
        temperature: float = 0.7,
        system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Convenience method to call Claude 3.5 Sonnet.
        
        Args:
            prompt: User prompt/query
            max_tokens: Maximum tokens in response
            temperature: Sampling temperature
            system_prompt: Optional system prompt
            
        Returns:
            Response dictionary
        """
        return self.converse(
            prompt=prompt,
            model_type=ModelType.SONNET,
            max_tokens=max_tokens,
            temperature=temperature,
            system_prompt=system_prompt
        )
