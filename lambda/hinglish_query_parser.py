"""
Hinglish Query Parser Service for CodeSaathi Platform

This module parses code-switched queries (Hinglish, Tanglish, etc.) and generates
appropriate programming solutions. Uses Claude 3 Haiku for fast intent extraction
and Claude 3.5 Sonnet for detailed solution generation.

Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7, 3.8
"""

import json
import logging
import re
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, asdict

from bedrock_client import BedrockClient, ModelType
from translate_client import TranslateClient
from cache_service import CacheService, CacheType
from model_selector import ModelSelector, QueryType

logger = logging.getLogger(__name__)


@dataclass
class QueryIntent:
    """Structured intent extracted from code-switched query"""
    programming_task: str
    programming_language: str
    difficulty_level: str
    concepts: List[str]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return asdict(self)


@dataclass
class SolutionResponse:
    """Response from solution generation request"""
    code: str
    explanation: str
    complexity: Optional[str]
    common_pitfalls: Optional[str]
    intent: QueryIntent
    model_used: str
    cached: bool
    language: str
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        result = asdict(self)
        result['intent'] = self.intent.to_dict()
        return result


class HinglishQueryParser:
    """
    Hinglish Query Parser that processes code-switched queries and generates solutions.
    
    Features:
    - Mixed language query parsing (English-Hindi, English-Tamil, etc.)
    - Structured intent extraction (task, language, difficulty, concepts)
    - Working code generation with comments
    - Explanations in user's preferred language
    - Complexity analysis and common pitfalls
    - Aggressive caching (1-hour TTL) for common queries
    - Two-stage approach: fast parsing (Haiku) + detailed solution (Sonnet)
    """
    
    def __init__(
        self,
        bedrock_client: Optional[BedrockClient] = None,
        translate_client: Optional[TranslateClient] = None,
        cache_service: Optional[CacheService] = None,
        model_selector: Optional[ModelSelector] = None
    ):
        """
        Initialize Hinglish Query Parser Service.
        
        Args:
            bedrock_client: AWS Bedrock client for AI processing
            translate_client: Amazon Translate client for multilingual support
            cache_service: Cache service for response caching
            model_selector: Model selector for intelligent routing
        """
        self.bedrock_client = bedrock_client or BedrockClient()
        self.translate_client = translate_client or TranslateClient()
        self.cache_service = cache_service or CacheService()
        self.model_selector = model_selector or ModelSelector()
        
        logger.info("Initialized HinglishQueryParser")
    
    def parse_query(
        self,
        query: str,
        user_language: str = 'en'
    ) -> QueryIntent:
        """
        Extracts structured intent from code-switched query.
        
        Args:
            query: Mixed language query (e.g., "array me duplicate kaise remove kare")
            user_language: User's primary language for context
            
        Returns:
            QueryIntent with task, programming_language, difficulty, concepts
            
        Raises:
            ValueError: If query is invalid
            Exception: If parsing fails
        """
        # Validate input
        self._validate_query(query)
        
        logger.info(f"Parsing query: {query[:50]}... (language: {user_language})")
        
        # Check cache for parsed intent
        cached_intent = self._check_intent_cache(query)
        if cached_intent:
            logger.info("Cache hit for query intent")
            return cached_intent
        
        logger.info("Cache miss, parsing query with Haiku")
        
        # Build intent extraction prompt
        prompt = self._build_intent_prompt(query, user_language)
        
        # Use Haiku for fast intent extraction
        model_config = self.model_selector.select_model(
            query_type=QueryType.QUERY_PARSING,
            input_length=len(query),
            expected_output_length="short"
        )
        
        # Extract intent using Bedrock
        intent_text = self._extract_intent(prompt, model_config)
        
        # Parse structured intent
        intent = self._parse_intent_response(intent_text)
        
        # Cache the intent
        self._cache_intent(query, intent)
        
        logger.info(
            f"Parsed intent: task={intent.programming_task}, "
            f"language={intent.programming_language}, "
            f"difficulty={intent.difficulty_level}"
        )
        
        return intent
    
    def generate_solution(
        self,
        intent: QueryIntent,
        language: str = 'en',
        original_query: Optional[str] = None
    ) -> SolutionResponse:
        """
        Generates code solution with explanation based on parsed intent.
        
        Args:
            intent: Parsed query intent
            language: Target language for explanation
            original_query: Original query text for caching
            
        Returns:
            SolutionResponse with code, explanation, complexity, tips
            
        Raises:
            Exception: If solution generation fails
        """
        logger.info(
            f"Generating solution for task: {intent.programming_task} "
            f"(language: {intent.programming_language})"
        )
        
        # Check cache for complete solution
        if original_query:
            cached_solution = self._check_solution_cache(original_query, language)
            if cached_solution:
                logger.info("Cache hit for complete solution")
                return cached_solution
        
        logger.info("Cache miss, generating solution with Sonnet")
        
        # Build solution generation prompt
        prompt = self._build_solution_prompt(intent, language)
        
        # Use Sonnet for quality solution generation
        model_config = self.model_selector.select_model(
            query_type=QueryType.SOLUTION_GENERATION,
            input_length=len(prompt),
            expected_output_length="long"
        )
        
        # Generate solution using Bedrock
        solution_text = self._generate_solution_text(prompt, model_config)
        
        # Parse structured solution
        parsed_solution = self._parse_solution_response(solution_text)
        
        # Translate explanation if needed
        if language != 'en':
            parsed_solution['explanation'] = self._translate_explanation(
                parsed_solution['explanation'],
                language
            )
            if parsed_solution.get('common_pitfalls'):
                parsed_solution['common_pitfalls'] = self._translate_explanation(
                    parsed_solution['common_pitfalls'],
                    language
                )
        
        # Create response
        response = SolutionResponse(
            code=parsed_solution['code'],
            explanation=parsed_solution['explanation'],
            complexity=parsed_solution.get('complexity'),
            common_pitfalls=parsed_solution.get('common_pitfalls'),
            intent=intent,
            model_used=self.model_selector.get_model_name(model_config.model_id),
            cached=False,
            language=language
        )
        
        # Cache the complete response
        if original_query:
            self._cache_solution(original_query, language, response)
        
        logger.info(
            f"Generated solution using {response.model_used} "
            f"(language: {language})"
        )
        
        return response
    
    def _validate_query(self, query: str) -> None:
        """
        Validate query input.
        
        Args:
            query: User query
            
        Raises:
            ValueError: If query is invalid
        """
        if not query or not query.strip():
            raise ValueError("Query cannot be empty")
        
        if len(query) > 1024:  # 1KB limit
            raise ValueError("Query exceeds maximum size of 1KB")
    
    def _check_intent_cache(self, query: str) -> Optional[QueryIntent]:
        """
        Check cache for parsed intent.
        
        Args:
            query: User query
            
        Returns:
            Cached QueryIntent or None
        """
        try:
            cached_value = self.cache_service.get(
                CacheType.QUERY_INTENT,
                query
            )
            
            if cached_value:
                data = json.loads(cached_value)
                return QueryIntent(**data)
            
            return None
            
        except Exception as e:
            logger.warning(f"Failed to retrieve cached intent: {e}")
            return None
    
    def _cache_intent(self, query: str, intent: QueryIntent) -> None:
        """
        Cache parsed intent.
        
        Args:
            query: User query
            intent: Parsed intent
        """
        try:
            cache_value = json.dumps(intent.to_dict())
            self.cache_service.set(
                CacheType.QUERY_INTENT,
                cache_value,
                query
            )
        except Exception as e:
            logger.warning(f"Failed to cache intent: {e}")
    
    def _check_solution_cache(
        self,
        query: str,
        language: str
    ) -> Optional[SolutionResponse]:
        """
        Check cache for complete solution.
        
        Args:
            query: Original query
            language: Target language
            
        Returns:
            Cached SolutionResponse or None
        """
        try:
            cached_value = self.cache_service.get(
                CacheType.QUERY_SOLUTION,
                query,
                language
            )
            
            if cached_value:
                data = json.loads(cached_value)
                # Reconstruct intent
                intent_data = data.pop('intent')
                intent = QueryIntent(**intent_data)
                data['intent'] = intent
                data['cached'] = True
                return SolutionResponse(**data)
            
            return None
            
        except Exception as e:
            logger.warning(f"Failed to retrieve cached solution: {e}")
            return None
    
    def _cache_solution(
        self,
        query: str,
        language: str,
        response: SolutionResponse
    ) -> None:
        """
        Cache complete solution.
        
        Args:
            query: Original query
            language: Target language
            response: Solution response
        """
        try:
            data = response.to_dict()
            data['cached'] = False
            cache_value = json.dumps(data)
            
            self.cache_service.set(
                CacheType.QUERY_SOLUTION,
                cache_value,
                query,
                language
            )
        except Exception as e:
            logger.warning(f"Failed to cache solution: {e}")
    
    def _build_intent_prompt(self, query: str, user_language: str) -> str:
        """
        Build prompt for intent extraction.
        
        Args:
            query: User query
            user_language: User's primary language
            
        Returns:
            Formatted prompt string
        """
        prompt = f"""You are an expert at understanding code-switched queries in Indian languages mixed with English.

User's Query: "{query}"
User's Primary Language: {user_language}

Extract the following structured information from this query:

1. **PROGRAMMING_TASK**: What programming task does the user want to accomplish? (in English, be specific)

2. **PROGRAMMING_LANGUAGE**: Which programming language should be used? (e.g., python, javascript, java, c++, or "any" if not specified)

3. **DIFFICULTY_LEVEL**: What is the difficulty level? (beginner, intermediate, or advanced)

4. **CONCEPTS**: What programming concepts are involved? (list 2-5 concepts, e.g., arrays, loops, functions, recursion)

Respond in this exact format:
PROGRAMMING_TASK: [task description]
PROGRAMMING_LANGUAGE: [language]
DIFFICULTY_LEVEL: [level]
CONCEPTS: [concept1, concept2, concept3]

Examples:
Query: "array me duplicate kaise remove kare python me"
PROGRAMMING_TASK: Remove duplicate elements from an array
PROGRAMMING_LANGUAGE: python
DIFFICULTY_LEVEL: beginner
CONCEPTS: arrays, sets, loops, data structures

Query: "binary search tree implement karna hai"
PROGRAMMING_TASK: Implement a binary search tree
PROGRAMMING_LANGUAGE: any
DIFFICULTY_LEVEL: intermediate
CONCEPTS: trees, recursion, data structures, algorithms

Now extract the intent from the user's query."""
        
        return prompt
    
    def _extract_intent(self, prompt: str, model_config: Any) -> str:
        """
        Extract intent using Bedrock.
        
        Args:
            prompt: Formatted prompt
            model_config: Model configuration
            
        Returns:
            Intent extraction text
            
        Raises:
            Exception: If Bedrock call fails
        """
        try:
            response = self.bedrock_client.converse(
                prompt=prompt,
                model_type=ModelType.HAIKU,
                max_tokens=model_config.max_tokens,
                temperature=model_config.temperature
            )
            
            intent_text = response['content']
            
            logger.debug(
                f"Extracted intent "
                f"(tokens: {response.get('usage', {}).get('totalTokens', 0)})"
            )
            
            return intent_text
            
        except Exception as e:
            logger.error(f"Failed to extract intent: {e}")
            raise Exception(f"Failed to extract intent: {str(e)}")
    
    def _parse_intent_response(self, intent_text: str) -> QueryIntent:
        """
        Parse structured intent from AI response.
        
        Args:
            intent_text: Intent extraction text
            
        Returns:
            QueryIntent object
        """
        # Extract fields using regex
        task_match = re.search(
            r'PROGRAMMING_TASK:\s*(.+?)(?:\n|$)',
            intent_text,
            re.IGNORECASE
        )
        language_match = re.search(
            r'PROGRAMMING_LANGUAGE:\s*(.+?)(?:\n|$)',
            intent_text,
            re.IGNORECASE
        )
        difficulty_match = re.search(
            r'DIFFICULTY_LEVEL:\s*(.+?)(?:\n|$)',
            intent_text,
            re.IGNORECASE
        )
        concepts_match = re.search(
            r'CONCEPTS:\s*(.+?)(?:\n|$)',
            intent_text,
            re.IGNORECASE
        )
        
        # Extract values with fallbacks
        programming_task = task_match.group(1).strip() if task_match else "General programming task"
        programming_language = language_match.group(1).strip().lower() if language_match else "python"
        difficulty_level = difficulty_match.group(1).strip().lower() if difficulty_match else "beginner"
        
        # Parse concepts list
        concepts = []
        if concepts_match:
            concepts_text = concepts_match.group(1).strip()
            concepts = [c.strip() for c in concepts_text.split(',')]
        
        if not concepts:
            concepts = ["programming"]
        
        # Validate difficulty level
        if difficulty_level not in ['beginner', 'intermediate', 'advanced']:
            difficulty_level = 'beginner'
        
        return QueryIntent(
            programming_task=programming_task,
            programming_language=programming_language,
            difficulty_level=difficulty_level,
            concepts=concepts
        )
    
    def _build_solution_prompt(self, intent: QueryIntent, language: str) -> str:
        """
        Build prompt for solution generation.
        
        Args:
            intent: Parsed query intent
            language: Target language for explanation
            
        Returns:
            Formatted prompt string
        """
        # Determine programming language
        prog_lang = intent.programming_language
        if prog_lang == "any":
            prog_lang = "python"  # Default to Python
        
        prompt = f"""You are an expert programming tutor helping a {intent.difficulty_level} level programmer.

Task: {intent.programming_task}
Programming Language: {prog_lang}
Concepts Involved: {', '.join(intent.concepts)}

Please provide a complete solution with the following sections:

**CODE**: Write clean, working code with helpful comments. Make sure the code is production-ready and follows best practices for {prog_lang}.

**EXPLANATION**: Explain how the solution works step by step. Keep technical terms in English but explain them clearly. Write the explanation in a way that a {intent.difficulty_level} programmer can understand.

**COMPLEXITY**: Analyze the time and space complexity in simple terms (e.g., "This runs in O(n) time because...").

**COMMON_PITFALLS**: List 2-3 common mistakes or pitfalls to avoid when solving this problem.

Format your response exactly like this:

**CODE**:
```{prog_lang}
[your code here]
```

**EXPLANATION**:
[your explanation here]

**COMPLEXITY**:
[complexity analysis here]

**COMMON_PITFALLS**:
[common pitfalls here]

Now generate the solution."""
        
        return prompt
    
    def _generate_solution_text(self, prompt: str, model_config: Any) -> str:
        """
        Generate solution using Bedrock.
        
        Args:
            prompt: Formatted prompt
            model_config: Model configuration
            
        Returns:
            Generated solution text
            
        Raises:
            Exception: If Bedrock call fails
        """
        try:
            response = self.bedrock_client.converse(
                prompt=prompt,
                model_type=ModelType.SONNET,
                max_tokens=model_config.max_tokens,
                temperature=model_config.temperature
            )
            
            solution_text = response['content']
            
            logger.debug(
                f"Generated solution "
                f"(tokens: {response.get('usage', {}).get('totalTokens', 0)})"
            )
            
            return solution_text
            
        except Exception as e:
            logger.error(f"Failed to generate solution: {e}")
            raise Exception(f"Failed to generate solution: {str(e)}")
    
    def _parse_solution_response(self, solution_text: str) -> Dict[str, Any]:
        """
        Parse structured solution from AI response.
        
        Args:
            solution_text: Generated solution text
            
        Returns:
            Dictionary with code, explanation, complexity, common_pitfalls
        """
        solution = {
            'code': '',
            'explanation': '',
            'complexity': None,
            'common_pitfalls': None
        }
        
        # Extract code block
        code_pattern = r'\*\*CODE\*\*:?\s*```[^\n]*\n(.*?)```'
        code_match = re.search(code_pattern, solution_text, re.DOTALL | re.IGNORECASE)
        if code_match:
            solution['code'] = code_match.group(1).strip()
            logger.debug("Extracted code from solution")
        else:
            # Try alternative pattern
            code_pattern_alt = r'```[^\n]*\n(.*?)```'
            code_match_alt = re.search(code_pattern_alt, solution_text, re.DOTALL)
            if code_match_alt:
                solution['code'] = code_match_alt.group(1).strip()
                logger.debug("Extracted code (alternative pattern)")
            else:
                logger.warning("Could not extract code from solution")
                solution['code'] = "# Code generation failed"
        
        # Extract explanation
        explanation_pattern = r'\*\*EXPLANATION\*\*:?\s*([^\n]+(?:\n(?!\*\*)[^\n]+)*)'
        explanation_match = re.search(
            explanation_pattern,
            solution_text,
            re.IGNORECASE | re.MULTILINE
        )
        if explanation_match:
            solution['explanation'] = explanation_match.group(1).strip()
            logger.debug("Extracted explanation")
        else:
            logger.warning("Could not extract explanation")
            solution['explanation'] = "Explanation not available"
        
        # Extract complexity
        complexity_pattern = r'\*\*COMPLEXITY\*\*:?\s*([^\n]+(?:\n(?!\*\*)[^\n]+)*)'
        complexity_match = re.search(
            complexity_pattern,
            solution_text,
            re.IGNORECASE | re.MULTILINE
        )
        if complexity_match:
            solution['complexity'] = complexity_match.group(1).strip()
            logger.debug("Extracted complexity")
        
        # Extract common pitfalls
        pitfalls_pattern = r'\*\*COMMON_PITFALLS\*\*:?\s*([^\n]+(?:\n(?!\*\*)[^\n]+)*)'
        pitfalls_match = re.search(
            pitfalls_pattern,
            solution_text,
            re.IGNORECASE | re.MULTILINE
        )
        if pitfalls_match:
            solution['common_pitfalls'] = pitfalls_match.group(1).strip()
            logger.debug("Extracted common pitfalls")
        
        return solution
    
    def _translate_explanation(self, text: str, target_language: str) -> str:
        """
        Translate explanation to target language while preserving code.
        
        Args:
            text: Explanation text in English
            target_language: Target language code
            
        Returns:
            Translated explanation with code preserved
        """
        try:
            translated = self.translate_client.translate(
                text=text,
                target_language=target_language,
                source_language='en'
            )
            
            logger.debug(f"Translated explanation to {target_language}")
            return translated
            
        except Exception as e:
            logger.warning(f"Translation failed, returning English: {e}")
            return text
