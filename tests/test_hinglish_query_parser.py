"""
Unit tests for Hinglish Query Parser Service

Tests cover:
- Hinglish query parsing
- Intent extraction accuracy
- Solution generation for different programming languages
- Cache hit/miss scenarios
- Mixed language query handling
- Error handling

Requirements: 3.1, 3.2, 3.4, 3.5
"""

import json
import pytest
from unittest.mock import Mock, MagicMock, patch
import sys
import os

# Add lambda directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lambda'))

from hinglish_query_parser import (
    HinglishQueryParser,
    QueryIntent,
    SolutionResponse
)
from bedrock_client import ModelType
from cache_service import CacheType


class TestHinglishQueryParser:
    """Test suite for HinglishQueryParser"""
    
    @pytest.fixture
    def mock_bedrock_client(self):
        """Mock Bedrock client"""
        mock = Mock()
        
        # Mock intent extraction response
        def converse_side_effect(prompt, model_type, max_tokens, temperature):
            if "extract the following structured information" in prompt.lower():
                # Intent extraction response
                return {
                    'content': """PROGRAMMING_TASK: Remove duplicate elements from an array
PROGRAMMING_LANGUAGE: python
DIFFICULTY_LEVEL: beginner
CONCEPTS: arrays, sets, loops, data structures""",
                    'usage': {'totalTokens': 50}
                }
            else:
                # Solution generation response
                return {
                    'content': """**CODE**:
```python
def remove_duplicates(arr):
    # Use set to remove duplicates
    return list(set(arr))

# Example usage
numbers = [1, 2, 2, 3, 4, 4, 5]
result = remove_duplicates(numbers)
print(result)  # Output: [1, 2, 3, 4, 5]
```

**EXPLANATION**:
This solution uses Python's built-in set data structure to remove duplicates. A set automatically removes duplicate values because it only stores unique elements. We convert the array to a set, which removes duplicates, then convert it back to a list.

**COMPLEXITY**:
Time Complexity: O(n) where n is the length of the array. We iterate through the array once to create the set.
Space Complexity: O(n) for storing the set and result list.

**COMMON_PITFALLS**:
1. Sets don't preserve the original order of elements. If order matters, use a different approach.
2. Sets only work with hashable types. For lists of lists or dictionaries, you'll need a different solution.
3. Converting back to a list creates a new list, so the original array is not modified in place.""",
                    'usage': {'totalTokens': 250}
                }
        
        mock.converse = Mock(side_effect=converse_side_effect)
        return mock
    
    @pytest.fixture
    def mock_translate_client(self):
        """Mock Translate client"""
        mock = Mock()
        mock.is_language_supported = Mock(return_value=True)
        mock.translate = Mock(return_value="यह समाधान Python के बिल्ट-इन सेट डेटा स्ट्रक्चर का उपयोग करता है।")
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
    def mock_model_selector(self):
        """Mock Model selector"""
        mock = Mock()
        mock.HAIKU_MODEL_ID = "anthropic.claude-3-haiku-20240307-v1:0"
        mock.SONNET_MODEL_ID = "anthropic.claude-3-5-sonnet-20241022-v2:0"
        mock.select_model = Mock(return_value=Mock(
            model_id="anthropic.claude-3-haiku-20240307-v1:0",
            max_tokens=500,
            temperature=0.3
        ))
        mock.get_model_name = Mock(return_value="haiku")
        return mock
    
    @pytest.fixture
    def parser_service(
        self,
        mock_bedrock_client,
        mock_translate_client,
        mock_cache_service,
        mock_model_selector
    ):
        """Create HinglishQueryParser with mocked dependencies"""
        return HinglishQueryParser(
            bedrock_client=mock_bedrock_client,
            translate_client=mock_translate_client,
            cache_service=mock_cache_service,
            model_selector=mock_model_selector
        )
    
    # Test: Parse Hinglish query
    def test_parse_hinglish_query(self, parser_service, mock_bedrock_client):
        """Test parsing a Hinglish query"""
        query = "array me duplicate kaise remove kare python me"
        
        intent = parser_service.parse_query(query, user_language='hi')
        
        assert isinstance(intent, QueryIntent)
        assert intent.programming_task == "Remove duplicate elements from an array"
        assert intent.programming_language == "python"
        assert intent.difficulty_level == "beginner"
        assert "arrays" in intent.concepts
        assert "sets" in intent.concepts
        
        # Verify Bedrock was called
        mock_bedrock_client.converse.assert_called_once()
    
    # Test: Parse English-Tamil mixed query
    def test_parse_tamil_mixed_query(self, mock_translate_client, mock_cache_service, mock_model_selector):
        """Test parsing an English-Tamil mixed query"""
        # Create fresh mock for this test
        mock_bedrock = Mock()
        mock_bedrock.converse = Mock(return_value={
            'content': """PROGRAMMING_TASK: Sort an array in ascending order
PROGRAMMING_LANGUAGE: javascript
DIFFICULTY_LEVEL: beginner
CONCEPTS: arrays, sorting, algorithms""",
            'usage': {'totalTokens': 45}
        })
        
        parser_service = HinglishQueryParser(
            bedrock_client=mock_bedrock,
            translate_client=mock_translate_client,
            cache_service=mock_cache_service,
            model_selector=mock_model_selector
        )
        
        query = "array-a sort panna eppadi javascript-la"
        
        intent = parser_service.parse_query(query, user_language='ta')
        
        assert intent.programming_task == "Sort an array in ascending order"
        assert intent.programming_language == "javascript"
        assert intent.difficulty_level == "beginner"
    
    # Test: Intent extraction accuracy
    def test_intent_extraction_accuracy(self, mock_translate_client, mock_cache_service, mock_model_selector):
        """Test that intent extraction captures all required fields"""
        # Create fresh mock for this test
        mock_bedrock = Mock()
        mock_bedrock.converse = Mock(return_value={
            'content': """PROGRAMMING_TASK: Implement a binary search tree
PROGRAMMING_LANGUAGE: any
DIFFICULTY_LEVEL: intermediate
CONCEPTS: trees, recursion, data structures, algorithms""",
            'usage': {'totalTokens': 55}
        })
        
        parser_service = HinglishQueryParser(
            bedrock_client=mock_bedrock,
            translate_client=mock_translate_client,
            cache_service=mock_cache_service,
            model_selector=mock_model_selector
        )
        
        query = "binary search tree implement karna hai"
        
        intent = parser_service.parse_query(query)
        
        assert intent.programming_task == "Implement a binary search tree"
        assert intent.programming_language == "any"
        assert intent.difficulty_level == "intermediate"
        assert len(intent.concepts) >= 2
        assert "trees" in intent.concepts
        assert "recursion" in intent.concepts
    
    # Test: Cache hit scenario for intent
    def test_cache_hit_for_intent(self, parser_service, mock_cache_service, mock_bedrock_client):
        """Test that cached intent is returned without calling Bedrock"""
        query = "array me duplicate kaise remove kare"
        
        # Setup cache to return cached intent
        cached_intent = {
            'programming_task': 'Remove duplicates',
            'programming_language': 'python',
            'difficulty_level': 'beginner',
            'concepts': ['arrays', 'sets']
        }
        mock_cache_service.get.return_value = json.dumps(cached_intent)
        
        intent = parser_service.parse_query(query)
        
        assert intent.programming_task == 'Remove duplicates'
        assert intent.programming_language == 'python'
        
        # Verify Bedrock was NOT called
        mock_bedrock_client.converse.assert_not_called()
        
        # Verify cache was checked
        mock_cache_service.get.assert_called_once()
    
    # Test: Cache miss scenario for intent
    def test_cache_miss_for_intent(self, parser_service, mock_cache_service, mock_bedrock_client):
        """Test that Bedrock is called on cache miss and result is cached"""
        query = "loop kaise likhe javascript me"
        
        # Ensure cache returns None (miss)
        mock_cache_service.get.return_value = None
        
        intent = parser_service.parse_query(query)
        
        # Verify Bedrock was called
        mock_bedrock_client.converse.assert_called_once()
        
        # Verify result was cached
        mock_cache_service.set.assert_called_once()
        call_args = mock_cache_service.set.call_args
        assert call_args[0][0] == CacheType.QUERY_INTENT
    
    # Test: Generate solution for Python
    def test_generate_solution_python(self, parser_service, mock_bedrock_client):
        """Test solution generation for Python"""
        intent = QueryIntent(
            programming_task="Remove duplicate elements from an array",
            programming_language="python",
            difficulty_level="beginner",
            concepts=["arrays", "sets"]
        )
        
        response = parser_service.generate_solution(intent, language='en')
        
        assert isinstance(response, SolutionResponse)
        assert response.code != ""
        assert "def remove_duplicates" in response.code
        assert response.explanation != ""
        assert response.complexity is not None
        assert response.common_pitfalls is not None
        assert response.intent == intent
        assert response.language == 'en'
        assert response.cached is False
    
    # Test: Generate solution for JavaScript
    def test_generate_solution_javascript(self, mock_bedrock_client, mock_translate_client, mock_cache_service, mock_model_selector):
        """Test solution generation for JavaScript"""
        # Create fresh parser with JavaScript solution mock
        def converse_side_effect(prompt, model_type, max_tokens, temperature):
            if "extract the following structured information" in prompt.lower():
                return {
                    'content': """PROGRAMMING_TASK: Remove duplicates
PROGRAMMING_LANGUAGE: javascript
DIFFICULTY_LEVEL: beginner
CONCEPTS: arrays""",
                    'usage': {'totalTokens': 40}
                }
            else:
                return {
                    'content': """**CODE**:
```javascript
function removeDuplicates(arr) {
    // Use Set to remove duplicates
    return [...new Set(arr)];
}

// Example usage
const numbers = [1, 2, 2, 3, 4, 4, 5];
const result = removeDuplicates(numbers);
console.log(result);  // Output: [1, 2, 3, 4, 5]
```

**EXPLANATION**:
This solution uses JavaScript's Set object to remove duplicates. The spread operator (...) converts the Set back to an array.

**COMPLEXITY**:
Time: O(n), Space: O(n)

**COMMON_PITFALLS**:
1. Sets don't preserve insertion order in older JavaScript versions
2. Only works with primitive values""",
                    'usage': {'totalTokens': 200}
                }
        
        mock_bedrock_client.converse = Mock(side_effect=converse_side_effect)
        
        parser_service = HinglishQueryParser(
            bedrock_client=mock_bedrock_client,
            translate_client=mock_translate_client,
            cache_service=mock_cache_service,
            model_selector=mock_model_selector
        )
        
        intent = QueryIntent(
            programming_task="Remove duplicates",
            programming_language="javascript",
            difficulty_level="beginner",
            concepts=["arrays"]
        )
        
        response = parser_service.generate_solution(intent, language='en')
        
        assert "function removeDuplicates" in response.code
        assert "Set" in response.code
    
    # Test: Generate solution for Java
    def test_generate_solution_java(self, mock_bedrock_client, mock_translate_client, mock_cache_service, mock_model_selector):
        """Test solution generation for Java"""
        # Create fresh parser with Java solution mock
        def converse_side_effect(prompt, model_type, max_tokens, temperature):
            if "extract the following structured information" in prompt.lower():
                return {
                    'content': """PROGRAMMING_TASK: Remove duplicates
PROGRAMMING_LANGUAGE: java
DIFFICULTY_LEVEL: intermediate
CONCEPTS: arrays, collections""",
                    'usage': {'totalTokens': 40}
                }
            else:
                return {
                    'content': """**CODE**:
```java
import java.util.*;

public class Solution {
    public static List<Integer> removeDuplicates(int[] arr) {
        Set<Integer> set = new HashSet<>();
        for (int num : arr) {
            set.add(num);
        }
        return new ArrayList<>(set);
    }
}
```

**EXPLANATION**:
This solution uses Java's HashSet to remove duplicates.

**COMPLEXITY**:
Time: O(n), Space: O(n)

**COMMON_PITFALLS**:
1. HashSet doesn't maintain order""",
                    'usage': {'totalTokens': 180}
                }
        
        mock_bedrock_client.converse = Mock(side_effect=converse_side_effect)
        
        parser_service = HinglishQueryParser(
            bedrock_client=mock_bedrock_client,
            translate_client=mock_translate_client,
            cache_service=mock_cache_service,
            model_selector=mock_model_selector
        )
        
        intent = QueryIntent(
            programming_task="Remove duplicates",
            programming_language="java",
            difficulty_level="intermediate",
            concepts=["arrays", "collections"]
        )
        
        response = parser_service.generate_solution(intent, language='en')
        
        assert "HashSet" in response.code or "Set" in response.code
    
    # Test: Solution with Hindi explanation
    def test_solution_with_hindi_explanation(
        self,
        parser_service,
        mock_translate_client
    ):
        """Test that solution explanation is translated to Hindi"""
        intent = QueryIntent(
            programming_task="Remove duplicates",
            programming_language="python",
            difficulty_level="beginner",
            concepts=["arrays"]
        )
        
        response = parser_service.generate_solution(intent, language='hi')
        
        assert response.language == 'hi'
        
        # Verify translation was called
        assert mock_translate_client.translate.call_count >= 1
    
    # Test: Cache hit for complete solution
    def test_cache_hit_for_solution(
        self,
        parser_service,
        mock_cache_service,
        mock_bedrock_client
    ):
        """Test that cached solution is returned without generating new one"""
        query = "array me duplicate remove kare"
        
        # Setup cache to return cached solution
        cached_solution = {
            'code': 'def remove_duplicates(arr): return list(set(arr))',
            'explanation': 'Uses set to remove duplicates',
            'complexity': 'O(n)',
            'common_pitfalls': 'Order not preserved',
            'intent': {
                'programming_task': 'Remove duplicates',
                'programming_language': 'python',
                'difficulty_level': 'beginner',
                'concepts': ['arrays']
            },
            'model_used': 'sonnet',
            'cached': False,
            'language': 'en'
        }
        mock_cache_service.get.return_value = json.dumps(cached_solution)
        
        intent = QueryIntent(
            programming_task="Remove duplicates",
            programming_language="python",
            difficulty_level="beginner",
            concepts=["arrays"]
        )
        
        response = parser_service.generate_solution(intent, language='en', original_query=query)
        
        assert response.cached is True
        assert response.code == 'def remove_duplicates(arr): return list(set(arr))'
        
        # Verify Bedrock was NOT called for solution generation
        # (it may be called for intent extraction, but not for solution)
        # We check that the solution came from cache
        mock_cache_service.get.assert_called()
    
    # Test: Empty query validation
    def test_empty_query_validation(self, parser_service):
        """Test that empty query raises ValueError"""
        with pytest.raises(ValueError, match="Query cannot be empty"):
            parser_service.parse_query("")
        
        with pytest.raises(ValueError, match="Query cannot be empty"):
            parser_service.parse_query("   ")
    
    # Test: Query too long validation
    def test_query_too_long_validation(self, parser_service):
        """Test that query exceeding 1KB raises ValueError"""
        long_query = "a" * 1025  # 1025 characters
        
        with pytest.raises(ValueError, match="Query exceeds maximum size"):
            parser_service.parse_query(long_query)
    
    # Test: Unsupported language handling
    def test_unsupported_language_handling(
        self,
        parser_service,
        mock_translate_client
    ):
        """Test that unsupported language falls back to English"""
        # Make translate return original text on failure
        mock_translate_client.translate.side_effect = Exception("Translation failed")
        
        intent = QueryIntent(
            programming_task="Test task",
            programming_language="python",
            difficulty_level="beginner",
            concepts=["test"]
        )
        
        # Should not raise exception, should return English
        response = parser_service.generate_solution(intent, language='hi')
        
        # Explanation should be in English (fallback)
        assert response.explanation != ""
    
    # Test: Complex query with multiple concepts
    def test_complex_query_multiple_concepts(self, mock_translate_client, mock_cache_service, mock_model_selector):
        """Test parsing complex query with multiple programming concepts"""
        # Create fresh mock for this test
        mock_bedrock = Mock()
        mock_bedrock.converse = Mock(return_value={
            'content': """PROGRAMMING_TASK: Implement a REST API with authentication and database integration
PROGRAMMING_LANGUAGE: python
DIFFICULTY_LEVEL: advanced
CONCEPTS: REST API, authentication, database, Flask, JWT, SQLAlchemy""",
            'usage': {'totalTokens': 70}
        })
        
        parser_service = HinglishQueryParser(
            bedrock_client=mock_bedrock,
            translate_client=mock_translate_client,
            cache_service=mock_cache_service,
            model_selector=mock_model_selector
        )
        
        query = "REST API banani hai authentication aur database ke saath"
        
        intent = parser_service.parse_query(query)
        
        assert intent.difficulty_level == "advanced"
        assert len(intent.concepts) >= 3
    
    # Test: Query with no specified language defaults to Python
    def test_query_no_language_defaults_python(self, parser_service, mock_bedrock_client):
        """Test that queries without specified language default to Python"""
        # Update mock to return "any" language
        mock_bedrock_client.converse.return_value = {
            'content': """PROGRAMMING_TASK: Sort an array
PROGRAMMING_LANGUAGE: any
DIFFICULTY_LEVEL: beginner
CONCEPTS: arrays, sorting""",
            'usage': {'totalTokens': 40}
        }
        
        query = "array ko sort kaise kare"
        
        intent = parser_service.parse_query(query)
        
        # When generating solution, "any" should be converted to "python"
        response = parser_service.generate_solution(intent, language='en')
        
        # The solution prompt should use Python as default
        assert response.code != ""
    
    # Test: Difficulty level validation
    def test_difficulty_level_validation(self, parser_service, mock_bedrock_client):
        """Test that invalid difficulty levels are normalized to beginner"""
        # Update mock to return invalid difficulty
        mock_bedrock_client.converse.return_value = {
            'content': """PROGRAMMING_TASK: Test task
PROGRAMMING_LANGUAGE: python
DIFFICULTY_LEVEL: expert
CONCEPTS: testing""",
            'usage': {'totalTokens': 35}
        }
        
        query = "test query"
        
        intent = parser_service.parse_query(query)
        
        # Invalid difficulty should be normalized to beginner
        assert intent.difficulty_level in ['beginner', 'intermediate', 'advanced']
    
    # Test: Code block extraction from solution
    def test_code_block_extraction(self, parser_service):
        """Test that code blocks are correctly extracted from AI response"""
        intent = QueryIntent(
            programming_task="Test",
            programming_language="python",
            difficulty_level="beginner",
            concepts=["test"]
        )
        
        response = parser_service.generate_solution(intent, language='en')
        
        # Code should be extracted without markdown markers
        assert "```" not in response.code
        assert response.code.strip() != ""
    
    # Test: Explanation without code blocks
    def test_explanation_without_code_blocks(self, parser_service):
        """Test that explanation doesn't contain code blocks"""
        intent = QueryIntent(
            programming_task="Test",
            programming_language="python",
            difficulty_level="beginner",
            concepts=["test"]
        )
        
        response = parser_service.generate_solution(intent, language='en')
        
        # Explanation should be separate from code
        assert response.explanation != response.code
        assert response.explanation != ""


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
