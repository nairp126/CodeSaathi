"""
Service factory for initializing AWS service clients with proper configuration.

This module provides centralized service initialization with support for
encryption, TLS, and environment-based configuration.
"""

import os
import logging
from typing import Optional

from cache_service import CacheService
from dynamodb_client import DynamoDBClient
from bedrock_client import BedrockClient
from translate_client import TranslateClient
from model_selector import ModelSelector

logger = logging.getLogger(__name__)


def create_cache_service() -> CacheService:
    """
    Create CacheService with proper TLS configuration.
    
    Reads configuration from environment variables:
    - CACHE_ENDPOINT: Redis endpoint
    - CACHE_PORT: Redis port (default: 6379)
    - CACHE_TLS_ENABLED: Enable TLS (default: true for production)
    - CACHE_PASSWORD: Redis password (optional)
    
    Returns:
        Configured CacheService instance
    """
    cache_endpoint = os.environ.get('CACHE_ENDPOINT', 'localhost')
    cache_port = int(os.environ.get('CACHE_PORT', '6379'))
    cache_password = os.environ.get('CACHE_PASSWORD')
    
    # Enable TLS by default in production (when CACHE_ENDPOINT is not localhost)
    tls_enabled = os.environ.get('CACHE_TLS_ENABLED', 'true').lower() == 'true'
    if cache_endpoint == 'localhost':
        tls_enabled = False
    
    logger.info(
        f"Initializing CacheService: endpoint={cache_endpoint}, "
        f"port={cache_port}, tls={tls_enabled}"
    )
    
    return CacheService(
        host=cache_endpoint,
        port=cache_port,
        password=cache_password,
        ssl=tls_enabled,
        ssl_cert_reqs='required' if tls_enabled else 'none'
    )


def create_dynamodb_client() -> DynamoDBClient:
    """
    Create DynamoDBClient.
    
    DynamoDB connections use TLS by default through boto3.
    Uses AWS_REGION environment variable (defaults to ap-south-1).
    
    Returns:
        Configured DynamoDBClient instance
    """
    region = os.environ.get('AWS_REGION', 'ap-south-1')
    return DynamoDBClient(region_name=region)


def create_bedrock_client() -> BedrockClient:
    """
    Create BedrockClient with guardrails.
    
    Bedrock connections use TLS by default through boto3.
    Reads guardrail configuration from environment variables:
    - BEDROCK_GUARDRAIL_ID: Guardrail identifier
    - BEDROCK_GUARDRAIL_VERSION: Guardrail version
    - AWS_REGION: AWS region (defaults to ap-south-1)
    
    Returns:
        Configured BedrockClient instance
    """
    guardrail_id = os.environ.get('BEDROCK_GUARDRAIL_ID')
    guardrail_version = os.environ.get('BEDROCK_GUARDRAIL_VERSION')
    region = os.environ.get('AWS_REGION', 'ap-south-1')
    
    if guardrail_id and guardrail_version:
        logger.info(f"Initializing BedrockClient with guardrail {guardrail_id} in region {region}")
        return BedrockClient(
            region_name=region,
            guardrail_id=guardrail_id,
            guardrail_version=guardrail_version
        )
    else:
        logger.warning(f"Bedrock guardrails not configured, using region {region}")
        return BedrockClient(region_name=region)


def create_translate_client() -> TranslateClient:
    """
    Create TranslateClient.
    
    Translate connections use TLS by default through boto3.
    Uses AWS_REGION environment variable (defaults to ap-south-1).
    
    Returns:
        Configured TranslateClient instance
    """
    region = os.environ.get('AWS_REGION', 'ap-south-1')
    return TranslateClient(region_name=region)


def create_model_selector() -> ModelSelector:
    """
    Create ModelSelector.
    
    Returns:
        Configured ModelSelector instance
    """
    return ModelSelector()
