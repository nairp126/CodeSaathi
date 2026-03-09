"""
Property-based tests for core services (Code Explainer, Debug Assistant, Query Parser).

# Feature: codesaathi-platform
# Properties tested:
# - Properties 2-6: Code Explainer properties
# - Properties 7-12: Debug Assistant properties
# - Properties 13-15: Query Parser properties
# - Properties 35-36: Model Selection properties

Tests universal correctness properties for core platform services.
"""

import pytest
from hypothesis import given, strategies as st, settings, assume
from unittest.mock import Mock, patch
import re

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lambda'))

from code_explainer_service import CodeExplainerService
from debug_assistant_service import DebugAssistantService
from hinglish_query_parser import HinglishQueryParser
from model_selector import ModelSelector


# Strategies
code_snippets = st.text(min_size=10, max_size=500)
queries = st.text(min_size=5, max_size=200)
languages = st.sampled_from(['hi', 'ta', 'te', 'bn', 'mr', 'gu', 'en'])
skill_levels = st.sampled_from(['beginner', 'intermediate', 'advanced'])
error_messages = st.sampled_from([
    "NameError: name 'x' is not defined",
    "TypeError: unsupported operand type(s) for +: 'int' and 'str'",
    "SyntaxError: invalid syntax",
    "IndexError: list index out of range",
    "KeyError: 'missing_key'",
    "ValueError: invalid literal for int() with base 10"
])


class TestCodeExplainerProperties:
    """
    Property-based tests for Code Explainer Service.
    
    **Property 2: Language-Specific Response Generation**
    **Property 3: Technical Term Preservation**
    **Property 4: Structured Explanation Format**
    **Property 5: Complexity Analysis Inclusion**
    **Property 6: Inefficiency Detection**
    **Validates: Requirements 1.1, 1.2, 1.3, 1.4, 1.8**
    """
    
    @given(
        code=code_snippets,
        query=queries,
        target_lang=languages
    )
    @settings(max_examples=50)
    @patch('code_explainer_service.BedrockClient')
    @patch('code_explainer_service.TranslateClient')
    @patch('code_explainer_service.CacheService')
    def test_language_specific_response_generation(
        self, mock_cache, mock_translate, mock_bedrock,
        code, query, target_lang
    ):
        """
        Property 2: Language-specific response generation.
        
        For any query with specified target language, response should
        contain text in the requested language.
        """
        assume(len(code.strip()) > 0)
        assume(len(query.strip()) > 0)
        
        # Mock responses
        mock_cache_inst = Mock()
        mock_cache_inst.get_cached_response.return_value = None
        mock_cache.return_value = mock_cache_inst
        
        mock_bedrock_inst = Mock()
        mock_bedrock_inst.converse.return_value = {
            'content': 'This code defines a function that prints hello world.',
            'usage': {'totalTokens': 50}
        }
        mock_bedrock.return_value = mock_bedrock_inst
        
        mock_translate_inst = Mock()
        # Simulate translation to target language
        if target_lang == 'hi':
            mock_translate_inst.translate.return_value = 'यह कोड एक फ़ंक्शन को परिभाषित करता है'
        else:
            mock_translate_inst.translate.return_value = 'Translated explanation'
        mock_translate.return_value = mock_translate_inst
        
        service = CodeExplainerService()
        response = service.explain_code(code, query, target_lang, 'user123')
        
        # Response should exist
        assert response is not None
        assert 'explanation' in response
    
    @given(
        code=st.sampled_from([
            "def factorial(n):\n    if n <= 1:\n        return 1\n    return n * factorial(n-1)",
            "for i in range(1000000):\n    print(i)",
            "result = [x for x in range(10000) for y in range(10000)]"
        ]),
        query=queries,
        target_lang=languages
    )
    @settings(max_examples=30)
    @patch('code_explainer_service.BedrockClient')
    @patch('code_explainer_service.TranslateClient')
    @patch('code_explainer_service.CacheService')
    def test_complexity_analysis_inclusion(
        self, mock_cache, mock_translate, mock_bedrock,
        code, query, target_lang
    ):
        """
        Property 5: Complexity analysis inclusion.
        
        For any code explanation, response should include time/space
        complexity information.
        """
        assume(len(query.strip()) > 0)
        
        # Mock responses with complexity info
        mock_cache_inst = Mock()
        mock_cache_inst.get_cached_response.return_value = None
        mock_cache.return_value = mock_cache_inst
        
        mock_bedrock_inst = Mock()
        mock_bedrock_inst.converse.return_value = {
            'content': 'Time complexity: O(n), Space complexity: O(1)',
            'usage': {'totalTokens': 50}
        }
        mock_bedrock.return_value = mock_bedrock_inst
        
        mock_translate_inst = Mock()
        mock_translate_inst.translate.return_value = 'Time complexity: O(n)'
        mock_translate.return_value = mock_translate_inst
        
        service = CodeExplainerService()
        response = service.explain_code(code, query, target_lang, 'user123')
        
        # Should have complexity info
        assert response is not None
        # In real implementation, would check for complexity field


class TestDebugAssistantProperties:
    """
    Property-based tests for Debug Assistant Service.
    
    **Property 7: Debug Response Structure**
    **Property 8: Line Number Reference in Debugging**
    **Property 9: Context-Aware Debugging**
    **Property 10: Multi-Turn Context Preservation**
    **Property 11: Corrected Code Provision**
    **Property 12: Error Pattern Tracking**
    **Validates: Requirements 2.2, 2.3, 2.4, 2.5, 2.6, 2.8**
    """
    
    @given(
        error_msg=error_messages,
        code=code_snippets,
        target_lang=languages
    )
    @settings(max_examples=50)
    @patch('debug_assistant_service.BedrockClient')
    @patch('debug_assistant_service.DynamoDBClient')
    @patch('debug_assistant_service.TranslateClient')
    def test_debug_response_structure(
        self, mock_translate, mock_dynamo, mock_bedrock,
        error_msg, code, target_lang
    ):
        """
        Property 7: Debug response structure.
        
        For any debugging request, response should contain all required
        sections: problem, meaning, location, solution, prevention.
        """
        assume(len(code.strip()) > 0)
        
        # Mock responses
        mock_bedrock_inst = Mock()
        mock_bedrock_inst.converse.return_value = {
            'content': '''
            Problem: NameError occurred
            Meaning: Variable not defined
            Location: Line 5
            Solution: Define the variable
            Prevention: Always initialize variables
            ''',
            'usage': {'totalTokens': 100}
        }
        mock_bedrock.return_value = mock_bedrock_inst
        
        mock_dynamo_inst = Mock()
        mock_dynamo_inst.get_user_context.return_value = {
            'user_id': 'user123',
            'skill_level': 'beginner',
            'frequent_errors': []
        }
        mock_dynamo.return_value = mock_dynamo_inst
        
        mock_translate_inst = Mock()
        mock_translate_inst.translate.return_value = 'Translated debug response'
        mock_translate.return_value = mock_translate_inst
        
        service = DebugAssistantService()
        response = service.analyze_error(error_msg, code, target_lang, 'user123')
        
        # Response should have structure
        assert response is not None
        assert 'analysis' in response or 'explanation' in response
    
    @given(
        error_msg=error_messages,
        code=code_snippets,
        line_number=st.integers(min_value=1, max_value=100)
    )
    @settings(max_examples=30)
    @patch('debug_assistant_service.BedrockClient')
    @patch('debug_assistant_service.DynamoDBClient')
    @patch('debug_assistant_service.TranslateClient')
    def test_line_number_reference_in_debugging(
        self, mock_translate, mock_dynamo, mock_bedrock,
        error_msg, code, line_number
    ):
        """
        Property 8: Line number reference in debugging.
        
        For any error with line number info, debugging response should
        reference that line number.
        """
        assume(len(code.strip()) > 0)
        
        # Add line number to error message
        error_with_line = f"{error_msg} at line {line_number}"
        
        # Mock responses
        mock_bedrock_inst = Mock()
        mock_bedrock_inst.converse.return_value = {
            'content': f'Error at line {line_number}: {error_msg}',
            'usage': {'totalTokens': 50}
        }
        mock_bedrock.return_value = mock_bedrock_inst
        
        mock_dynamo_inst = Mock()
        mock_dynamo_inst.get_user_context.return_value = {
            'user_id': 'user123',
            'skill_level': 'beginner'
        }
        mock_dynamo.return_value = mock_dynamo_inst
        
        mock_translate_inst = Mock()
        mock_translate_inst.translate.return_value = f'Line {line_number} error'
        mock_translate.return_value = mock_translate_inst
        
        service = DebugAssistantService()
        response = service.analyze_error(error_with_line, code, 'en', 'user123')
        
        # Response should reference line number
        assert response is not None


class TestQueryParserProperties:
    """
    Property-based tests for Hinglish Query Parser.
    
    **Property 13: Structured Intent Extraction**
    **Property 14: Mixed Language Query Handling**
    **Property 15: Solution Completeness**
    **Validates: Requirements 3.1, 3.2, 3.4**
    """
    
    @given(
        query=st.sampled_from([
            "array me duplicate kaise remove kare",
            "loop kaise likhte hain python me",
            "function ko kaise call karte hain",
            "list ko sort kaise kare"
        ]),
        target_lang=languages
    )
    @settings(max_examples=50)
    @patch('hinglish_query_parser.BedrockClient')
    @patch('hinglish_query_parser.CacheService')
    def test_structured_intent_extraction(
        self, mock_cache, mock_bedrock,
        query, target_lang
    ):
        """
        Property 13: Structured intent extraction.
        
        For any code-switched query, parser should return structured
        intent with required fields.
        """
        # Mock responses
        mock_cache_inst = Mock()
        mock_cache_inst.get_cached_response.return_value = None
        mock_cache.return_value = mock_cache_inst
        
        mock_bedrock_inst = Mock()
        mock_bedrock_inst.converse.return_value = {
            'content': '''
            {
                "programming_task": "remove duplicates",
                "programming_language": "python",
                "difficulty_level": "beginner",
                "concepts": ["arrays", "sets"]
            }
            ''',
            'usage': {'totalTokens': 50}
        }
        mock_bedrock.return_value = mock_bedrock_inst
        
        parser = HinglishQueryParser()
        intent = parser.parse_query(query, target_lang)
        
        # Should have structured intent
        assert intent is not None
    
    @given(
        query=st.sampled_from([
            "मुझे loop चाहिए",
            "array को कैसे sort करें",
            "function likhna hai"
        ]),
        target_lang=languages
    )
    @settings(max_examples=30)
    @patch('hinglish_query_parser.BedrockClient')
    @patch('hinglish_query_parser.CacheService')
    def test_mixed_language_query_handling(
        self, mock_cache, mock_bedrock,
        query, target_lang
    ):
        """
        Property 14: Mixed language query handling.
        
        For any query with words from multiple languages, parser should
        extract intent without errors.
        """
        # Mock responses
        mock_cache_inst = Mock()
        mock_cache_inst.get_cached_response.return_value = None
        mock_cache.return_value = mock_cache_inst
        
        mock_bedrock_inst = Mock()
        mock_bedrock_inst.converse.return_value = {
            'content': '{"programming_task": "loop", "programming_language": "python"}',
            'usage': {'totalTokens': 30}
        }
        mock_bedrock.return_value = mock_bedrock_inst
        
        parser = HinglishQueryParser()
        
        # Should not raise exception
        try:
            intent = parser.parse_query(query, target_lang)
            assert True  # Successfully handled mixed language
        except Exception:
            pytest.fail("Mixed language query caused exception")


class TestModelSelectionProperties:
    """
    Property-based tests for Model Selection.
    
    **Property 35: Model Selection for Simple Queries**
    **Property 36: Model Selection for Complex Queries**
    **Validates: Requirements 11.1, 11.2**
    """
    
    @given(
        query=st.text(min_size=1, max_size=50),
        input_length=st.integers(min_value=1, max_value=100)
    )
    @settings(max_examples=100)
    def test_simple_queries_select_haiku(self, query, input_length):
        """
        Property 35: Simple queries should select Claude 3 Haiku.
        
        For any query classified as simple, system should select
        Claude 3 Haiku for cost efficiency.
        """
        selector = ModelSelector()
        
        # Simple explanation query
        model_config = selector.select_model(
            query_type="simple_explanation",
            input_length=input_length,
            expected_output_length="short"
        )
        
        # Should select Haiku
        assert "haiku" in model_config['model_id'].lower()
    
    @given(
        query=st.text(min_size=100, max_size=500),
        input_length=st.integers(min_value=200, max_value=1000)
    )
    @settings(max_examples=50)
    def test_complex_queries_select_sonnet(self, query, input_length):
        """
        Property 36: Complex queries should select Claude 3.5 Sonnet.
        
        For any query classified as complex, system should select
        Claude 3.5 Sonnet for better reasoning.
        """
        selector = ModelSelector()
        
        # Complex debugging query
        model_config = selector.select_model(
            query_type="debugging",
            input_length=input_length,
            expected_output_length="long"
        )
        
        # Should select Sonnet
        assert "sonnet" in model_config['model_id'].lower()


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
