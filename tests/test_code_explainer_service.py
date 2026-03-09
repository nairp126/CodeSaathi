"""
Unit tests for Code Explainer Service

Tests cover:
- Code explanation generation
- Cache hit/miss scenarios
- Model selection logic
- Translation and code block preservation
- Error handling
- User context integration
"""

import json
import pytest
from unittest.mock import Mock, MagicMock, patch
import sys
import os

# Add lambda directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lambda'))

from code_explainer_service import CodeExplainerService, ExplanationResponse
from bedrock_client import ModelType
from cache_service import CacheType
from model_selector import QueryType


class TestCodeExplainerService:
    """Test suite for CodeExplainerService"""
    
    @pytest.fixture
    def mock_bedrock_client(self):
        """Mock Bedrock client"""
        mock = Mock()
        mock.converse = Mock(return_value={
            'content': """**Overview**: This is a simple function that prints "Hello, World!".

**Step-by-Step Breakdown**:
1. The function is defined with `def hello()`
2. It prints the string "Hello, World!"

**Key Concepts**: Functions are reusable blocks of code.

**Complexity Analysis**: O(1) time complexity - constant time operation.

**Potential Issues**: None identified.

**Suggestions**: 
1. Add a docstring to document the function
2. Consider making it more flexible by accepting a parameter""",
            'usage': {'totalTokens': 150}
        })
        return mock
    
    @pytest.fixture
    def mock_translate_client(self):
        """Mock Translate client"""
        mock = Mock()
        mock.is_language_supported = Mock(return_value=True)
        mock.translate = Mock(return_value="यह एक सरल फ़ंक्शन है जो 'Hello, World!' प्रिंट करता है।")
        mock.SUPPORTED_LANGUAGES = {
            'hi': 'Hindi',
            'ta': 'Tamil',
            'te': 'Telugu',
            'bn': 'Bengali',
            'mr': 'Marathi',
            'gu': 'Gujarati',
            'en': 'English'
        }
        return mock
    
    @pytest.fixture
    def mock_cache_service(self):
        """Mock Cache service"""
        mock = Mock()
        mock.get = Mock(return_value=None)  # Default: cache miss
        mock.set = Mock(return_value=True)
        return mock
    
    @pytest.fixture
    def mock_dynamodb_client(self):
        """Mock DynamoDB client"""
        mock = Mock()
        mock.get_user_profile = Mock(return_value={
            'user_id': 'test_user',
            'skill_level': 'beginner',
            'preferred_language': 'hi'
        })
        return mock
    
    @pytest.fixture
    def mock_model_selector(self):
        """Mock Model selector"""
        mock = Mock()
        mock.HAIKU_MODEL_ID = "anthropic.claude-3-haiku-20240307-v1:0"
        mock.SONNET_MODEL_ID = "anthropic.claude-3-5-sonnet-20241022-v2:0"
        mock.select_model = Mock(return_value=Mock(
            model_id="anthropic.claude-3-haiku-20240307-v1:0",
            max_tokens=1000,
            temperature=0.5,
            model_name="Claude 3 Haiku"
        ))
        mock.get_model_name = Mock(return_value="haiku")
        return mock
    
    @pytest.fixture
    def service(
        self,
        mock_bedrock_client,
        mock_translate_client,
        mock_cache_service,
        mock_dynamodb_client,
        mock_model_selector
    ):
        """Create CodeExplainerService with mocked dependencies"""
        return CodeExplainerService(
            bedrock_client=mock_bedrock_client,
            translate_client=mock_translate_client,
            cache_service=mock_cache_service,
            dynamodb_client=mock_dynamodb_client,
            model_selector=mock_model_selector
        )
    
    def test_explain_code_basic(self, service, mock_bedrock_client):
        """Test basic code explanation generation"""
        code = "def hello():\n    print('Hello, World!')"
        query = "Explain this function"
        language = "en"
        user_id = "test_user"
        
        response = service.explain_code(code, query, language, user_id)
        
        assert isinstance(response, ExplanationResponse)
        assert response.explanation is not None
        assert len(response.explanation) > 0
        assert response.language == "en"
        assert response.cached is False
        assert response.model_used == "haiku"
        
        # Verify Bedrock was called
        mock_bedrock_client.converse.assert_called_once()
    
    def test_explain_code_with_translation(
        self,
        service,
        mock_bedrock_client,
        mock_translate_client
    ):
        """Test code explanation with translation to Hindi"""
        code = "def hello():\n    print('Hello, World!')"
        query = "Explain this function"
        language = "hi"
        user_id = "test_user"
        
        response = service.explain_code(code, query, language, user_id)
        
        assert response.language == "hi"
        
        # Verify translation was called
        mock_translate_client.translate.assert_called_once()
        call_args = mock_translate_client.translate.call_args
        assert call_args[1]['target_language'] == 'hi'
        assert call_args[1]['source_language'] == 'en'
    
    def test_explain_code_cache_hit(self, service, mock_cache_service, mock_bedrock_client):
        """Test cache hit scenario"""
        code = "def hello():\n    print('Hello, World!')"
        query = "Explain this function"
        language = "en"
        user_id = "test_user"
        
        # Set up cache to return a cached response
        cached_data = {
            'explanation': 'Cached explanation',
            'complexity': 'O(1)',
            'suggestions': 'None',
            'model_used': 'haiku',
            'cached': False,
            'language': 'en'
        }
        mock_cache_service.get = Mock(return_value=json.dumps(cached_data))
        
        response = service.explain_code(code, query, language, user_id)
        
        assert response.cached is True
        assert response.explanation == 'Cached explanation'
        
        # Verify Bedrock was NOT called
        mock_bedrock_client.converse.assert_not_called()
    
    def test_explain_code_cache_miss(self, service, mock_cache_service, mock_bedrock_client):
        """Test cache miss scenario"""
        code = "def hello():\n    print('Hello, World!')"
        query = "Explain this function"
        language = "en"
        user_id = "test_user"
        
        # Cache returns None (miss)
        mock_cache_service.get = Mock(return_value=None)
        
        response = service.explain_code(code, query, language, user_id)
        
        assert response.cached is False
        
        # Verify Bedrock was called
        mock_bedrock_client.converse.assert_called_once()
        
        # Verify response was cached
        mock_cache_service.set.assert_called_once()
    
    def test_complexity_extraction(self, service):
        """Test complexity analysis extraction"""
        explanation = """
        **Overview**: Simple function
        
        **Complexity Analysis**: O(n) time complexity, O(1) space complexity
        
        **Suggestions**: None
        """
        
        complexity = service._extract_complexity(explanation)
        
        assert complexity is not None
        assert 'O(n)' in complexity or 'Complexity' in complexity
    
    def test_suggestions_extraction(self, service):
        """Test suggestions extraction"""
        explanation = """
        **Overview**: Simple function
        
        **Suggestions**: 
        1. Add error handling
        2. Improve variable names
        """
        
        suggestions = service._extract_suggestions(explanation)
        
        assert suggestions is not None
        assert 'Suggestions' in suggestions or 'error handling' in suggestions
    
    def test_validate_inputs_empty_code(self, service):
        """Test validation with empty code"""
        with pytest.raises(ValueError, match="Code cannot be empty"):
            service._validate_inputs("", "query", "en")
    
    def test_validate_inputs_empty_query(self, service):
        """Test validation with empty query"""
        with pytest.raises(ValueError, match="Query cannot be empty"):
            service._validate_inputs("code", "", "en")
    
    def test_validate_inputs_code_too_large(self, service):
        """Test validation with code exceeding 10KB"""
        large_code = "x" * 10241  # 10KB + 1 byte
        
        with pytest.raises(ValueError, match="Code exceeds maximum size"):
            service._validate_inputs(large_code, "query", "en")
    
    def test_validate_inputs_query_too_large(self, service):
        """Test validation with query exceeding 1KB"""
        large_query = "x" * 1025  # 1KB + 1 byte
        
        with pytest.raises(ValueError, match="Query exceeds maximum size"):
            service._validate_inputs("code", large_query, "en")
    
    def test_validate_inputs_unsupported_language(self, service, mock_translate_client):
        """Test validation with unsupported language"""
        mock_translate_client.is_language_supported = Mock(return_value=False)
        
        with pytest.raises(ValueError, match="Unsupported language"):
            service._validate_inputs("code", "query", "xx")
    
    def test_user_context_retrieval(self, service, mock_dynamodb_client):
        """Test user context retrieval"""
        context = service._get_user_context("test_user")
        
        assert context['skill_level'] == 'beginner'
        assert context['preferred_language'] == 'hi'
        
        mock_dynamodb_client.get_user_profile.assert_called_once_with("test_user")
    
    def test_user_context_default_for_new_user(self, service, mock_dynamodb_client):
        """Test default context for new user"""
        mock_dynamodb_client.get_user_profile = Mock(return_value=None)
        
        context = service._get_user_context("new_user")
        
        assert context['skill_level'] == 'beginner'
        assert context['preferred_language'] == 'en'
    
    def test_model_selection_simple_query(self, service, mock_model_selector):
        """Test model selection for simple query"""
        code = "x = 5"
        query = "What is this?"
        
        model_config = service._select_model(code, query)
        
        # Verify model selector was called
        mock_model_selector.select_model.assert_called_once()
        call_args = mock_model_selector.select_model.call_args
        
        # Should be simple explanation
        assert call_args[1]['input_length'] == len(query)
        assert call_args[1]['code_length'] == len(code)
    
    def test_model_selection_debugging_query(self, service, mock_model_selector):
        """Test model selection for debugging query"""
        code = "def func():\n    x = 1/0"
        query = "Why does this error?"
        
        model_config = service._select_model(code, query)
        
        # Verify model selector was called
        mock_model_selector.select_model.assert_called_once()
        call_args = mock_model_selector.select_model.call_args
        
        # Should be debugging query type
        assert call_args[1]['query_type'] == QueryType.DEBUGGING
    
    def test_prompt_building_beginner(self, service):
        """Test prompt building for beginner user"""
        code = "print('hello')"
        query = "What does this do?"
        user_context = {'skill_level': 'beginner', 'preferred_language': 'en'}
        
        prompt = service._build_prompt(code, query, user_context)
        
        assert 'beginner' in prompt.lower()
        assert code in prompt
        assert query in prompt
        assert 'Step-by-Step' in prompt
        assert 'Complexity Analysis' in prompt
    
    def test_prompt_building_advanced(self, service):
        """Test prompt building for advanced user"""
        code = "print('hello')"
        query = "What does this do?"
        user_context = {'skill_level': 'advanced', 'preferred_language': 'en'}
        
        prompt = service._build_prompt(code, query, user_context)
        
        assert 'advanced' in prompt.lower()
        assert code in prompt
        assert query in prompt
    
    def test_bedrock_call_with_haiku(self, service, mock_bedrock_client, mock_model_selector):
        """Test Bedrock call with Haiku model"""
        prompt = "Test prompt"
        model_config = Mock(
            model_id=mock_model_selector.HAIKU_MODEL_ID,
            max_tokens=1000,
            temperature=0.5
        )
        
        explanation = service._generate_explanation(prompt, model_config)
        
        assert explanation is not None
        mock_bedrock_client.converse.assert_called_once()
        call_args = mock_bedrock_client.converse.call_args
        assert call_args[1]['model_type'] == ModelType.HAIKU
    
    def test_bedrock_call_with_sonnet(self, service, mock_bedrock_client, mock_model_selector):
        """Test Bedrock call with Sonnet model"""
        prompt = "Test prompt"
        model_config = Mock(
            model_id=mock_model_selector.SONNET_MODEL_ID,
            max_tokens=2048,
            temperature=0.7
        )
        
        explanation = service._generate_explanation(prompt, model_config)
        
        assert explanation is not None
        mock_bedrock_client.converse.assert_called_once()
        call_args = mock_bedrock_client.converse.call_args
        assert call_args[1]['model_type'] == ModelType.SONNET
    
    def test_translation_failure_fallback(self, service, mock_translate_client):
        """Test fallback to English when translation fails"""
        mock_translate_client.translate = Mock(side_effect=Exception("Translation failed"))
        
        explanation = "This is an explanation"
        result = service._translate_explanation(explanation, "hi")
        
        # Should return original English text
        assert result == explanation
    
    def test_response_to_dict(self):
        """Test ExplanationResponse to_dict conversion"""
        response = ExplanationResponse(
            explanation="Test explanation",
            complexity="O(n)",
            suggestions="None",
            model_used="haiku",
            cached=False,
            language="en"
        )
        
        result = response.to_dict()
        
        assert isinstance(result, dict)
        assert result['explanation'] == "Test explanation"
        assert result['complexity'] == "O(n)"
        assert result['model_used'] == "haiku"
        assert result['cached'] is False
    
    def test_cache_key_generation(self, service, mock_cache_service):
        """Test that cache keys are generated correctly"""
        code = "def hello(): pass"
        query = "Explain this"
        language = "en"
        user_id = "test_user"
        
        service.explain_code(code, query, language, user_id)
        
        # Verify cache.get was called with correct parameters
        mock_cache_service.get.assert_called_once()
        call_args = mock_cache_service.get.call_args
        assert call_args[0][0] == CacheType.EXPLANATION
        assert code in call_args[0]
        assert query in call_args[0]
        assert language in call_args[0]
    
    def test_end_to_end_explanation_flow(
        self,
        service,
        mock_bedrock_client,
        mock_translate_client,
        mock_cache_service,
        mock_dynamodb_client
    ):
        """Test complete end-to-end explanation flow"""
        code = "def factorial(n):\n    if n <= 1:\n        return 1\n    return n * factorial(n-1)"
        query = "Explain how this recursive function works"
        language = "hi"
        user_id = "test_user"
        
        response = service.explain_code(code, query, language, user_id)
        
        # Verify all components were called
        assert mock_cache_service.get.called
        assert mock_dynamodb_client.get_user_profile.called
        assert mock_bedrock_client.converse.called
        assert mock_translate_client.translate.called
        assert mock_cache_service.set.called
        
        # Verify response
        assert response.explanation is not None
        assert response.language == "hi"
        assert response.cached is False
        assert response.model_used in ["haiku", "sonnet"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
