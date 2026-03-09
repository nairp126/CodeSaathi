"""
Property-Based Tests for Code Review Service

This module contains property-based tests using Hypothesis to verify correctness
properties of the Code Review Service across all valid inputs.

Properties tested:
- Property 23: Code Review Structure
- Property 24: Code Review Explanation Completeness

Requirements: 6.1, 6.2, 6.6
"""

import json
import pytest
from unittest.mock import Mock, MagicMock, patch
from hypothesis import given, strategies as st, settings, HealthCheck
import sys
import os

# Add lambda directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lambda'))

from code_review_service import CodeReviewService, CodeReviewResponse


# Hypothesis strategies for generating test data
@st.composite
def code_strategy(draw):
    """Generate valid code snippets"""
    # Generate simple but valid code patterns
    patterns = [
        "def {func}():\n    return {value}",
        "function {func}() {{\n    return {value};\n}}",
        "public class {cls} {{\n    public void {func}() {{}}\n}}",
        "for i in range({n}):\n    print(i)",
        "const {var} = {value};",
    ]
    pattern = draw(st.sampled_from(patterns))
    
    # Fill in placeholders
    code = pattern.format(
        func=draw(st.sampled_from(['test', 'calculate', 'process', 'handle'])),
        cls=draw(st.sampled_from(['MyClass', 'Handler', 'Service'])),
        var=draw(st.sampled_from(['x', 'result', 'data'])),
        value=draw(st.sampled_from(['42', '100', '"hello"', 'True'])),
        n=draw(st.integers(min_value=1, max_value=10))
    )
    
    return code


@st.composite
def programming_language_strategy(draw):
    """Generate valid programming languages"""
    return draw(st.sampled_from(['python', 'javascript', 'java', 'cpp', 'typescript']))


@st.composite
def review_language_strategy(draw):
    """Generate valid review languages"""
    return draw(st.sampled_from(['en', 'hi', 'ta', 'te', 'bn', 'mr', 'gu']))


@st.composite
def user_id_strategy(draw):
    """Generate valid user IDs"""
    return f"user_{draw(st.integers(min_value=1, max_value=10000))}"


class TestCodeReviewProperties:
    """Property-based tests for Code Review Service"""
    
    @pytest.fixture
    def mock_bedrock_client(self):
        """Mock Bedrock client that returns valid review structure"""
        mock = Mock()
        
        def generate_review(*args, **kwargs):
            """Generate a valid structured review"""
            return {
                'output': {
                    'message': {
                        'content': [{
                            'text': """## What's Done Well
- Clear variable naming makes the code readable
- Good use of functions for code organization
- Proper indentation and formatting

## Bugs and Issues
- Missing input validation could cause runtime errors
- No error handling for edge cases
- Potential null/undefined reference

## Better Approaches
- Consider using list comprehension for better performance
- Use built-in functions instead of manual loops
- Apply design patterns for better maintainability

## Style Improvements
- Add docstrings to document function purpose
- Follow naming conventions (PEP 8 for Python)
- Break down complex functions into smaller ones

## Learning Resources
- Clean Code principles
- Language-specific best practices guide
- Error handling patterns

## Overall Assessment
Good foundation! Focus on adding input validation and improving documentation. Keep practicing and you'll continue to improve."""
                        }]
                    }
                }
            }
        
        mock.converse = Mock(side_effect=generate_review)
        return mock
    
    @pytest.fixture
    def mock_translate_client(self):
        """Mock Translate client"""
        mock = Mock()
        mock.translate_text = Mock(side_effect=lambda text, target_language: f"[{target_language}] {text}")
        return mock
    
    @pytest.fixture
    def mock_cache_service(self):
        """Mock Cache service"""
        mock = Mock()
        mock.get = Mock(return_value=None)
        mock.set = Mock()
        return mock
    
    @pytest.fixture
    def mock_dynamodb_client(self):
        """Mock DynamoDB client"""
        mock = Mock()
        mock.get_user_profile = Mock(return_value={
            'skill_level': 'beginner',
            'preferred_language': 'en'
        })
        mock.get_user_context = Mock(return_value={
            'completed_topics': [],
            'weak_areas': [],
            'frequent_errors': []
        })
        return mock
    
    @pytest.fixture
    def mock_model_selector(self):
        """Mock Model Selector"""
        mock = Mock()
        model_config = Mock()
        model_config.model_id = "anthropic.claude-3-5-sonnet-20241022-v2:0"
        model_config.max_tokens = 2048
        model_config.temperature = 0.7
        mock.select_model = Mock(return_value=model_config)
        return mock
    
    @pytest.fixture
    def code_review_service(
        self,
        mock_bedrock_client,
        mock_translate_client,
        mock_cache_service,
        mock_dynamodb_client,
        mock_model_selector
    ):
        """Create CodeReviewService instance with mocked dependencies"""
        return CodeReviewService(
            bedrock_client=mock_bedrock_client,
            translate_client=mock_translate_client,
            cache_service=mock_cache_service,
            dynamodb_client=mock_dynamodb_client,
            model_selector=mock_model_selector
        )
    
    # Feature: codesaathi-platform, Property 23: Code Review Structure
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(
        code=code_strategy(),
        programming_language=programming_language_strategy(),
        review_language=review_language_strategy(),
        user_id=user_id_strategy()
    )
    def test_property_23_code_review_structure(
        self,
        code_review_service,
        code,
        programming_language,
        review_language,
        user_id
    ):
        """
        Property 23: Code Review Structure
        
        For any code review request, the response should contain sections for:
        - What's done well
        - Bugs and issues
        - Better approaches
        - Style improvements
        - Learning resources
        - Overall assessment
        
        Validates: Requirements 6.1, 6.2
        """
        # Generate code review
        response = code_review_service.review_code(
            code=code,
            programming_language=programming_language,
            review_language=review_language,
            user_id=user_id
        )
        
        # Property: Response must have all required sections
        assert isinstance(response, CodeReviewResponse), "Response must be CodeReviewResponse"
        
        # Verify all required sections exist
        assert hasattr(response, 'whats_done_well'), "Must have 'whats_done_well' section"
        assert hasattr(response, 'bugs_and_issues'), "Must have 'bugs_and_issues' section"
        assert hasattr(response, 'better_approaches'), "Must have 'better_approaches' section"
        assert hasattr(response, 'style_improvements'), "Must have 'style_improvements' section"
        assert hasattr(response, 'learning_resources'), "Must have 'learning_resources' section"
        assert hasattr(response, 'overall_assessment'), "Must have 'overall_assessment' section"
        
        # Verify sections are of correct type
        assert isinstance(response.whats_done_well, list), "whats_done_well must be a list"
        assert isinstance(response.bugs_and_issues, list), "bugs_and_issues must be a list"
        assert isinstance(response.better_approaches, list), "better_approaches must be a list"
        assert isinstance(response.style_improvements, list), "style_improvements must be a list"
        assert isinstance(response.learning_resources, list), "learning_resources must be a list"
        assert isinstance(response.overall_assessment, str), "overall_assessment must be a string"
        
        # Verify at least some content exists (not all empty)
        total_items = (
            len(response.whats_done_well) +
            len(response.bugs_and_issues) +
            len(response.better_approaches) +
            len(response.style_improvements) +
            len(response.learning_resources)
        )
        assert total_items > 0, "Review must contain at least some feedback items"
        assert len(response.overall_assessment) > 0, "Overall assessment must not be empty"
    
    # Feature: codesaathi-platform, Property 24: Code Review Explanation Completeness
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(
        code=code_strategy(),
        programming_language=programming_language_strategy(),
        review_language=review_language_strategy(),
        user_id=user_id_strategy()
    )
    def test_property_24_code_review_explanation_completeness(
        self,
        code_review_service,
        code,
        programming_language,
        review_language,
        user_id
    ):
        """
        Property 24: Code Review Explanation Completeness
        
        For any improvement suggestion in a code review, there should be an
        accompanying explanation of why the improvement is beneficial.
        
        This property verifies that suggestions are not just listed but explained,
        making them educational rather than just prescriptive.
        
        Validates: Requirements 6.6
        """
        # Generate code review
        response = code_review_service.review_code(
            code=code,
            programming_language=programming_language,
            review_language=review_language,
            user_id=user_id
        )
        
        # Property: Each suggestion should have meaningful content (not just single words)
        # This indicates explanations are provided, not just bullet points
        
        # Check better approaches have explanations
        for approach in response.better_approaches:
            assert len(approach) > 10, (
                f"Better approach suggestion too short (likely missing explanation): '{approach}'"
            )
            # Should contain explanatory words
            explanatory_indicators = [
                'because', 'since', 'for', 'to', 'will', 'can', 'should',
                'better', 'improve', 'help', 'allow', 'enable', 'make',
                'performance', 'readability', 'maintainability'
            ]
            has_explanation = any(
                indicator in approach.lower() 
                for indicator in explanatory_indicators
            )
            assert has_explanation or len(approach) > 30, (
                f"Suggestion appears to lack explanation: '{approach}'"
            )
        
        # Check style improvements have explanations
        for improvement in response.style_improvements:
            assert len(improvement) > 10, (
                f"Style improvement too short (likely missing explanation): '{improvement}'"
            )
        
        # Check bugs and issues have explanations
        for issue in response.bugs_and_issues:
            assert len(issue) > 10, (
                f"Bug/issue description too short (likely missing explanation): '{issue}'"
            )
        
        # Overall assessment should be substantial
        assert len(response.overall_assessment) > 20, (
            "Overall assessment should be a meaningful summary, not just a few words"
        )
    
    def test_property_23_with_specific_example(self, code_review_service):
        """
        Concrete example test for Property 23: Code Review Structure
        
        This test uses a specific example to verify the property holds.
        """
        code = """def calculate_sum(numbers):
    total = 0
    for num in numbers:
        total = total + num
    return total"""
        
        response = code_review_service.review_code(
            code=code,
            programming_language='python',
            review_language='en',
            user_id='test_user'
        )
        
        # Verify structure
        assert len(response.whats_done_well) > 0
        assert len(response.bugs_and_issues) > 0 or len(response.better_approaches) > 0
        assert len(response.style_improvements) > 0
        assert len(response.learning_resources) > 0
        assert response.overall_assessment != ""
    
    def test_property_24_with_specific_example(self, code_review_service):
        """
        Concrete example test for Property 24: Code Review Explanation Completeness
        
        This test uses a specific example to verify explanations are provided.
        """
        code = """function add(a, b) {
    return a + b;
}"""
        
        response = code_review_service.review_code(
            code=code,
            programming_language='javascript',
            review_language='en',
            user_id='test_user'
        )
        
        # Verify suggestions have meaningful content
        all_suggestions = (
            response.better_approaches +
            response.style_improvements +
            response.bugs_and_issues
        )
        
        for suggestion in all_suggestions:
            # Each suggestion should be more than just a title
            assert len(suggestion) > 10, f"Suggestion too short: '{suggestion}'"
    
    def test_code_review_preserves_original_code(self, code_review_service):
        """
        Test that original code is preserved in response
        
        This ensures the user can reference what was reviewed.
        """
        original_code = "def test():\n    pass"
        
        response = code_review_service.review_code(
            code=original_code,
            programming_language='python',
            review_language='en',
            user_id='test_user'
        )
        
        assert response.code == original_code
    
    def test_code_review_includes_metadata(self, code_review_service):
        """
        Test that review includes metadata about languages used
        """
        response = code_review_service.review_code(
            code="const x = 42;",
            programming_language='javascript',
            review_language='hi',
            user_id='test_user'
        )
        
        assert response.language == 'javascript'
        assert response.review_language == 'hi'
