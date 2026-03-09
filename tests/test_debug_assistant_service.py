"""
Unit tests for Debug Assistant Service

Tests cover:
- Error analysis and debugging guidance
- Structured response parsing
- Multi-turn conversation context
- User context and error pattern tracking
- Translation and code preservation
- Error type extraction
- Programming language detection
- Error handling

Requirements: 2.1, 2.4, 2.8
"""

import json
import pytest
from unittest.mock import Mock, MagicMock, patch
from datetime import datetime
import sys
import os

# Add lambda directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lambda'))

from debug_assistant_service import DebugAssistantService, DebugResponse, ErrorPattern
from bedrock_client import ModelType
from model_selector import QueryType


class TestDebugAssistantService:
    """Test suite for DebugAssistantService"""
    
    @pytest.fixture
    def mock_bedrock_client(self):
        """Mock Bedrock client"""
        mock = Mock()
        mock.converse = Mock(return_value={
            'content': """**PROBLEM**: Division by zero error on line 3.

**MEANING**: The program is trying to divide a number by zero, which is mathematically undefined and causes a runtime error.

**LOCATION**: Line 3: `result = x / y` where y is 0.

**FIX**: 
1. Add a check before division: `if y != 0:`
2. Handle the zero case appropriately
3. Consider returning a default value or raising a custom error

**PREVENTION**: Always validate divisor values before performing division operations. Add input validation at the start of functions.

**CORRECTED_CODE**:
```python
def divide(x, y):
    if y == 0:
        return None  # or raise ValueError("Cannot divide by zero")
    return x / y
```""",
            'usage': {'totalTokens': 200}
        })
        return mock
    
    @pytest.fixture
    def mock_translate_client(self):
        """Mock Translate client"""
        mock = Mock()
        mock.is_language_supported = Mock(return_value=True)
        mock.translate = Mock(return_value="लाइन 3 पर शून्य से विभाजन त्रुटि।")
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
        mock.redis_client = Mock()
        mock.redis_client.get = Mock(return_value=None)
        mock.redis_client.setex = Mock(return_value=True)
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
        mock.get_user_context = Mock(return_value={
            'user_id': 'test_user',
            'context_type': 'errors',
            'frequent_errors': [
                {
                    'error_type': 'TypeError',
                    'count': 3,
                    'last_occurrence': '2024-01-01T00:00:00',
                    'language': 'python'
                }
            ]
        })
        mock.save_user_context = Mock(return_value=True)
        return mock
    
    @pytest.fixture
    def mock_model_selector(self):
        """Mock Model selector"""
        mock = Mock()
        mock.HAIKU_MODEL_ID = "anthropic.claude-3-haiku-20240307-v1:0"
        mock.SONNET_MODEL_ID = "anthropic.claude-3-5-sonnet-20241022-v2:0"
        mock.select_model = Mock(return_value=Mock(
            model_id="anthropic.claude-3-5-sonnet-20241022-v2:0",
            max_tokens=2048,
            temperature=0.7,
            model_name="Claude 3.5 Sonnet"
        ))
        mock.get_model_name = Mock(return_value="sonnet")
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
        """Create DebugAssistantService with mocked dependencies"""
        return DebugAssistantService(
            bedrock_client=mock_bedrock_client,
            translate_client=mock_translate_client,
            cache_service=mock_cache_service,
            dynamodb_client=mock_dynamodb_client,
            model_selector=mock_model_selector
        )
    
    # Test: Common error types (SyntaxError, TypeError, NameError)
    
    def test_analyze_syntax_error(self, service, mock_bedrock_client):
        """Test analysis of SyntaxError"""
        error_message = "SyntaxError: invalid syntax on line 5"
        code = "def hello()\n    print('missing colon')"
        language = "en"
        user_id = "test_user"
        
        response = service.analyze_error(error_message, code, language, user_id)
        
        assert isinstance(response, DebugResponse)
        assert response.problem is not None
        assert response.meaning is not None
        assert response.location is not None
        assert response.fix is not None
        assert response.prevention is not None
        assert response.language == "en"
        assert response.model_used == "sonnet"
        
        # Verify Bedrock was called
        mock_bedrock_client.converse.assert_called_once()
    
    def test_analyze_type_error(self, service, mock_bedrock_client):
        """Test analysis of TypeError"""
        error_message = "TypeError: unsupported operand type(s) for +: 'int' and 'str'"
        code = "x = 5\ny = '10'\nresult = x + y"
        language = "en"
        user_id = "test_user"
        
        response = service.analyze_error(error_message, code, language, user_id)
        
        assert isinstance(response, DebugResponse)
        assert response.problem is not None
        assert len(response.problem) > 0
        
        # Verify Bedrock was called with debugging query type
        mock_bedrock_client.converse.assert_called_once()
    
    def test_analyze_name_error(self, service, mock_bedrock_client):
        """Test analysis of NameError"""
        error_message = "NameError: name 'undefined_var' is not defined"
        code = "print(undefined_var)"
        language = "en"
        user_id = "test_user"
        
        response = service.analyze_error(error_message, code, language, user_id)
        
        assert isinstance(response, DebugResponse)
        assert response.problem is not None
        assert response.fix is not None
    
    # Test: Error message parsing
    
    def test_extract_error_type_syntax_error(self, service):
        """Test extraction of SyntaxError type"""
        error_message = "SyntaxError: invalid syntax"
        
        error_type = service._extract_error_type(error_message)
        
        assert error_type == "SyntaxError"
    
    def test_extract_error_type_type_error(self, service):
        """Test extraction of TypeError type"""
        error_message = "TypeError: cannot concatenate 'str' and 'int'"
        
        error_type = service._extract_error_type(error_message)
        
        assert error_type == "TypeError"
    
    def test_extract_error_type_name_error(self, service):
        """Test extraction of NameError type"""
        error_message = "NameError: name 'x' is not defined"
        
        error_type = service._extract_error_type(error_message)
        
        assert error_type == "NameError"
    
    def test_extract_error_type_unknown(self, service):
        """Test extraction of unknown error type"""
        error_message = "Something went wrong"
        
        error_type = service._extract_error_type(error_message)
        
        assert error_type == "UnknownError"
    
    def test_detect_programming_language_python(self, service):
        """Test detection of Python code"""
        code = "def hello():\n    print('Hello')\n    import sys"
        
        language = service._detect_programming_language(code)
        
        assert language == "python"
    
    def test_detect_programming_language_javascript(self, service):
        """Test detection of JavaScript code"""
        code = "function hello() {\n    const x = 5;\n    let y = 10;\n}"
        
        language = service._detect_programming_language(code)
        
        assert language == "javascript"
    
    def test_detect_programming_language_java(self, service):
        """Test detection of Java code"""
        code = "public class Hello {\n    private int x;\n    System.out.println('test');\n}"
        
        language = service._detect_programming_language(code)
        
        assert language == "java"
    
    def test_detect_programming_language_unknown(self, service):
        """Test detection of unknown language"""
        code = "some random text"
        
        language = service._detect_programming_language(code)
        
        assert language == "unknown"
    
    # Test: Conversation context management
    
    def test_conversation_id_generation(self, service):
        """Test conversation ID generation"""
        user_id = "test_user"
        
        conv_id = service._generate_conversation_id(user_id)
        
        assert conv_id.startswith(user_id)
        assert len(conv_id) > len(user_id)
    
    def test_conversation_history_empty(self, service, mock_cache_service):
        """Test getting empty conversation history"""
        conversation_id = "test_conv_123"
        mock_cache_service.redis_client.get = Mock(return_value=None)
        
        history = service._get_conversation_history(conversation_id)
        
        assert history == []
    
    def test_conversation_history_with_messages(self, service, mock_cache_service):
        """Test getting conversation history with messages"""
        conversation_id = "test_conv_123"
        history_data = [
            {
                'timestamp': '2024-01-01T00:00:00',
                'error': 'TypeError',
                'code': 'x = 5 + "10"',
                'response_summary': 'Type mismatch error'
            }
        ]
        mock_cache_service.redis_client.get = Mock(
            return_value=json.dumps(history_data)
        )
        
        history = service._get_conversation_history(conversation_id)
        
        assert len(history) == 1
        assert history[0]['error'] == 'TypeError'
    
    def test_update_conversation_history(self, service, mock_cache_service):
        """Test updating conversation history"""
        conversation_id = "test_conv_123"
        error_message = "TypeError: test"
        code = "x = 5"
        response = DebugResponse(
            problem="Type error",
            meaning="Type mismatch",
            location="Line 1",
            fix="Fix the types",
            prevention="Validate types",
            corrected_code="x = '5'",
            conversation_id=conversation_id,
            model_used="sonnet",
            language="en"
        )
        
        # Set up existing history
        mock_cache_service.redis_client.get = Mock(return_value=json.dumps([]))
        
        service._update_conversation_history(
            conversation_id,
            error_message,
            code,
            response
        )
        
        # Verify cache was updated
        mock_cache_service.redis_client.setex.assert_called_once()
        call_args = mock_cache_service.redis_client.setex.call_args
        assert call_args[0][0] == f"conversation:{conversation_id}"
        assert call_args[0][1] == 1800  # 30 minutes TTL
    
    def test_multi_turn_conversation_context(self, service, mock_cache_service, mock_bedrock_client):
        """Test multi-turn conversation with context"""
        conversation_id = "test_conv_123"
        error_message = "TypeError: second error"
        code = "y = 10"
        language = "en"
        user_id = "test_user"
        
        # Set up conversation history
        history_data = [
            {
                'timestamp': '2024-01-01T00:00:00',
                'error': 'TypeError: first error',
                'code': 'x = 5 + "10"',
                'response_summary': 'Type mismatch in addition'
            }
        ]
        mock_cache_service.redis_client.get = Mock(
            return_value=json.dumps(history_data)
        )
        
        response = service.analyze_error(
            error_message,
            code,
            language,
            user_id,
            conversation_id=conversation_id
        )
        
        assert response.conversation_id == conversation_id
        
        # Verify prompt included conversation history
        call_args = mock_bedrock_client.converse.call_args
        prompt = call_args[1]['prompt']
        assert 'Previous conversation' in prompt or 'first error' in prompt
    
    # Test: User context updates
    
    def test_track_error_pattern_new_error(self, service, mock_dynamodb_client):
        """Test tracking a new error pattern"""
        user_id = "test_user"
        error_message = "ValueError: invalid literal for int()"
        code = "x = int('abc')"
        
        # Set up empty error context
        mock_dynamodb_client.get_user_context = Mock(return_value=None)
        
        service._track_error_pattern(user_id, error_message, code)
        
        # Verify context was saved
        mock_dynamodb_client.save_user_context.assert_called_once()
        call_args = mock_dynamodb_client.save_user_context.call_args
        assert call_args[0][0] == user_id
        assert call_args[0][1] == 'errors'
        
        # Check that error pattern was added
        saved_data = call_args[0][2]
        assert 'frequent_errors' in saved_data
        assert len(saved_data['frequent_errors']) > 0
        assert saved_data['frequent_errors'][0]['error_type'] == 'ValueError'
        assert saved_data['frequent_errors'][0]['count'] == 1
    
    def test_track_error_pattern_existing_error(self, service, mock_dynamodb_client):
        """Test tracking an existing error pattern"""
        user_id = "test_user"
        error_message = "TypeError: test"
        code = "def func():\n    x = 5"  # Python code to match language detection
        
        # Set up existing error context with TypeError
        mock_dynamodb_client.get_user_context = Mock(return_value={
            'user_id': user_id,
            'context_type': 'errors',
            'frequent_errors': [
                {
                    'error_type': 'TypeError',
                    'count': 2,
                    'last_occurrence': '2024-01-01T00:00:00',
                    'language': 'python'
                }
            ]
        })
        
        service._track_error_pattern(user_id, error_message, code)
        
        # Verify context was saved with incremented count
        mock_dynamodb_client.save_user_context.assert_called_once()
        call_args = mock_dynamodb_client.save_user_context.call_args
        saved_data = call_args[0][2]
        
        # Find TypeError in saved data
        type_error = next(
            (e for e in saved_data['frequent_errors'] if e['error_type'] == 'TypeError'),
            None
        )
        assert type_error is not None
        assert type_error['count'] == 3  # Incremented from 2
    
    def test_user_context_with_frequent_errors(self, service, mock_dynamodb_client):
        """Test getting user context with frequent errors"""
        user_id = "test_user"
        
        context = service._get_user_context(user_id)
        
        assert 'skill_level' in context
        assert 'frequent_errors' in context
        assert len(context['frequent_errors']) > 0
        assert context['frequent_errors'][0]['error_type'] == 'TypeError'
    
    def test_user_context_default_for_new_user(self, service, mock_dynamodb_client):
        """Test default context for new user"""
        user_id = "new_user"
        mock_dynamodb_client.get_user_profile = Mock(return_value=None)
        mock_dynamodb_client.get_user_context = Mock(return_value=None)
        
        context = service._get_user_context(user_id)
        
        assert context['skill_level'] == 'beginner'
        assert context['preferred_language'] == 'en'
        assert context['frequent_errors'] == []
    
    # Test: Structured response parsing
    
    def test_parse_debug_response_complete(self, service):
        """Test parsing complete debug response"""
        debug_text = """**PROBLEM**: Division by zero.

**MEANING**: Cannot divide by zero.

**LOCATION**: Line 3.

**FIX**: Add validation.

**PREVENTION**: Check divisor.

**CORRECTED_CODE**:
```python
if y != 0:
    result = x / y
```"""
        
        parsed = service._parse_debug_response(debug_text)
        
        assert parsed['problem'] == "Division by zero."
        assert parsed['meaning'] == "Cannot divide by zero."
        assert parsed['location'] == "Line 3."
        assert parsed['fix'] == "Add validation."
        assert parsed['prevention'] == "Check divisor."
        assert parsed['corrected_code'] is not None
        assert 'if y != 0' in parsed['corrected_code']
    
    def test_parse_debug_response_missing_sections(self, service):
        """Test parsing debug response with missing sections"""
        debug_text = """**PROBLEM**: Some error occurred.
        
This is just some text without proper sections."""
        
        parsed = service._parse_debug_response(debug_text)
        
        # Should have problem (with extra text captured)
        assert 'Some error occurred' in parsed['problem']
        
        # Missing sections should have fallback text
        assert parsed['meaning'] is not None
        assert parsed['location'] is not None
        assert len(parsed['meaning']) > 0
        assert len(parsed['location']) > 0
    
    def test_parse_corrected_code_alternative_format(self, service):
        """Test parsing corrected code without language specifier"""
        debug_text = """**PROBLEM**: Error

**MEANING**: Test

**LOCATION**: Line 1

**FIX**: Fix it

**PREVENTION**: Prevent it

```
corrected code here
```"""
        
        parsed = service._parse_debug_response(debug_text)
        
        assert parsed['corrected_code'] is not None
        assert 'corrected code here' in parsed['corrected_code']
    
    # Test: Translation
    
    def test_analyze_error_with_translation(
        self,
        service,
        mock_bedrock_client,
        mock_translate_client
    ):
        """Test error analysis with translation to Hindi"""
        error_message = "TypeError: test"
        code = "x = 5"
        language = "hi"
        user_id = "test_user"
        
        response = service.analyze_error(error_message, code, language, user_id)
        
        assert response.language == "hi"
        
        # Verify translation was called for each section
        assert mock_translate_client.translate.call_count >= 5  # 5 sections
    
    def test_translate_debug_response(self, service, mock_translate_client):
        """Test translation of debug response"""
        structured_response = {
            'problem': 'Division by zero',
            'meaning': 'Cannot divide by zero',
            'location': 'Line 3',
            'fix': 'Add validation',
            'prevention': 'Check divisor',
            'corrected_code': 'if y != 0:\n    result = x / y'
        }
        
        translated = service._translate_debug_response(structured_response, 'hi')
        
        # Verify translation was called for text sections
        assert mock_translate_client.translate.call_count == 5
        
        # Corrected code should not be translated
        assert translated['corrected_code'] == 'if y != 0:\n    result = x / y'
    
    def test_translation_failure_fallback(self, service, mock_translate_client):
        """Test fallback to English when translation fails"""
        mock_translate_client.translate = Mock(side_effect=Exception("Translation failed"))
        
        structured_response = {
            'problem': 'Division by zero',
            'meaning': 'Cannot divide by zero',
            'location': 'Line 3',
            'fix': 'Add validation',
            'prevention': 'Check divisor',
            'corrected_code': None
        }
        
        result = service._translate_debug_response(structured_response, 'hi')
        
        # Should return original English text
        assert result['problem'] == 'Division by zero'
    
    # Test: Input validation
    
    def test_validate_inputs_empty_error_message(self, service):
        """Test validation with empty error message"""
        with pytest.raises(ValueError, match="Error message cannot be empty"):
            service._validate_inputs("", "code", "en")
    
    def test_validate_inputs_empty_code(self, service):
        """Test validation with empty code"""
        with pytest.raises(ValueError, match="Code cannot be empty"):
            service._validate_inputs("error", "", "en")
    
    def test_validate_inputs_error_message_too_large(self, service):
        """Test validation with error message exceeding 2KB"""
        large_error = "x" * 2049
        
        with pytest.raises(ValueError, match="Error message exceeds maximum size"):
            service._validate_inputs(large_error, "code", "en")
    
    def test_validate_inputs_code_too_large(self, service):
        """Test validation with code exceeding 10KB"""
        large_code = "x" * 10241
        
        with pytest.raises(ValueError, match="Code exceeds maximum size"):
            service._validate_inputs("error", large_code, "en")
    
    def test_validate_inputs_unsupported_language(self, service, mock_translate_client):
        """Test validation with unsupported language"""
        mock_translate_client.is_language_supported = Mock(return_value=False)
        
        with pytest.raises(ValueError, match="Unsupported language"):
            service._validate_inputs("error", "code", "xx")
    
    # Test: Model selection
    
    def test_always_uses_sonnet_for_debugging(self, service, mock_model_selector):
        """Test that debugging always uses Sonnet model"""
        error_message = "TypeError: test"
        code = "x = 5"
        language = "en"
        user_id = "test_user"
        
        service.analyze_error(error_message, code, language, user_id)
        
        # Verify model selector was called with DEBUGGING query type
        mock_model_selector.select_model.assert_called_once()
        call_args = mock_model_selector.select_model.call_args
        assert call_args[1]['query_type'] == QueryType.DEBUGGING
    
    # Test: Prompt building
    
    def test_prompt_building_beginner(self, service):
        """Test prompt building for beginner user"""
        error_message = "TypeError: test"
        code = "x = 5"
        user_context = {
            'skill_level': 'beginner',
            'preferred_language': 'en',
            'frequent_errors': []
        }
        conversation_history = []
        
        prompt = service._build_debug_prompt(
            error_message,
            code,
            user_context,
            conversation_history
        )
        
        assert 'beginner' in prompt.lower()
        assert 'encouraging' in prompt.lower() or 'patient' in prompt.lower()
        assert error_message in prompt
        assert code in prompt
        assert 'PROBLEM' in prompt
        assert 'MEANING' in prompt
        assert 'LOCATION' in prompt
        assert 'FIX' in prompt
        assert 'PREVENTION' in prompt
    
    def test_prompt_building_with_frequent_errors(self, service):
        """Test prompt building with frequent error context"""
        error_message = "TypeError: test"
        code = "x = 5"
        user_context = {
            'skill_level': 'intermediate',
            'preferred_language': 'en',
            'frequent_errors': [
                {'error_type': 'TypeError', 'count': 5},
                {'error_type': 'ValueError', 'count': 3}
            ]
        }
        conversation_history = []
        
        prompt = service._build_debug_prompt(
            error_message,
            code,
            user_context,
            conversation_history
        )
        
        assert 'TypeError' in prompt
        assert 'previously encountered' in prompt.lower() or 'frequent' in prompt.lower()
    
    # Test: Response object
    
    def test_debug_response_to_dict(self):
        """Test DebugResponse to_dict conversion"""
        response = DebugResponse(
            problem="Test problem",
            meaning="Test meaning",
            location="Line 1",
            fix="Test fix",
            prevention="Test prevention",
            corrected_code="fixed code",
            conversation_id="conv_123",
            model_used="sonnet",
            language="en"
        )
        
        result = response.to_dict()
        
        assert isinstance(result, dict)
        assert result['problem'] == "Test problem"
        assert result['meaning'] == "Test meaning"
        assert result['location'] == "Line 1"
        assert result['fix'] == "Test fix"
        assert result['prevention'] == "Test prevention"
        assert result['corrected_code'] == "fixed code"
        assert result['conversation_id'] == "conv_123"
        assert result['model_used'] == "sonnet"
        assert result['language'] == "en"
    
    # Test: End-to-end flow
    
    def test_end_to_end_debug_flow(
        self,
        service,
        mock_bedrock_client,
        mock_translate_client,
        mock_cache_service,
        mock_dynamodb_client
    ):
        """Test complete end-to-end debugging flow"""
        error_message = "ZeroDivisionError: division by zero"
        code = "def divide(x, y):\n    return x / y\n\nresult = divide(10, 0)"
        language = "hi"
        user_id = "test_user"
        
        response = service.analyze_error(error_message, code, language, user_id)
        
        # Verify all components were called
        assert mock_dynamodb_client.get_user_profile.called
        assert mock_dynamodb_client.get_user_context.called
        assert mock_bedrock_client.converse.called
        assert mock_translate_client.translate.called
        assert mock_cache_service.redis_client.setex.called  # Conversation history
        assert mock_dynamodb_client.save_user_context.called  # Error tracking
        
        # Verify response
        assert response.problem is not None
        assert response.meaning is not None
        assert response.location is not None
        assert response.fix is not None
        assert response.prevention is not None
        assert response.language == "hi"
        assert response.model_used == "sonnet"
        assert response.conversation_id is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
