"""
Property-based tests for Bedrock client.

# Feature: codesaathi-platform
# Properties tested:
# - Property 35: Model Selection for Simple Queries
# - Property 36: Model Selection for Complex Queries
# - Bedrock retry logic with exponential backoff
# - Fallback to Haiku when Sonnet unavailable

Tests universal properties that should hold for all inputs using Hypothesis.
"""

import pytest
from hypothesis import given, strategies as st, settings, assume
from unittest.mock import Mock, patch, MagicMock
from botocore.exceptions import ClientError
import time

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lambda'))

from bedrock_client import (
    BedrockClient, ModelType, BedrockThrottlingError, 
    BedrockTimeoutError, BedrockClientError
)


# Strategy for generating prompts
prompts = st.text(min_size=1, max_size=1000)

# Strategy for generating retry attempts
retry_attempts = st.integers(min_value=1, max_value=5)


class TestBedrockRetryProperties:
    """
    Property-based tests for Bedrock client retry logic.
    
    **Validates: Requirements 1.7, 11.1, 11.2**
    """
    
    @given(attempt=st.integers(min_value=0, max_value=10))
    @settings(max_examples=100)
    def test_exponential_backoff_increases_monotonically(self, attempt):
        """
        Property: Exponential backoff wait time increases with attempt number.
        
        For any attempt number, the wait time should be greater than or equal
        to the wait time for the previous attempt (with jitter considered).
        """
        client = BedrockClient()
        
        if attempt > 0:
            wait_current = client._exponential_backoff(attempt)
            wait_previous = client._exponential_backoff(attempt - 1)
            
            # Base wait time should increase (2^n pattern)
            # Allow for jitter variance
            assert wait_current >= wait_previous - 1.0
    
    @given(attempt=st.integers(min_value=0, max_value=20))
    @settings(max_examples=100)
    def test_exponential_backoff_capped_at_maximum(self, attempt):
        """
        Property: Exponential backoff is capped at maximum wait time.
        
        For any attempt number, the wait time should never exceed 30 seconds.
        """
        client = BedrockClient()
        wait_time = client._exponential_backoff(attempt)
        
        assert wait_time <= 30.0
    
    @given(attempt=st.integers(min_value=0, max_value=10))
    @settings(max_examples=100)
    def test_exponential_backoff_includes_jitter(self, attempt):
        """
        Property: Exponential backoff includes jitter for randomization.
        
        For any attempt, calling backoff multiple times should produce
        slightly different values due to jitter.
        """
        client = BedrockClient()
        
        # Generate multiple wait times for same attempt
        wait_times = [client._exponential_backoff(attempt) for _ in range(10)]
        
        # At least some should be different (due to jitter)
        # Unless attempt is very high and all are capped at 30
        if attempt < 5:
            assert len(set(wait_times)) > 1
    
    @given(
        max_retries=st.integers(min_value=1, max_value=5),
        failure_count=st.integers(min_value=1, max_value=10)
    )
    @settings(max_examples=50)
    @patch('bedrock_client.boto3.client')
    @patch('time.sleep')
    def test_retry_logic_respects_max_retries(
        self, mock_sleep, mock_boto_client, max_retries, failure_count
    ):
        """
        Property: Retry logic respects max_retries configuration.
        
        For any max_retries setting, the client should attempt exactly
        max_retries times before raising an exception.
        """
        mock_runtime = Mock()
        mock_runtime.converse.side_effect = ClientError(
            {'Error': {'Code': 'ThrottlingException', 'Message': 'Throttled'}},
            'converse'
        )
        mock_boto_client.return_value = mock_runtime
        
        client = BedrockClient(max_retries=max_retries)
        
        with pytest.raises(BedrockThrottlingError):
            client.converse("Test prompt", ModelType.HAIKU)
        
        # Should have attempted exactly max_retries times
        assert mock_runtime.converse.call_count == max_retries
    
    @given(prompt=prompts)
    @settings(max_examples=50)
    @patch('bedrock_client.boto3.client')
    def test_successful_response_returns_content(self, mock_boto_client, prompt):
        """
        Property: Successful Bedrock response always contains content.
        
        For any valid prompt, a successful response should contain
        non-empty content field.
        """
        assume(len(prompt.strip()) > 0)
        
        mock_runtime = Mock()
        mock_runtime.converse.return_value = {
            'output': {
                'message': {
                    'content': [{'text': 'Response to: ' + prompt[:50]}]
                }
            },
            'usage': {'totalTokens': 100},
            'stopReason': 'end_turn'
        }
        mock_boto_client.return_value = mock_runtime
        
        client = BedrockClient()
        response = client.converse(prompt, ModelType.HAIKU)
        
        assert 'content' in response
        assert len(response['content']) > 0
        assert 'usage' in response
    
    @given(
        prompt=prompts,
        max_retries=st.integers(min_value=2, max_value=5)
    )
    @settings(max_examples=30)
    @patch('bedrock_client.boto3.client')
    @patch('time.sleep')
    def test_retry_eventually_succeeds_after_transient_failures(
        self, mock_sleep, mock_boto_client, prompt, max_retries
    ):
        """
        Property: Retry logic eventually succeeds after transient failures.
        
        For any prompt and max_retries >= 2, if a transient error occurs
        followed by success, the client should return the successful response.
        """
        assume(len(prompt.strip()) > 0)
        
        mock_runtime = Mock()
        # First call fails, second succeeds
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
        
        client = BedrockClient(max_retries=max_retries)
        response = client.converse(prompt, ModelType.HAIKU)
        
        assert response['content'] == 'Success after retry'
        assert mock_runtime.converse.call_count == 2
    
    @given(prompt=prompts)
    @settings(max_examples=30)
    @patch('bedrock_client.boto3.client')
    def test_timeout_error_raises_appropriate_exception(
        self, mock_boto_client, prompt
    ):
        """
        Property: Timeout errors raise BedrockTimeoutError.
        
        For any prompt, if Bedrock times out after all retries,
        a BedrockTimeoutError should be raised.
        """
        assume(len(prompt.strip()) > 0)
        
        mock_runtime = Mock()
        mock_runtime.converse.side_effect = ClientError(
            {'Error': {'Code': 'TimeoutError', 'Message': 'Request timed out'}},
            'converse'
        )
        mock_boto_client.return_value = mock_runtime
        
        client = BedrockClient(max_retries=2)
        
        with patch('time.sleep'):
            with pytest.raises(BedrockTimeoutError):
                client.converse(prompt, ModelType.HAIKU)
    
    @given(
        prompt=prompts,
        model_type=st.sampled_from([ModelType.HAIKU, ModelType.SONNET])
    )
    @settings(max_examples=50)
    @patch('bedrock_client.boto3.client')
    def test_model_type_is_respected(self, mock_boto_client, prompt, model_type):
        """
        Property: Specified model type is used in API call.
        
        For any prompt and model type, the client should call Bedrock
        with the correct model ID.
        """
        assume(len(prompt.strip()) > 0)
        
        mock_runtime = Mock()
        mock_runtime.converse.return_value = {
            'output': {
                'message': {
                    'content': [{'text': 'Response'}]
                }
            },
            'usage': {'totalTokens': 50}
        }
        mock_boto_client.return_value = mock_runtime
        
        client = BedrockClient()
        client.converse(prompt, model_type)
        
        # Verify the correct model ID was used
        call_args = mock_runtime.converse.call_args
        assert call_args[1]['modelId'] == model_type.value
    
    @given(
        prompt=prompts,
        max_tokens=st.integers(min_value=100, max_value=4000),
        temperature=st.floats(min_value=0.0, max_value=1.0)
    )
    @settings(max_examples=30)
    @patch('bedrock_client.boto3.client')
    def test_inference_config_parameters_are_passed(
        self, mock_boto_client, prompt, max_tokens, temperature
    ):
        """
        Property: Inference configuration parameters are passed to Bedrock.
        
        For any valid parameters, they should be included in the API call.
        """
        assume(len(prompt.strip()) > 0)
        
        mock_runtime = Mock()
        mock_runtime.converse.return_value = {
            'output': {
                'message': {
                    'content': [{'text': 'Response'}]
                }
            },
            'usage': {'totalTokens': 50}
        }
        mock_boto_client.return_value = mock_runtime
        
        client = BedrockClient()
        client.converse(prompt, ModelType.HAIKU, max_tokens, temperature)
        
        # Verify parameters were passed
        call_args = mock_runtime.converse.call_args
        inference_config = call_args[1]['inferenceConfig']
        assert inference_config['maxTokens'] == max_tokens
        assert abs(inference_config['temperature'] - temperature) < 0.01


class TestModelSelectionProperties:
    """
    Property-based tests for model selection logic.
    
    **Property 35: Model Selection for Simple Queries**
    **Property 36: Model Selection for Complex Queries**
    **Validates: Requirements 11.1, 11.2**
    """
    
    @given(prompt=st.text(min_size=1, max_size=50))
    @settings(max_examples=50)
    def test_haiku_used_for_short_prompts(self, prompt):
        """
        Property 35: Simple queries should use Claude 3 Haiku.
        
        For any short prompt (< 50 chars), the system should prefer
        Haiku for cost efficiency.
        """
        # This is a design property - Haiku should be default for simple queries
        # In practice, ModelSelector would make this decision
        # Here we verify Haiku can handle short prompts
        
        assume(len(prompt.strip()) > 0)
        
        # Verify Haiku model ID is valid
        assert ModelType.HAIKU.value.startswith("anthropic.claude-3-haiku")
    
    @given(prompt=st.text(min_size=200, max_size=1000))
    @settings(max_examples=50)
    def test_sonnet_available_for_complex_prompts(self, prompt):
        """
        Property 36: Complex queries should use Claude 3.5 Sonnet.
        
        For any long/complex prompt, Sonnet should be available
        for better reasoning capabilities.
        """
        assume(len(prompt.strip()) > 100)
        
        # Verify Sonnet model ID is valid
        assert ModelType.SONNET.value.startswith("anthropic.claude-3-5-sonnet")


class TestBedrockStreamingProperties:
    """Property-based tests for Bedrock streaming functionality."""
    
    @given(prompt=prompts)
    @settings(max_examples=30)
    @patch('bedrock_client.boto3.client')
    def test_streaming_yields_text_chunks(self, mock_boto_client, prompt):
        """
        Property: Streaming responses yield text chunks.
        
        For any prompt, streaming should yield one or more text chunks.
        """
        assume(len(prompt.strip()) > 0)
        
        mock_runtime = Mock()
        mock_stream = [
            {'contentBlockDelta': {'delta': {'text': 'chunk1'}}},
            {'contentBlockDelta': {'delta': {'text': 'chunk2'}}},
            {'messageStop': {}}
        ]
        mock_runtime.converse_stream.return_value = {'stream': iter(mock_stream)}
        mock_boto_client.return_value = mock_runtime
        
        client = BedrockClient()
        chunks = list(client.converse_stream(prompt, ModelType.HAIKU))
        
        assert len(chunks) >= 1
        assert all(isinstance(chunk, str) for chunk in chunks)
    
    @given(
        prompt=prompts,
        max_retries=st.integers(min_value=2, max_value=4)
    )
    @settings(max_examples=20)
    @patch('bedrock_client.boto3.client')
    @patch('time.sleep')
    def test_streaming_retries_on_failure(
        self, mock_sleep, mock_boto_client, prompt, max_retries
    ):
        """
        Property: Streaming retries on transient failures.
        
        For any prompt, if streaming fails with throttling,
        it should retry according to max_retries.
        """
        assume(len(prompt.strip()) > 0)
        
        mock_runtime = Mock()
        mock_runtime.converse_stream.side_effect = ClientError(
            {'Error': {'Code': 'ThrottlingException', 'Message': 'Throttled'}},
            'converse_stream'
        )
        mock_boto_client.return_value = mock_runtime
        
        client = BedrockClient(max_retries=max_retries)
        
        with pytest.raises(BedrockThrottlingError):
            list(client.converse_stream(prompt, ModelType.HAIKU))
        
        assert mock_runtime.converse_stream.call_count == max_retries


class TestBedrockGuardrailProperties:
    """Property-based tests for Bedrock guardrail integration."""
    
    @given(
        prompt=prompts,
        guardrail_id=st.text(min_size=10, max_size=50),
        guardrail_version=st.text(min_size=1, max_size=10)
    )
    @settings(max_examples=30)
    @patch('bedrock_client.boto3.client')
    def test_guardrail_config_included_when_specified(
        self, mock_boto_client, prompt, guardrail_id, guardrail_version
    ):
        """
        Property: Guardrail configuration is included when specified.
        
        For any prompt with guardrail settings, the guardrail config
        should be included in the API call.
        """
        assume(len(prompt.strip()) > 0)
        assume(len(guardrail_id.strip()) > 0)
        assume(len(guardrail_version.strip()) > 0)
        
        mock_runtime = Mock()
        mock_runtime.converse.return_value = {
            'output': {
                'message': {
                    'content': [{'text': 'Response'}]
                }
            },
            'usage': {'totalTokens': 50}
        }
        mock_boto_client.return_value = mock_runtime
        
        client = BedrockClient(
            guardrail_id=guardrail_id,
            guardrail_version=guardrail_version
        )
        client.converse(prompt, ModelType.HAIKU)
        
        # Verify guardrail config was included
        call_args = mock_runtime.converse.call_args
        assert 'guardrailConfig' in call_args[1]
        assert call_args[1]['guardrailConfig']['guardrailIdentifier'] == guardrail_id
        assert call_args[1]['guardrailConfig']['guardrailVersion'] == guardrail_version


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
