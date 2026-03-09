"""
Debug Assistant Service for CodeSaathi Platform

This module provides interactive debugging help with error explanation and solutions
in user's native language. Integrates with Bedrock for AI-powered debugging assistance,
maintains conversation context, and tracks error patterns for personalized guidance.

Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8
"""

import json
import logging
import re
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, asdict
from datetime import datetime

from bedrock_client import BedrockClient, ModelType
from translate_client import TranslateClient
from cache_service import CacheService, CacheType
from dynamodb_client import DynamoDBClient
from model_selector import ModelSelector, QueryType

logger = logging.getLogger(__name__)


@dataclass
class DebugResponse:
    """Response from debug analysis request"""
    problem: str
    meaning: str
    location: str
    fix: str
    prevention: str
    corrected_code: Optional[str]
    conversation_id: str
    model_used: str
    language: str
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return asdict(self)


@dataclass
class ErrorPattern:
    """Represents a tracked error pattern for a user"""
    error_type: str
    count: int
    last_occurrence: str
    language: str  # Programming language


class DebugAssistantService:
    """
    Debug Assistant Service that provides interactive debugging help in native language.
    
    Features:
    - Root cause identification and explanation
    - Exact line number references
    - Structured responses (problem → meaning → location → fix → prevention)
    - Multi-turn conversation support
    - Context-aware debugging based on user history
    - Corrected code provision
    - Encouraging tone for beginners
    - Error pattern tracking for learning gap analysis
    """
    
    def __init__(
        self,
        bedrock_client: Optional[BedrockClient] = None,
        translate_client: Optional[TranslateClient] = None,
        cache_service: Optional[CacheService] = None,
        dynamodb_client: Optional[DynamoDBClient] = None,
        model_selector: Optional[ModelSelector] = None
    ):
        """
        Initialize Debug Assistant Service.
        
        Args:
            bedrock_client: AWS Bedrock client for AI debugging
            translate_client: Amazon Translate client for multilingual support
            cache_service: Cache service for conversation context
            dynamodb_client: DynamoDB client for user context and error patterns
            model_selector: Model selector (always uses Sonnet for better reasoning)
        """
        self.bedrock_client = bedrock_client or BedrockClient()
        self.translate_client = translate_client or TranslateClient()
        self.cache_service = cache_service or CacheService()
        self.dynamodb_client = dynamodb_client or DynamoDBClient()
        self.model_selector = model_selector or ModelSelector()
        
        logger.info("Initialized DebugAssistantService")
    
    def analyze_error(
        self,
        error_message: str,
        code: str,
        language: str,
        user_id: str,
        conversation_id: Optional[str] = None
    ) -> DebugResponse:
        """
        Analyzes error and provides debugging guidance in target language.
        
        Args:
            error_message: Error text from compiler/runtime
            code: Code snippet causing the error
            language: Target language for explanation (hi, ta, te, bn, mr, gu, en)
            user_id: User identifier
            conversation_id: Optional conversation ID for multi-turn debugging
            
        Returns:
            DebugResponse with structured debugging guidance
            
        Raises:
            ValueError: If inputs are invalid
            Exception: If analysis fails
        """
        # Validate inputs
        self._validate_inputs(error_message, code, language)
        
        # Generate or use existing conversation ID
        if not conversation_id:
            conversation_id = self._generate_conversation_id(user_id)
        
        logger.info(
            f"Analyzing error for user {user_id} "
            f"(conversation: {conversation_id}, language: {language})"
        )
        
        # Get user context for personalization
        user_context = self._get_user_context(user_id)
        
        # Get conversation history for multi-turn support
        conversation_history = self._get_conversation_history(conversation_id)
        
        # Build context-aware prompt
        prompt = self._build_debug_prompt(
            error_message,
            code,
            user_context,
            conversation_history
        )
        
        # Use Sonnet for better reasoning about code execution
        model_config = self.model_selector.select_model(
            query_type=QueryType.DEBUGGING,
            input_length=len(error_message) + len(code),
            expected_output_length="long"
        )
        
        # Generate debugging guidance using Bedrock
        debug_text = self._generate_debug_guidance(prompt, model_config)
        
        # Parse structured response
        structured_response = self._parse_debug_response(debug_text)
        
        # Translate if needed
        if language != 'en':
            structured_response = self._translate_debug_response(
                structured_response,
                language
            )
        
        # Create response
        response = DebugResponse(
            problem=structured_response['problem'],
            meaning=structured_response['meaning'],
            location=structured_response['location'],
            fix=structured_response['fix'],
            prevention=structured_response['prevention'],
            corrected_code=structured_response.get('corrected_code'),
            conversation_id=conversation_id,
            model_used=self.model_selector.get_model_name(model_config.model_id),
            language=language
        )
        
        # Update conversation history
        self._update_conversation_history(
            conversation_id,
            error_message,
            code,
            response
        )
        
        # Track error pattern for learning gap analysis
        self._track_error_pattern(user_id, error_message, code)
        
        logger.info(
            f"Generated debug guidance using {response.model_used} "
            f"(user: {user_id}, conversation: {conversation_id})"
        )
        
        return response
    
    def _validate_inputs(
        self,
        error_message: str,
        code: str,
        language: str
    ) -> None:
        """
        Validate input parameters.
        
        Args:
            error_message: Error message
            code: Source code
            language: Target language
            
        Raises:
            ValueError: If inputs are invalid
        """
        if not error_message or not error_message.strip():
            raise ValueError("Error message cannot be empty")
        
        if not code or not code.strip():
            raise ValueError("Code cannot be empty")
        
        if len(error_message) > 2048:  # 2KB limit
            raise ValueError("Error message exceeds maximum size of 2KB")
        
        if len(code) > 10240:  # 10KB limit
            raise ValueError("Code exceeds maximum size of 10KB")
        
        if not self.translate_client.is_language_supported(language):
            raise ValueError(
                f"Unsupported language: {language}. "
                f"Supported: {', '.join(self.translate_client.SUPPORTED_LANGUAGES.keys())}"
            )
    
    def _generate_conversation_id(self, user_id: str) -> str:
        """
        Generate a unique conversation ID.
        
        Args:
            user_id: User identifier
            
        Returns:
            Unique conversation ID
        """
        import uuid
        timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
        unique_id = str(uuid.uuid4())[:8]
        return f"{user_id}_{timestamp}_{unique_id}"
    
    def _get_user_context(self, user_id: str) -> Dict[str, Any]:
        """
        Get user context including skill level and debugging history.
        
        Args:
            user_id: User identifier
            
        Returns:
            User context dictionary
        """
        try:
            # Get user profile
            user_profile = self.dynamodb_client.get_user_profile(user_id)
            
            # Get error patterns
            error_context = self.dynamodb_client.get_user_context(
                user_id,
                'errors'
            )
            
            context = {
                'skill_level': 'beginner',
                'preferred_language': 'en',
                'frequent_errors': []
            }
            
            if user_profile:
                context['skill_level'] = user_profile.get('skill_level', 'beginner')
                context['preferred_language'] = user_profile.get('preferred_language', 'en')
            
            if error_context:
                context['frequent_errors'] = error_context.get('frequent_errors', [])
            
            return context
            
        except Exception as e:
            logger.warning(f"Failed to get user context: {e}")
            return {
                'skill_level': 'beginner',
                'preferred_language': 'en',
                'frequent_errors': []
            }
    
    def _get_conversation_history(
        self,
        conversation_id: str
    ) -> List[Dict[str, Any]]:
        """
        Get conversation history for multi-turn debugging.
        
        Args:
            conversation_id: Conversation identifier
            
        Returns:
            List of previous messages in conversation
        """
        try:
            # Try to get from cache (30-minute TTL)
            cache_key = f"conversation:{conversation_id}"
            cached_value = self.cache_service.redis_client.get(cache_key)
            
            if cached_value:
                history = json.loads(cached_value)
                logger.debug(
                    f"Retrieved conversation history: {len(history)} messages"
                )
                return history
            
            logger.debug("No conversation history found")
            return []
            
        except Exception as e:
            logger.warning(f"Failed to get conversation history: {e}")
            return []
    
    def _build_debug_prompt(
        self,
        error_message: str,
        code: str,
        user_context: Dict[str, Any],
        conversation_history: List[Dict[str, Any]]
    ) -> str:
        """
        Build context-aware debugging prompt.
        
        Args:
            error_message: Error message
            code: Source code
            user_context: User context with skill level and error history
            conversation_history: Previous messages in conversation
            
        Returns:
            Formatted prompt string
        """
        skill_level = user_context.get('skill_level', 'beginner')
        frequent_errors = user_context.get('frequent_errors', [])
        
        # Skill level descriptions
        skill_descriptions = {
            'beginner': 'a beginner programmer who is just learning to code',
            'intermediate': 'an intermediate programmer with some experience',
            'advanced': 'an advanced programmer with strong technical skills'
        }
        
        skill_desc = skill_descriptions.get(skill_level, skill_descriptions['beginner'])
        
        # Build tone guidance
        tone_guidance = ""
        if skill_level == 'beginner':
            tone_guidance = """
Use an encouraging and patient tone. Remember that errors are a normal part of learning.
Start with reassurance and explain concepts clearly without assuming prior knowledge.
"""
        
        # Build context about frequent errors
        error_context = ""
        if frequent_errors:
            error_types = [e.get('error_type', 'Unknown') for e in frequent_errors[:3]]
            error_context = f"""
Note: This user has previously encountered these error types: {', '.join(error_types)}.
If this error is related, mention that they've seen similar issues before and how this relates to their learning journey.
"""
        
        # Build conversation context
        conversation_context = ""
        if conversation_history:
            conversation_context = "\n\nPrevious conversation in this debugging session:\n"
            for i, msg in enumerate(conversation_history[-3:], 1):  # Last 3 messages
                conversation_context += f"\n{i}. User: {msg.get('error', 'N/A')[:100]}...\n"
                conversation_context += f"   Assistant: {msg.get('response_summary', 'N/A')[:100]}...\n"
        
        prompt = f"""You are a helpful debugging assistant helping {skill_desc}.
{tone_guidance}
{error_context}
{conversation_context}

Error Message:
```
{error_message}
```

Code:
```
{code}
```

Please provide a structured debugging response with the following sections:

**PROBLEM**: Identify what went wrong in 1-2 sentences.

**MEANING**: Explain what the error message means in simple terms. What is the program trying to tell us?

**LOCATION**: Point to the exact line(s) causing the issue. Reference line numbers if visible in the code.

**FIX**: Provide step-by-step instructions to fix the error. Be specific and actionable.

**PREVENTION**: Explain how to avoid this error in the future. What should they watch out for?

**CORRECTED_CODE**: Provide the corrected version of the code with comments explaining the changes.

Keep your explanation clear and appropriate for a {skill_level} level programmer. Use simple language but maintain technical accuracy."""
        
        return prompt
    
    def _generate_debug_guidance(
        self,
        prompt: str,
        model_config: Any
    ) -> str:
        """
        Generate debugging guidance using Bedrock.
        
        Args:
            prompt: Formatted prompt
            model_config: Model configuration
            
        Returns:
            Generated debugging guidance text
            
        Raises:
            Exception: If Bedrock call fails
        """
        try:
            # Always use Sonnet for debugging (better reasoning)
            response = self.bedrock_client.converse(
                prompt=prompt,
                model_type=ModelType.SONNET,
                max_tokens=model_config.max_tokens,
                temperature=model_config.temperature
            )
            
            debug_text = response['content']
            
            logger.debug(
                f"Generated debug guidance "
                f"(tokens: {response.get('usage', {}).get('totalTokens', 0)})"
            )
            
            return debug_text
            
        except Exception as e:
            logger.error(f"Failed to generate debug guidance: {e}")
            raise Exception(f"Failed to generate debug guidance: {str(e)}")
    
    def _parse_debug_response(self, debug_text: str) -> Dict[str, Any]:
        """
        Parse structured debugging response from AI output.
        
        Args:
            debug_text: Generated debugging guidance
            
        Returns:
            Dictionary with structured sections
        """
        sections = {
            'problem': '',
            'meaning': '',
            'location': '',
            'fix': '',
            'prevention': '',
            'corrected_code': None
        }
        
        # Patterns to extract sections
        patterns = {
            'problem': r'\*\*PROBLEM\*\*:?\s*([^\n]+(?:\n(?!\*\*)[^\n]+)*)',
            'meaning': r'\*\*MEANING\*\*:?\s*([^\n]+(?:\n(?!\*\*)[^\n]+)*)',
            'location': r'\*\*LOCATION\*\*:?\s*([^\n]+(?:\n(?!\*\*)[^\n]+)*)',
            'fix': r'\*\*FIX\*\*:?\s*([^\n]+(?:\n(?!\*\*)[^\n]+)*)',
            'prevention': r'\*\*PREVENTION\*\*:?\s*([^\n]+(?:\n(?!\*\*)[^\n]+)*)',
        }
        
        # Extract each section
        for section, pattern in patterns.items():
            match = re.search(pattern, debug_text, re.IGNORECASE | re.MULTILINE)
            if match:
                sections[section] = match.group(1).strip()
                logger.debug(f"Extracted {section}: {sections[section][:50]}...")
            else:
                logger.warning(f"Could not extract {section} from debug response")
                # Fallback: use a portion of the full text
                sections[section] = debug_text[:200] + "..."
        
        # Extract corrected code
        code_pattern = r'\*\*CORRECTED_CODE\*\*:?\s*```[^\n]*\n(.*?)```'
        code_match = re.search(code_pattern, debug_text, re.DOTALL | re.IGNORECASE)
        if code_match:
            sections['corrected_code'] = code_match.group(1).strip()
            logger.debug("Extracted corrected code")
        else:
            # Try alternative pattern without language specifier
            code_pattern_alt = r'```\n(.*?)```'
            code_matches = re.findall(code_pattern_alt, debug_text, re.DOTALL)
            if code_matches:
                # Take the last code block as corrected code
                sections['corrected_code'] = code_matches[-1].strip()
                logger.debug("Extracted corrected code (alternative pattern)")
        
        return sections
    
    def _translate_debug_response(
        self,
        structured_response: Dict[str, Any],
        target_language: str
    ) -> Dict[str, Any]:
        """
        Translate debugging response to target language while preserving code.
        
        Args:
            structured_response: Structured debugging response
            target_language: Target language code
            
        Returns:
            Translated structured response
        """
        try:
            # Translate each text section
            for section in ['problem', 'meaning', 'location', 'fix', 'prevention']:
                if structured_response[section]:
                    translated = self.translate_client.translate(
                        text=structured_response[section],
                        target_language=target_language,
                        source_language='en'
                    )
                    structured_response[section] = translated
            
            # Don't translate corrected_code
            logger.debug(f"Translated debug response to {target_language}")
            return structured_response
            
        except Exception as e:
            logger.warning(f"Translation failed, returning English: {e}")
            return structured_response
    
    def _update_conversation_history(
        self,
        conversation_id: str,
        error_message: str,
        code: str,
        response: DebugResponse
    ) -> None:
        """
        Update conversation history for multi-turn debugging.
        
        Args:
            conversation_id: Conversation identifier
            error_message: Error message
            code: Source code
            response: Debug response
        """
        try:
            # Get existing history
            history = self._get_conversation_history(conversation_id)
            
            # Add new message
            history.append({
                'timestamp': datetime.utcnow().isoformat(),
                'error': error_message,
                'code': code[:200],  # Store truncated code
                'response_summary': response.problem[:200]  # Store summary
            })
            
            # Keep only last 10 messages
            history = history[-10:]
            
            # Save to cache with 30-minute TTL
            cache_key = f"conversation:{conversation_id}"
            self.cache_service.redis_client.setex(
                cache_key,
                1800,  # 30 minutes
                json.dumps(history)
            )
            
            logger.debug(f"Updated conversation history: {conversation_id}")
            
        except Exception as e:
            logger.warning(f"Failed to update conversation history: {e}")
    
    def _track_error_pattern(
        self,
        user_id: str,
        error_message: str,
        code: str
    ) -> None:
        """
        Track error patterns for learning gap analysis.
        
        Args:
            user_id: User identifier
            error_message: Error message
            code: Source code
        """
        try:
            # Extract error type from message
            error_type = self._extract_error_type(error_message)
            
            # Detect programming language
            prog_language = self._detect_programming_language(code)
            
            # Get existing error context
            error_context = self.dynamodb_client.get_user_context(
                user_id,
                'errors'
            )
            
            if not error_context:
                error_context = {
                    'user_id': user_id,
                    'context_type': 'errors',
                    'frequent_errors': []
                }
            
            # Update error pattern
            frequent_errors = error_context.get('frequent_errors', [])
            
            # Find existing pattern or create new one
            pattern_found = False
            for pattern in frequent_errors:
                if (pattern.get('error_type') == error_type and 
                    pattern.get('language') == prog_language):
                    pattern['count'] = pattern.get('count', 0) + 1
                    pattern['last_occurrence'] = datetime.utcnow().isoformat()
                    pattern_found = True
                    break
            
            if not pattern_found:
                frequent_errors.append({
                    'error_type': error_type,
                    'count': 1,
                    'last_occurrence': datetime.utcnow().isoformat(),
                    'language': prog_language
                })
            
            # Sort by count and keep top 10
            frequent_errors.sort(key=lambda x: x.get('count', 0), reverse=True)
            frequent_errors = frequent_errors[:10]
            
            error_context['frequent_errors'] = frequent_errors
            
            # Save to DynamoDB
            self.dynamodb_client.save_user_context(
                user_id,
                'errors',
                {'frequent_errors': frequent_errors}
            )
            
            logger.info(
                f"Tracked error pattern for user {user_id}: "
                f"{error_type} ({prog_language})"
            )
            
        except Exception as e:
            logger.warning(f"Failed to track error pattern: {e}")
    
    def _extract_error_type(self, error_message: str) -> str:
        """
        Extract error type from error message.
        
        Args:
            error_message: Error message
            
        Returns:
            Error type (e.g., "SyntaxError", "TypeError")
        """
        # Common error patterns
        error_patterns = [
            r'(SyntaxError)',
            r'(TypeError)',
            r'(NameError)',
            r'(ValueError)',
            r'(AttributeError)',
            r'(KeyError)',
            r'(IndexError)',
            r'(ImportError)',
            r'(ZeroDivisionError)',
            r'(FileNotFoundError)',
            r'(RuntimeError)',
            r'(IndentationError)',
            r'(ReferenceError)',
            r'(RangeError)',
            r'(NullPointerException)',
            r'(ArrayIndexOutOfBoundsException)',
        ]
        
        for pattern in error_patterns:
            match = re.search(pattern, error_message, re.IGNORECASE)
            if match:
                return match.group(1)
        
        # Default to generic error
        return "UnknownError"
    
    def _detect_programming_language(self, code: str) -> str:
        """
        Detect programming language from code snippet.
        
        Args:
            code: Source code
            
        Returns:
            Programming language (e.g., "python", "javascript")
        """
        # Simple heuristics for language detection
        code_lower = code.lower()
        
        # Python indicators
        if any(keyword in code for keyword in ['def ', 'import ', 'print(', 'elif ']):
            return "python"
        
        # JavaScript indicators
        if any(keyword in code for keyword in ['function ', 'const ', 'let ', 'var ', '=>']):
            return "javascript"
        
        # Java indicators
        if any(keyword in code for keyword in ['public class', 'private ', 'System.out']):
            return "java"
        
        # C/C++ indicators
        if any(keyword in code for keyword in ['#include', 'int main(', 'printf(', 'cout <<']):
            return "c/c++"
        
        # Default
        return "unknown"
