"""
Unit tests for Code Review Service
"""

import pytest
import json
import sys
from pathlib import Path
from unittest.mock import Mock, MagicMock, patch

# Add lambda directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'lambda'))

from code_review_service import CodeReviewService, CodeReviewResponse


@pytest.fixture
def mock_bedrock_client():
    """Mock Bedrock client"""
    client = Mock()
    client.converse = Mock(return_value={
        'output': {
            'message': {
                'content': [{
                    'text': """## What's Done Well
- Good variable naming
- Clear function structure

## Bugs and Issues
- Missing input validation
- Potential null pointer exception

## Better Approaches
- Use list comprehension instead of loop
- Consider using built-in functions

## Style Improvements
- Add docstrings
- Follow PEP 8 naming conventions

## Learning Resources
- Python best practices
- Error handling patterns

## Overall Assessment
Good start! Focus on adding input validation and improving code documentation."""
                }]
            }
        }
    })
    return client


@pytest.fixture
def mock_translate_client():
    """Mock Translate client"""
    client = Mock()
    client.translate_text = Mock(side_effect=lambda text, target_language: f"[{target_language}] {text}")
    return client


@pytest.fixture
def mock_cache_service():
    """Mock Cache service"""
    service = Mock()
    service.get = Mock(return_value=None)
    service.set = Mock()
    return service


@pytest.fixture
def mock_dynamodb_client():
    """Mock DynamoDB client"""
    client = Mock()
    client.get_user_profile = Mock(return_value={
        'skill_level': 'beginner',
        'preferred_language': 'hi'
    })
    client.get_user_context = Mock(return_value={
        'completed_topics': ['variables', 'loops'],
        'weak_areas': ['error handling'],
        'frequent_errors': []
    })
    return client


@pytest.fixture
def mock_model_selector():
    """Mock Model Selector"""
    selector = Mock()
    model_config = Mock()
    model_config.model_id = "anthropic.claude-3-5-sonnet-20241022-v2:0"
    model_config.max_tokens = 2048
    model_config.temperature = 0.7
    selector.select_model = Mock(return_value=model_config)
    return selector


@pytest.fixture
def code_review_service(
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


def test_review_code_success(code_review_service, mock_bedrock_client):
    """Test successful code review generation"""
    code = "def add(a, b):\n    return a + b"
    programming_language = "python"
    review_language = "en"
    user_id = "user123"
    
    response = code_review_service.review_code(
        code=code,
        programming_language=programming_language,
        review_language=review_language,
        user_id=user_id
    )
    
    # Verify response structure
    assert isinstance(response, CodeReviewResponse)
    assert response.code == code
    assert response.language == programming_language
    assert response.review_language == review_language
    assert len(response.whats_done_well) > 0
    assert len(response.bugs_and_issues) > 0
    assert len(response.better_approaches) > 0
    assert len(response.style_improvements) > 0
    assert len(response.learning_resources) > 0
    assert response.overall_assessment != ""
    assert response.cached == False
    
    # Verify Bedrock was called
    mock_bedrock_client.converse.assert_called_once()


def test_review_code_with_cache_hit(code_review_service, mock_cache_service, mock_bedrock_client):
    """Test code review with cache hit"""
    code = "def multiply(x, y):\n    return x * y"
    programming_language = "python"
    review_language = "en"
    user_id = "user123"
    
    # Setup cache to return a cached review
    cached_review = {
        'code': code,
        'language': programming_language,
        'review_language': review_language,
        'whats_done_well': ['Good function'],
        'bugs_and_issues': [],
        'better_approaches': [],
        'style_improvements': ['Add docstring'],
        'learning_resources': ['Python docs'],
        'overall_assessment': 'Good work!'
    }
    mock_cache_service.get = Mock(return_value=json.dumps(cached_review))
    
    response = code_review_service.review_code(
        code=code,
        programming_language=programming_language,
        review_language=review_language,
        user_id=user_id
    )
    
    # Verify cached response
    assert response.cached == True
    assert response.whats_done_well == ['Good function']
    
    # Verify Bedrock was NOT called
    mock_bedrock_client.converse.assert_not_called()


def test_review_code_with_translation(code_review_service, mock_translate_client):
    """Test code review with translation to Hindi"""
    code = "function greet() { console.log('Hello'); }"
    programming_language = "javascript"
    review_language = "hi"
    user_id = "user123"
    
    response = code_review_service.review_code(
        code=code,
        programming_language=programming_language,
        review_language=review_language,
        user_id=user_id
    )
    
    # Verify translation was called
    assert mock_translate_client.translate_text.called
    
    # Verify translated content
    assert '[hi]' in response.overall_assessment or response.overall_assessment != ""


def test_review_code_considers_skill_level(code_review_service, mock_dynamodb_client, mock_bedrock_client):
    """Test that code review considers user skill level"""
    code = "def test(): pass"
    programming_language = "python"
    review_language = "en"
    user_id = "user123"
    
    # Set skill level to advanced
    mock_dynamodb_client.get_user_profile = Mock(return_value={
        'skill_level': 'advanced',
        'preferred_language': 'en'
    })
    
    response = code_review_service.review_code(
        code=code,
        programming_language=programming_language,
        review_language=review_language,
        user_id=user_id
    )
    
    # Verify Bedrock was called with prompt containing skill level
    call_args = mock_bedrock_client.converse.call_args
    messages = call_args[1]['messages']
    prompt = messages[0]['content'][0]['text']
    
    assert 'advanced' in prompt.lower()


def test_review_code_empty_code_raises_error(code_review_service):
    """Test that empty code raises ValueError"""
    with pytest.raises(ValueError, match="Code cannot be empty"):
        code_review_service.review_code(
            code="",
            programming_language="python",
            review_language="en",
            user_id="user123"
        )


def test_review_code_too_large_raises_error(code_review_service):
    """Test that code exceeding 10KB raises ValueError"""
    large_code = "x = 1\n" * 2000  # > 10KB
    
    with pytest.raises(ValueError, match="exceeds maximum size"):
        code_review_service.review_code(
            code=large_code,
            programming_language="python",
            review_language="en",
            user_id="user123"
        )


def test_review_code_unsupported_language_raises_error(code_review_service):
    """Test that unsupported programming language raises ValueError"""
    with pytest.raises(ValueError, match="Unsupported programming language"):
        code_review_service.review_code(
            code="code here",
            programming_language="cobol",
            review_language="en",
            user_id="user123"
        )


def test_review_code_unsupported_review_language_raises_error(code_review_service):
    """Test that unsupported review language raises ValueError"""
    with pytest.raises(ValueError, match="Unsupported review language"):
        code_review_service.review_code(
            code="def test(): pass",
            programming_language="python",
            review_language="fr",
            user_id="user123"
        )


def test_cache_key_generation_deterministic(code_review_service):
    """Test that cache key generation is deterministic"""
    code = "def test(): pass"
    programming_language = "python"
    review_language = "en"
    
    key1 = code_review_service._generate_cache_key(code, programming_language, review_language)
    key2 = code_review_service._generate_cache_key(code, programming_language, review_language)
    
    assert key1 == key2


def test_cache_key_different_for_different_inputs(code_review_service):
    """Test that different inputs produce different cache keys"""
    code1 = "def test1(): pass"
    code2 = "def test2(): pass"
    programming_language = "python"
    review_language = "en"
    
    key1 = code_review_service._generate_cache_key(code1, programming_language, review_language)
    key2 = code_review_service._generate_cache_key(code2, programming_language, review_language)
    
    assert key1 != key2


def test_parse_review_structure(code_review_service):
    """Test parsing of structured review from text"""
    review_text = """## What's Done Well
- Good naming
- Clear logic

## Bugs and Issues
- Missing validation

## Better Approaches
- Use built-in functions

## Style Improvements
- Add comments

## Learning Resources
- Python docs

## Overall Assessment
Good work!"""
    
    structure = code_review_service._parse_review_structure(review_text)
    
    assert len(structure['whats_done_well']) == 2
    assert len(structure['bugs_and_issues']) == 1
    assert len(structure['better_approaches']) == 1
    assert len(structure['style_improvements']) == 1
    assert len(structure['learning_resources']) == 1
    assert structure['overall_assessment'] == "Good work!"


def test_model_selection_uses_sonnet(code_review_service, mock_model_selector):
    """Test that code review always uses Sonnet for better analysis"""
    code = "def test(): pass"
    programming_language = "python"
    review_language = "en"
    user_id = "user123"
    
    code_review_service.review_code(
        code=code,
        programming_language=programming_language,
        review_language=review_language,
        user_id=user_id
    )
    
    # Verify model selector was called with code_review type
    mock_model_selector.select_model.assert_called_once()
    call_args = mock_model_selector.select_model.call_args
    assert call_args[1]['query_type'] == 'code_review'


def test_review_includes_weak_areas_context(code_review_service, mock_dynamodb_client, mock_bedrock_client):
    """Test that review prompt includes user's weak areas"""
    code = "def test(): pass"
    programming_language = "python"
    review_language = "en"
    user_id = "user123"
    
    # Set weak areas
    mock_dynamodb_client.get_user_context = Mock(return_value={
        'completed_topics': [],
        'weak_areas': ['error handling', 'async programming'],
        'frequent_errors': []
    })
    
    response = code_review_service.review_code(
        code=code,
        programming_language=programming_language,
        review_language=review_language,
        user_id=user_id
    )
    
    # Verify prompt includes weak areas
    call_args = mock_bedrock_client.converse.call_args
    messages = call_args[1]['messages']
    prompt = messages[0]['content'][0]['text']
    
    assert 'error handling' in prompt
    assert 'async programming' in prompt


def test_bedrock_failure_raises_exception(code_review_service, mock_bedrock_client):
    """Test that Bedrock failure raises exception"""
    mock_bedrock_client.converse = Mock(side_effect=Exception("Bedrock error"))
    
    with pytest.raises(Exception, match="Failed to generate code review"):
        code_review_service.review_code(
            code="def test(): pass",
            programming_language="python",
            review_language="en",
            user_id="user123"
        )


def test_response_to_dict(code_review_service):
    """Test CodeReviewResponse to_dict method"""
    response = CodeReviewResponse(
        code="def test(): pass",
        language="python",
        review_language="en",
        whats_done_well=["Good naming"],
        bugs_and_issues=["Missing validation"],
        better_approaches=["Use built-ins"],
        style_improvements=["Add docstring"],
        learning_resources=["Python docs"],
        overall_assessment="Good work!",
        cached=False
    )
    
    result = response.to_dict()
    
    assert isinstance(result, dict)
    assert result['code'] == "def test(): pass"
    assert result['language'] == "python"
    assert result['cached'] == False
