"""
Code Explainer Service for CodeSaathi Platform

This module provides code explanation in user's native language with technical accuracy.
Integrates with Bedrock for AI-powered explanations, Amazon Translate for multilingual
support, and caching for performance optimization.

Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8
"""

import json
import logging
import re
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict

from bedrock_client import BedrockClient, ModelType
from translate_client import TranslateClient
from cache_service import CacheService, CacheType
from dynamodb_client import DynamoDBClient
from model_selector import ModelSelector, QueryType

logger = logging.getLogger(__name__)


@dataclass
class ExplanationResponse:
    """Response from code explanation request"""
    explanation: str
    complexity: Optional[str]
    suggestions: Optional[str]
    model_used: str
    cached: bool
    language: str
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return asdict(self)


class CodeExplainerService:
    """
    Code Explainer Service that explains code in user's native language.
    
    Features:
    - Multilingual explanations (Hindi, Tamil, Telugu, Bengali, Marathi, Gujarati)
    - Technical term preservation
    - Code block preservation during translation
    - Complexity analysis
    - Context-aware prompts based on user skill level
    - Intelligent caching with 1-hour TTL
    - Model selection based on query complexity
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
        Initialize Code Explainer Service.
        
        Args:
            bedrock_client: AWS Bedrock client for AI explanations
            translate_client: Amazon Translate client for multilingual support
            cache_service: Cache service for response caching
            dynamodb_client: DynamoDB client for user context
            model_selector: Model selector for intelligent routing
        """
        self.bedrock_client = bedrock_client or BedrockClient()
        self.translate_client = translate_client or TranslateClient()
        self.cache_service = cache_service or CacheService()
        self.dynamodb_client = dynamodb_client or DynamoDBClient()
        self.model_selector = model_selector or ModelSelector()
        
        logger.info("Initialized CodeExplainerService")
    
    def explain_code(
        self,
        code: str,
        query: str,
        language: str,
        user_id: str
    ) -> ExplanationResponse:
        """
        Generates code explanation in target language.
        
        Args:
            code: Source code to explain
            query: User's question about the code
            language: Target language code (hi, ta, te, bn, mr, gu, en)
            user_id: User identifier for context
            
        Returns:
            ExplanationResponse with explanation, complexity, suggestions
            
        Raises:
            ValueError: If inputs are invalid
            Exception: If explanation generation fails
        """
        # Validate inputs
        self._validate_inputs(code, query, language)
        
        # Check cache first
        cached_response = self._check_cache(code, query, language)
        if cached_response:
            logger.info(f"Cache hit for code explanation (user: {user_id})")
            return cached_response
        
        logger.info(f"Cache miss, generating explanation (user: {user_id}, language: {language})")
        
        # Get user context for personalization
        user_context = self._get_user_context(user_id)
        
        # Determine model based on complexity
        model_config = self._select_model(code, query)
        
        # Build context-aware prompt
        prompt = self._build_prompt(code, query, user_context)
        
        # Generate explanation using Bedrock
        explanation_text = self._generate_explanation(prompt, model_config)
        
        # Extract complexity analysis
        complexity = self._extract_complexity(explanation_text)
        
        # Extract suggestions
        suggestions = self._extract_suggestions(explanation_text)
        
        # Translate if needed
        if language != 'en':
            explanation_text = self._translate_explanation(explanation_text, language)
        
        # Create response
        response = ExplanationResponse(
            explanation=explanation_text,
            complexity=complexity,
            suggestions=suggestions,
            model_used=self.model_selector.get_model_name(model_config.model_id),
            cached=False,
            language=language
        )
        
        # Cache the response
        self._cache_response(code, query, language, response)
        
        logger.info(
            f"Generated explanation using {response.model_used} "
            f"(user: {user_id}, language: {language})"
        )
        
        return response
    
    def _validate_inputs(self, code: str, query: str, language: str) -> None:
        """
        Validate input parameters.
        
        Args:
            code: Source code
            query: User query
            language: Target language
            
        Raises:
            ValueError: If inputs are invalid
        """
        if not code or not code.strip():
            raise ValueError("Code cannot be empty")
        
        if not query or not query.strip():
            raise ValueError("Query cannot be empty")
        
        if len(code) > 10240:  # 10KB limit
            raise ValueError("Code exceeds maximum size of 10KB")
        
        if len(query) > 1024:  # 1KB limit
            raise ValueError("Query exceeds maximum size of 1KB")
        
        if not self.translate_client.is_language_supported(language):
            raise ValueError(
                f"Unsupported language: {language}. "
                f"Supported: {', '.join(self.translate_client.SUPPORTED_LANGUAGES.keys())}"
            )
    
    def _check_cache(
        self,
        code: str,
        query: str,
        language: str
    ) -> Optional[ExplanationResponse]:
        """
        Check cache for existing explanation.
        
        Args:
            code: Source code
            query: User query
            language: Target language
            
        Returns:
            Cached ExplanationResponse or None
        """
        cached_value = self.cache_service.get(
            CacheType.EXPLANATION,
            code,
            query,
            language
        )
        
        if cached_value:
            try:
                data = json.loads(cached_value)
                data['cached'] = True
                return ExplanationResponse(**data)
            except Exception as e:
                logger.warning(f"Failed to deserialize cached response: {e}")
                return None
        
        return None
    
    def _cache_response(
        self,
        code: str,
        query: str,
        language: str,
        response: ExplanationResponse
    ) -> None:
        """
        Cache the explanation response.
        
        Args:
            code: Source code
            query: User query
            language: Target language
            response: ExplanationResponse to cache
        """
        try:
            # Convert to dict and remove cached flag
            data = response.to_dict()
            data['cached'] = False
            
            cache_value = json.dumps(data)
            
            self.cache_service.set(
                CacheType.EXPLANATION,
                cache_value,
                code,
                query,
                language
            )
        except Exception as e:
            logger.warning(f"Failed to cache response: {e}")
    
    def _get_user_context(self, user_id: str) -> Dict[str, Any]:
        """
        Get user context for personalization.
        
        Args:
            user_id: User identifier
            
        Returns:
            User context dictionary with skill_level and preferences
        """
        try:
            # Get user profile
            user_profile = self.dynamodb_client.get_user_profile(user_id)
            
            if user_profile:
                return {
                    'skill_level': user_profile.get('skill_level', 'beginner'),
                    'preferred_language': user_profile.get('preferred_language', 'en')
                }
            else:
                # Default context for new users
                return {
                    'skill_level': 'beginner',
                    'preferred_language': 'en'
                }
        except Exception as e:
            logger.warning(f"Failed to get user context: {e}")
            return {
                'skill_level': 'beginner',
                'preferred_language': 'en'
            }
    
    def _select_model(self, code: str, query: str) -> Any:
        """
        Select appropriate model based on complexity.
        
        Args:
            code: Source code
            query: User query
            
        Returns:
            ModelConfig for the selected model
        """
        # Analyze complexity
        input_length = len(query)
        code_length = len(code)
        
        # Determine query type based on query content
        query_lower = query.lower()
        
        if any(word in query_lower for word in ['debug', 'error', 'fix', 'wrong', 'issue']):
            query_type = QueryType.DEBUGGING
        elif any(word in query_lower for word in ['review', 'improve', 'better', 'optimize']):
            query_type = QueryType.CODE_REVIEW
        elif code_length < 200 and input_length < 100:
            query_type = QueryType.SIMPLE_EXPLANATION
        else:
            query_type = QueryType.COMPLEX_EXPLANATION
        
        # Select model
        model_config = self.model_selector.select_model(
            query_type=query_type,
            input_length=input_length,
            expected_output_length="medium",
            code_length=code_length
        )
        
        logger.debug(
            f"Selected {model_config.model_name} for query type {query_type.value}"
        )
        
        return model_config
    
    def _build_prompt(
        self,
        code: str,
        query: str,
        user_context: Dict[str, Any]
    ) -> str:
        """
        Build context-aware prompt for Bedrock.
        
        Args:
            code: Source code
            query: User query
            user_context: User context with skill level
            
        Returns:
            Formatted prompt string
        """
        skill_level = user_context.get('skill_level', 'beginner')
        
        # Skill level descriptions
        skill_descriptions = {
            'beginner': 'a beginner programmer who is just learning to code',
            'intermediate': 'an intermediate programmer with some experience',
            'advanced': 'an advanced programmer with strong technical skills'
        }
        
        skill_desc = skill_descriptions.get(skill_level, skill_descriptions['beginner'])
        
        prompt = f"""You are a helpful programming tutor explaining code to {skill_desc}.

User's Question: {query}

Code to Explain:
```
{code}
```

Please provide a clear, structured explanation that includes:

1. **Overview**: What does this code do? (2-3 sentences)

2. **Step-by-Step Breakdown**: Explain the code line by line or section by section with numbered steps.

3. **Key Concepts**: Explain any important programming concepts used (keep technical terms in English, but explain them clearly).

4. **Complexity Analysis**: Provide time and space complexity in simple terms (e.g., "This runs in O(n) time, which means it processes each item once").

5. **Potential Issues**: Identify any inefficiencies, bugs, or common mistakes in the code.

6. **Suggestions**: Provide 2-3 suggestions for improvement if applicable.

Keep your explanation clear and appropriate for a {skill_level} level programmer. Use simple language but maintain technical accuracy. Preserve all code examples exactly as they appear."""
        
        return prompt
    
    def _generate_explanation(self, prompt: str, model_config: Any) -> str:
        """
        Generate explanation using Bedrock.
        
        Args:
            prompt: Formatted prompt
            model_config: Model configuration
            
        Returns:
            Generated explanation text
            
        Raises:
            Exception: If Bedrock call fails
        """
        try:
            # Determine model type
            if model_config.model_id == self.model_selector.HAIKU_MODEL_ID:
                model_type = ModelType.HAIKU
            else:
                model_type = ModelType.SONNET
            
            # Call Bedrock
            response = self.bedrock_client.converse(
                prompt=prompt,
                model_type=model_type,
                max_tokens=model_config.max_tokens,
                temperature=model_config.temperature
            )
            
            explanation = response['content']
            
            logger.debug(
                f"Generated explanation "
                f"(tokens: {response.get('usage', {}).get('totalTokens', 0)})"
            )
            
            return explanation
            
        except Exception as e:
            logger.error(f"Failed to generate explanation: {e}")
            raise Exception(f"Failed to generate explanation: {str(e)}")
    
    def _extract_complexity(self, explanation: str) -> Optional[str]:
        """
        Extract complexity analysis from explanation.
        
        Args:
            explanation: Generated explanation text
            
        Returns:
            Complexity analysis string or None
        """
        # Look for complexity section
        complexity_patterns = [
            r'\*\*Complexity Analysis\*\*:?\s*([^\n]+(?:\n(?!\*\*)[^\n]+)*)',
            r'complexity:?\s*([^\n]+)',
            r'O\([^)]+\)[^\n]*'
        ]
        
        for pattern in complexity_patterns:
            match = re.search(pattern, explanation, re.IGNORECASE | re.MULTILINE)
            if match:
                complexity_text = match.group(0).strip()
                logger.debug(f"Extracted complexity: {complexity_text[:50]}...")
                return complexity_text
        
        logger.debug("No complexity analysis found in explanation")
        return None
    
    def _extract_suggestions(self, explanation: str) -> Optional[str]:
        """
        Extract suggestions from explanation.
        
        Args:
            explanation: Generated explanation text
            
        Returns:
            Suggestions string or None
        """
        # Look for suggestions section
        suggestions_patterns = [
            r'\*\*Suggestions\*\*:?\s*([^\n]+(?:\n(?!\*\*)[^\n]+)*)',
            r'\*\*Potential Issues\*\*:?\s*([^\n]+(?:\n(?!\*\*)[^\n]+)*)',
            r'suggestions?:?\s*([^\n]+(?:\n[^\n]+){0,3})'
        ]
        
        for pattern in suggestions_patterns:
            match = re.search(pattern, explanation, re.IGNORECASE | re.MULTILINE)
            if match:
                suggestions_text = match.group(0).strip()
                logger.debug(f"Extracted suggestions: {suggestions_text[:50]}...")
                return suggestions_text
        
        logger.debug("No suggestions found in explanation")
        return None
    
    def _translate_explanation(self, explanation: str, target_language: str) -> str:
        """
        Translate explanation to target language while preserving code blocks.
        
        Args:
            explanation: Explanation text in English
            target_language: Target language code
            
        Returns:
            Translated explanation with code blocks preserved
        """
        try:
            translated = self.translate_client.translate(
                text=explanation,
                target_language=target_language,
                source_language='en'
            )
            
            logger.debug(f"Translated explanation to {target_language}")
            return translated
            
        except Exception as e:
            logger.warning(f"Translation failed, returning English: {e}")
            return explanation
