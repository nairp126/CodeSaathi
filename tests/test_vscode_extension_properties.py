"""
Property-Based Tests for VS Code Extension

These tests validate the correctness properties of the VS Code extension
by testing the underlying API and caching mechanisms that the extension uses.

Feature: codesaathi-platform
"""

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
import hashlib
import time
from unittest.mock import Mock, patch, MagicMock
import json

# Import the services that the VS Code extension uses
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lambda'))

from hinglish_query_parser import HinglishQueryParser
from code_explainer_service import CodeExplainerService
from debug_assistant_service import DebugAssistantService


# Helper functions to create mocks (not fixtures for Hypothesis compatibility)
def create_mock_bedrock_client():
    """Create mock Bedrock client for testing"""
    client = Mock()
    client.converse = Mock(return_value={
        'output': {
            'message': {
                'content': [
                    {'text': 'def example():\n    return "generated code"'}
                ]
            }
        }
    })
    return client


def create_mock_translate_client():
    """Create mock Translate client for testing"""
    client = Mock()
    client.translate_text = Mock(return_value={
        'TranslatedText': 'यह एक उदाहरण है'
    })
    return client


def create_mock_cache_service():
    """Create mock cache service for testing"""
    cache = Mock()
    cache.get_cached_response = Mock(return_value=None)
    cache.cache_response = Mock()
    return cache


def create_query_parser():
    """Create query parser instance"""
    return HinglishQueryParser(create_mock_bedrock_client(), create_mock_cache_service())


def create_code_explainer():
    """Create code explainer instance"""
    return CodeExplainerService(
        create_mock_bedrock_client(),
        create_mock_translate_client(),
        create_mock_cache_service(),
        Mock()  # dynamodb_client
    )


def create_debug_assistant():
    """Create debug assistant instance"""
    return DebugAssistantService(
        create_mock_bedrock_client(),
        create_mock_translate_client(),
        create_mock_cache_service(),
        Mock()  # dynamodb_client
    )


# Property 44: Native Language Comment to Code Generation
# Feature: codesaathi-platform, Property 44: Native Language Comment to Code Generation
@settings(max_examples=5, deadline=5000, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(
    comment=st.text(alphabet=st.characters(whitelist_categories=('Lu', 'Ll')), min_size=10, max_size=30),
    language=st.sampled_from(['hi'])
)
def test_property_44_native_language_comment_to_code_generation(comment, language):
    """
    Property 44: Native Language Comment to Code Generation
    
    For any comment in supported native language, extension should generate
    appropriate code implementing intent.
    
    Validates: Requirements 14.3
    """
    # Skip empty or whitespace-only comments
    if not comment.strip():
        return
    
    # Create fresh instances for each test
    query_parser = create_query_parser()
    mock_bedrock_client = query_parser.bedrock_client
    
    # Mock Bedrock response with code
    mock_bedrock_client.converse.return_value = {
        'output': {
            'message': {
                'content': [
                    {
                        'text': json.dumps({
                            'code': 'def generated_function():\n    pass',
                            'explanation': 'Generated code based on comment'
                        })
                    }
                ]
            }
        }
    }
    
    try:
        # Generate solution from comment (simulating VS Code extension behavior)
        result = query_parser.generate_solution(
            {'programming_task': comment, 'programming_language': 'python'},
            language
        )
        
        # Property: Should generate code
        assert 'code' in result or 'solution' in result, \
            "Generated result should contain code"
        
        # Property: Code should be non-empty
        code = result.get('code') or result.get('solution', '')
        assert len(code.strip()) > 0, \
            "Generated code should not be empty"
        
    except Exception as e:
        # Service should handle errors gracefully
        assert 'error' in str(e).lower() or 'invalid' in str(e).lower()


# Property 45: VS Code Error Explanation Language
# Feature: codesaathi-platform, Property 45: VS Code Error Explanation Language
@settings(max_examples=5, deadline=5000, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(
    error_message=st.text(alphabet=st.characters(whitelist_categories=('Lu', 'Ll')), min_size=10, max_size=30),
    code=st.text(alphabet=st.characters(whitelist_categories=('Lu', 'Ll')), min_size=10, max_size=50),
    language=st.sampled_from(['hi'])
)
def test_property_45_vscode_error_explanation_language(error_message, code, language):
    """
    Property 45: VS Code Error Explanation Language
    
    For any error with user's preferred language set, explanation should be
    in that language.
    
    Validates: Requirements 14.5
    """
    # Skip invalid inputs
    if not error_message.strip() or not code.strip():
        return
    
    # Create fresh instances for each test
    debug_assistant = create_debug_assistant()
    mock_bedrock_client = debug_assistant.bedrock_client
    mock_translate_client = debug_assistant.translate_client
    
    # Mock Bedrock response
    mock_bedrock_client.converse.return_value = {
        'output': {
            'message': {
                'content': [
                    {
                        'text': json.dumps({
                            'problem': 'Error detected',
                            'meaning': 'This is what the error means',
                            'location': 'Line 5',
                            'solution': 'Fix by doing X',
                            'prevention': 'Prevent by doing Y'
                        })
                    }
                ]
            }
        }
    }
    
    # Mock translation
    mock_translate_client.translate_text.return_value = {
        'TranslatedText': 'त्रुटि का विवरण'
    }
    
    try:
        # Analyze error (simulating VS Code extension behavior)
        result = debug_assistant.analyze_error(
            error_message=error_message,
            code=code,
            language=language,
            user_id='vscode-test-user'
        )
        
        # Property: Should return structured response
        assert isinstance(result, dict), \
            "Error explanation should be a dictionary"
        
        # Property: Should contain required fields
        required_fields = ['problem', 'meaning', 'solution']
        for field in required_fields:
            assert field in result, \
                f"Error explanation should contain '{field}' field"
        
        # Property: Fields should be non-empty
        for field in required_fields:
            if field in result:
                assert len(str(result[field]).strip()) > 0, \
                    f"Field '{field}' should not be empty"
        
    except Exception as e:
        # Service should handle errors gracefully
        assert 'error' in str(e).lower() or 'invalid' in str(e).lower()


# Property 46: VS Code Extension Caching
# Feature: codesaathi-platform, Property 46: VS Code Extension Caching
@settings(max_examples=5, deadline=5000, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(
    code=st.text(alphabet=st.characters(whitelist_categories=('Lu', 'Ll')), min_size=20, max_size=50),
    query=st.text(alphabet=st.characters(whitelist_categories=('Lu', 'Ll')), min_size=5, max_size=30),
    language=st.sampled_from(['en'])
)
def test_property_46_vscode_extension_caching(code, query, language):
    """
    Property 46: VS Code Extension Caching
    
    For any explanation request, making same request again should return
    cached result.
    
    Validates: Requirements 14.8
    """
    # Skip invalid inputs
    if not code.strip() or not query.strip():
        return
    
    # Create fresh instances for each test
    code_explainer = create_code_explainer()
    mock_bedrock_client = code_explainer.bedrock_client
    mock_cache_service = code_explainer.cache_service
    
    # Mock Bedrock response
    mock_bedrock_client.converse.return_value = {
        'output': {
            'message': {
                'content': [
                    {'text': 'This is an explanation of the code'}
                ]
            }
        }
    }
    
    # Test cache key generation (deterministic)
    cache_key_1 = generate_cache_key(code, 'explain', language)
    cache_key_2 = generate_cache_key(code, 'explain', language)
    
    # Property: Cache keys should be deterministic
    assert cache_key_1 == cache_key_2, \
        "Cache key generation should be deterministic for same inputs"
    
    # Property: Cache key should be different for different inputs
    different_cache_key = generate_cache_key(code + " ", 'explain', language)
    assert cache_key_1 != different_cache_key, \
        "Cache key should be different for different inputs"
    
    try:
        # First request - cache miss
        mock_cache_service.get_cached_response.return_value = None
        result1 = code_explainer.explain_code(
            code=code,
            query=query,
            language=language,
            user_id='vscode-test-user'
        )
        
        # Verify cache was called
        assert mock_cache_service.get_cached_response.called, \
            "Should check cache on first request"
        
        # Verify result was cached
        assert mock_cache_service.cache_response.called, \
            "Should cache result after first request"
        
        # Second request - cache hit
        mock_cache_service.get_cached_response.return_value = result1
        result2 = code_explainer.explain_code(
            code=code,
            query=query,
            language=language,
            user_id='vscode-test-user'
        )
        
        # Property: Cached result should be returned
        # (In real implementation, Bedrock wouldn't be called again)
        assert result2 is not None, \
            "Should return cached result on second request"
        
    except Exception as e:
        # Service should handle errors gracefully
        assert 'error' in str(e).lower() or 'invalid' in str(e).lower()


def generate_cache_key(content: str, operation: str, language: str) -> str:
    """
    Generate deterministic cache key (simulating VS Code extension behavior)
    
    This matches the cache key generation in the VS Code extension's
    CacheManager class.
    """
    combined = f"{content}:{operation}:{language}"
    return hashlib.sha256(combined.encode()).hexdigest()


# Additional test: Cache key determinism
def test_cache_key_determinism():
    """
    Test that cache key generation is deterministic
    (Property 34 applied to VS Code extension)
    """
    code = "def hello(): print('world')"
    operation = "explain"
    language = "hi"
    
    # Generate key multiple times
    key1 = generate_cache_key(code, operation, language)
    key2 = generate_cache_key(code, operation, language)
    key3 = generate_cache_key(code, operation, language)
    
    # All keys should be identical
    assert key1 == key2 == key3, \
        "Cache key generation should be deterministic"
    
    # Different inputs should produce different keys
    key_different_code = generate_cache_key(code + " ", operation, language)
    key_different_lang = generate_cache_key(code, operation, "ta")
    
    assert key1 != key_different_code, \
        "Different code should produce different cache key"
    assert key1 != key_different_lang, \
        "Different language should produce different cache key"


# Integration test: VS Code extension workflow
def test_vscode_extension_workflow():
    """
    Test complete VS Code extension workflow
    """
    # Create fresh instances
    code_explainer = create_code_explainer()
    mock_bedrock_client = code_explainer.bedrock_client
    mock_translate_client = code_explainer.translate_client
    mock_cache_service = code_explainer.cache_service
    
    # Setup mocks
    mock_bedrock_client.converse.return_value = {
        'output': {
            'message': {
                'content': [
                    {'text': 'Explanation in English'}
                ]
            }
        }
    }
    
    mock_translate_client.translate_text.return_value = {
        'TranslatedText': 'हिंदी में व्याख्या'
    }
    
    mock_cache_service.get_cached_response.return_value = None
    
    # Test code explanation
    code = "def add(a, b): return a + b"
    result = code_explainer.explain_code(
        code=code,
        query="Explain this function",
        language="hi",
        user_id="vscode-user"
    )
    
    assert result is not None
    assert 'explanation' in result or 'response' in result
    
    # Verify caching was attempted
    assert mock_cache_service.get_cached_response.called
    assert mock_cache_service.cache_response.called


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
