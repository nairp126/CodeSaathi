"""
Unit tests for AWS service client wrappers.

Tests the core functionality of BedrockClient, TranslateClient, DynamoDBClient,
and CacheService with mocked AWS services.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from botocore.exceptions import ClientError

# Import the clients
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lambda'))

from bedrock_client import BedrockClient, ModelType, BedrockThrottlingError, BedrockTimeoutError
from translate_client import TranslateClient, TranslateClientError
from dynamodb_client import DynamoDBClient, DynamoDBThrottlingError
from cache_service import CacheService, CacheType, CircuitBreakerState


class TestBedrockClient:
    """Tests for BedrockClient."""
    
    def test_initialization(self):
        """Test BedrockClient initialization."""
        client = BedrockClient(region_name="us-east-1", max_retries=3)
        assert client.region_name == "us-east-1"
        assert client.max_retries == 3
    
    def test_exponential_backoff(self):
        """Test exponential backoff calculation."""
        client = BedrockClient()
        
        # Test backoff increases exponentially
        wait_0 = client._exponential_backoff(0)
        wait_1 = client._exponential_backoff(1)
        wait_2 = client._exponential_backoff(2)
        
        assert wait_0 < wait_1 < wait_2
        assert wait_2 <= 30  # Capped at 30 seconds
    
    @patch('bedrock_client.boto3.client')
    def test_converse_success(self, mock_boto_client):
        """Test successful conversation with Bedrock."""
        # Mock Bedrock response
        mock_runtime = Mock()
        mock_runtime.converse.return_value = {
            'output': {
                'message': {
                    'content': [{'text': 'This is a test response'}]
                }
            },
            'usage': {'totalTokens': 100},
            'stopReason': 'end_turn'
        }
        mock_boto_client.return_value = mock_runtime
        
        client = BedrockClient()
        response = client.converse("Test prompt", ModelType.HAIKU)
        
        assert response['content'] == 'This is a test response'
        assert response['usage']['totalTokens'] == 100
    
    @patch('bedrock_client.boto3.client')
    def test_throttling_retry(self, mock_boto_client):
        """Test retry logic for throttling errors."""
        mock_runtime = Mock()
        
        # First call raises throttling, second succeeds
        mock_runtime.converse.side_effect = [
            ClientError(
                {'Error': {'Code': 'ThrottlingException', 'Message': 'Throttled'}},
                'converse'
            ),
            {
                'output': {
                    'message': {
                        'content': [{'text': 'Success after retry'}]
                    }
                },
                'usage': {'totalTokens': 50}
            }
        ]
        mock_boto_client.return_value = mock_runtime
        
        client = BedrockClient(max_retries=3)
        
        with patch('time.sleep'):  # Skip actual sleep
            response = client.converse("Test prompt", ModelType.HAIKU)
        
        assert response['content'] == 'Success after retry'
        assert mock_runtime.converse.call_count == 2


class TestTranslateClient:
    """Tests for TranslateClient."""
    
    def test_initialization(self):
        """Test TranslateClient initialization."""
        client = TranslateClient(region_name="us-east-1")
        assert client.region_name == "us-east-1"
        assert len(client.SUPPORTED_LANGUAGES) == 7
    
    def test_code_block_extraction(self):
        """Test code block extraction and restoration."""
        client = TranslateClient()
        
        text = "Here is code: ```python\nprint('hello')\n``` and more text"
        text_without_code, blocks = client._extract_code_blocks(text)
        
        assert len(blocks) > 0
        assert "CODEBLOCK" in text_without_code
        
        # Restore
        restored = client._restore_code_blocks(text_without_code, blocks)
        assert "print('hello')" in restored
    
    def test_technical_term_protection(self):
        """Test technical term protection."""
        client = TranslateClient()
        
        text = "The function returns an array of values"
        protected, mapping = client._protect_technical_terms(text)
        
        assert len(mapping) > 0
        assert "__TECH_" in protected
        
        # Restore
        restored = client._restore_technical_terms(protected, mapping)
        assert "function" in restored
        assert "array" in restored
    
    @patch('translate_client.boto3.client')
    def test_translate_success(self, mock_boto_client):
        """Test successful translation."""
        mock_translate = Mock()
        mock_translate.translate_text.return_value = {
            'TranslatedText': 'यह एक परीक्षण है'
        }
        mock_boto_client.return_value = mock_translate
        
        client = TranslateClient()
        result = client.translate("This is a test", "hi", "en")
        
        assert result == 'यह एक परीक्षण है'
    
    def test_unsupported_language(self):
        """Test error handling for unsupported language."""
        client = TranslateClient()
        
        with pytest.raises(TranslateClientError):
            client.translate("Test", "xx", "en")
    
    def test_same_language_skip(self):
        """Test that translation is skipped for same source and target."""
        client = TranslateClient()
        
        text = "Test text"
        result = client.translate(text, "en", "en")
        
        assert result == text


class TestDynamoDBClient:
    """Tests for DynamoDBClient."""
    
    def test_initialization(self):
        """Test DynamoDBClient initialization."""
        client = DynamoDBClient(region_name="us-east-1", max_retries=3)
        assert client.region_name == "us-east-1"
        assert client.max_retries == 3
    
    def test_exponential_backoff(self):
        """Test exponential backoff calculation."""
        client = DynamoDBClient()
        
        wait_0 = client._exponential_backoff(0)
        wait_1 = client._exponential_backoff(1)
        
        assert wait_0 < wait_1
        assert wait_1 <= 10  # Capped at 10 seconds
    
    def test_float_to_decimal_conversion(self):
        """Test float to Decimal conversion for DynamoDB."""
        client = DynamoDBClient()
        
        data = {
            'score': 95.5,
            'nested': {
                'value': 3.14
            },
            'list': [1.1, 2.2, 3.3]
        }
        
        converted = client._convert_floats_to_decimal(data)
        
        from decimal import Decimal
        assert isinstance(converted['score'], Decimal)
        assert isinstance(converted['nested']['value'], Decimal)
        assert all(isinstance(x, Decimal) for x in converted['list'])


class TestCacheService:
    """Tests for CacheService."""
    
    def test_initialization_without_redis(self):
        """Test CacheService initialization when Redis is unavailable."""
        # This should not raise an error
        client = CacheService(host="nonexistent-host")
        assert client.redis_client is None or not client.is_available()
    
    def test_cache_key_generation(self):
        """Test deterministic cache key generation."""
        client = CacheService()
        
        # Same inputs should produce same key
        key1 = client._generate_cache_key(CacheType.EXPLANATION, "code", "query")
        key2 = client._generate_cache_key(CacheType.EXPLANATION, "code", "query")
        
        assert key1 == key2
        assert key1.startswith("explanation:")
        
        # Different inputs should produce different keys
        key3 = client._generate_cache_key(CacheType.EXPLANATION, "different", "query")
        assert key1 != key3
    
    def test_circuit_breaker_opening(self):
        """Test circuit breaker opens after failures."""
        from cache_service import CircuitBreaker
        
        breaker = CircuitBreaker(failure_threshold=3, recovery_timeout=60)
        
        assert breaker.state == CircuitBreakerState.CLOSED
        assert not breaker.is_open()
        
        # Record failures
        for _ in range(3):
            breaker.record_failure()
        
        assert breaker.state == CircuitBreakerState.OPEN
        assert breaker.is_open()
    
    def test_circuit_breaker_recovery(self):
        """Test circuit breaker recovery after timeout."""
        from cache_service import CircuitBreaker
        
        breaker = CircuitBreaker(failure_threshold=2, recovery_timeout=0)
        
        # Open the circuit
        breaker.record_failure()
        breaker.record_failure()
        assert breaker.state == CircuitBreakerState.OPEN
        
        # After timeout, should enter HALF_OPEN
        import time
        time.sleep(0.1)
        assert not breaker.is_open()  # This checks timeout and transitions
        assert breaker.state == CircuitBreakerState.HALF_OPEN
        
        # Record successes to close
        breaker.record_success()
        breaker.record_success()
        assert breaker.state == CircuitBreakerState.CLOSED


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
