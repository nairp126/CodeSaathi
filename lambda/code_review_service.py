"""
Code Review Service for CodeSaathi Platform

This service provides constructive code reviews in native languages,
analyzing code for bugs, style issues, and improvement opportunities.
"""

import hashlib
import json
import logging
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, asdict

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)


@dataclass
class CodeReviewResponse:
    """Response structure for code review"""
    code: str
    language: str
    review_language: str
    whats_done_well: List[str]
    bugs_and_issues: List[str]
    better_approaches: List[str]
    style_improvements: List[str]
    learning_resources: List[str]
    overall_assessment: str
    cached: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert response to dictionary"""
        return asdict(self)


class CodeReviewService:
    """
    Service for providing code reviews in native languages.
    
    Analyzes code for:
    - What's done well (positive reinforcement)
    - Bugs and issues (correctness)
    - Better approaches (optimization and best practices)
    - Style improvements (readability and conventions)
    - Learning resources (for improvement)
    
    Considers user skill level and provides encouraging feedback.
    """
    
    def __init__(
        self,
        bedrock_client,
        translate_client,
        cache_service,
        dynamodb_client,
        model_selector
    ):
        """
        Initialize Code Review Service
        
        Args:
            bedrock_client: Client for AWS Bedrock API
            translate_client: Client for Amazon Translate
            cache_service: Service for caching responses
            dynamodb_client: Client for DynamoDB operations
            model_selector: Service for selecting appropriate AI model
        """
        self.bedrock_client = bedrock_client
        self.translate_client = translate_client
        self.cache_service = cache_service
        self.dynamodb_client = dynamodb_client
        self.model_selector = model_selector
        
        # Supported languages
        self.supported_languages = ['hi', 'ta', 'te', 'bn', 'mr', 'gu', 'en']
        
        # Supported programming languages
        self.supported_prog_languages = [
            'python', 'javascript', 'java', 'cpp', 'c', 'go', 
            'rust', 'typescript', 'ruby', 'php'
        ]
    
    def review_code(
        self,
        code: str,
        programming_language: str,
        review_language: str,
        user_id: str
    ) -> CodeReviewResponse:
        """
        Review code and provide constructive feedback
        
        Args:
            code: Source code to review
            programming_language: Programming language of the code
            review_language: Target language for review (hi, ta, te, bn, mr, gu, en)
            user_id: User identifier for context
            
        Returns:
            CodeReviewResponse with structured review
            
        Raises:
            ValueError: If inputs are invalid
        """
        logger.info(f"Code review request: lang={programming_language}, review_lang={review_language}, user={user_id}")
        
        # Validate inputs
        self._validate_inputs(code, programming_language, review_language)
        
        # Check cache first
        cached_review = self._check_cache(code, programming_language, review_language)
        if cached_review:
            logger.info("Cache hit for code review")
            return cached_review
        
        # Get user context for personalization
        user_context = self._get_user_context(user_id)
        
        # Select appropriate model (use Sonnet for better code analysis)
        model_config = self._select_model(code, programming_language)
        
        # Build context-aware prompt
        prompt = self._build_prompt(
            code,
            programming_language,
            review_language,
            user_context
        )
        
        # Generate review using Bedrock
        review_text = self._generate_review(prompt, model_config)
        
        # Parse structured review from response
        structured_review = self._parse_review_structure(review_text)
        
        # Translate if needed (Bedrock might respond in English)
        if review_language != 'en':
            structured_review = self._translate_review(structured_review, review_language)
        
        # Create response object
        response = CodeReviewResponse(
            code=code,
            language=programming_language,
            review_language=review_language,
            whats_done_well=structured_review.get('whats_done_well', []),
            bugs_and_issues=structured_review.get('bugs_and_issues', []),
            better_approaches=structured_review.get('better_approaches', []),
            style_improvements=structured_review.get('style_improvements', []),
            learning_resources=structured_review.get('learning_resources', []),
            overall_assessment=structured_review.get('overall_assessment', ''),
            cached=False
        )
        
        # Cache the response
        self._cache_response(code, programming_language, review_language, response)
        
        logger.info("Code review generated successfully")
        return response
    
    def _validate_inputs(self, code: str, programming_language: str, review_language: str) -> None:
        """
        Validate input parameters
        
        Args:
            code: Source code to validate
            programming_language: Programming language to validate
            review_language: Review language to validate
            
        Raises:
            ValueError: If any input is invalid
        """
        if not code or not code.strip():
            raise ValueError("Code cannot be empty")
        
        if len(code) > 10240:  # 10KB limit
            raise ValueError("Code exceeds maximum size of 10KB")
        
        if not programming_language or programming_language.lower() not in self.supported_prog_languages:
            raise ValueError(
                f"Unsupported programming language: {programming_language}. "
                f"Supported: {', '.join(self.supported_prog_languages)}"
            )
        
        if not review_language or review_language.lower() not in self.supported_languages:
            raise ValueError(
                f"Unsupported review language: {review_language}. "
                f"Supported: {', '.join(self.supported_languages)}"
            )
    
    def _check_cache(
        self,
        code: str,
        programming_language: str,
        review_language: str
    ) -> Optional[CodeReviewResponse]:
        """
        Check if review is cached
        
        Args:
            code: Source code
            programming_language: Programming language
            review_language: Review language
            
        Returns:
            Cached CodeReviewResponse if found, None otherwise
        """
        try:
            # Generate deterministic cache key
            cache_key = self._generate_cache_key(code, programming_language, review_language)
            
            # Try to get from cache
            cached_data = self.cache_service.get(cache_key)
            
            if cached_data:
                # Deserialize and return
                review_dict = json.loads(cached_data)
                review_dict['cached'] = True
                return CodeReviewResponse(**review_dict)
            
            return None
            
        except Exception as e:
            logger.warning(f"Cache check failed: {e}")
            return None
    
    def _generate_cache_key(
        self,
        code: str,
        programming_language: str,
        review_language: str
    ) -> str:
        """
        Generate deterministic cache key
        
        Args:
            code: Source code
            programming_language: Programming language
            review_language: Review language
            
        Returns:
            Cache key string
        """
        # Create hash of code
        code_hash = hashlib.sha256(code.encode('utf-8')).hexdigest()[:16]
        
        # Combine with languages
        cache_key = f"review:{code_hash}:{programming_language}:{review_language}"
        
        return cache_key
    
    def _cache_response(
        self,
        code: str,
        programming_language: str,
        review_language: str,
        response: CodeReviewResponse
    ) -> None:
        """
        Cache the review response
        
        Args:
            code: Source code
            programming_language: Programming language
            review_language: Review language
            response: Review response to cache
        """
        try:
            cache_key = self._generate_cache_key(code, programming_language, review_language)
            
            # Serialize response (exclude cached flag)
            response_dict = response.to_dict()
            response_dict.pop('cached', None)
            cached_data = json.dumps(response_dict)
            
            # Cache with 1-hour TTL
            self.cache_service.set(cache_key, cached_data, ttl=3600)
            
            logger.info(f"Cached review with key: {cache_key}")
            
        except Exception as e:
            logger.warning(f"Failed to cache review: {e}")
    
    def _get_user_context(self, user_id: str) -> Dict[str, Any]:
        """
        Retrieve user context for personalization
        
        Args:
            user_id: User identifier
            
        Returns:
            User context dictionary
        """
        try:
            # Get user profile
            user_profile = self.dynamodb_client.get_user_profile(user_id)
            
            # Get user context (errors, progress, etc.)
            user_context = self.dynamodb_client.get_user_context(user_id)
            
            return {
                'skill_level': user_profile.get('skill_level', 'beginner'),
                'preferred_language': user_profile.get('preferred_language', 'en'),
                'completed_topics': user_context.get('completed_topics', []),
                'weak_areas': user_context.get('weak_areas', []),
                'frequent_errors': user_context.get('frequent_errors', [])
            }
            
        except Exception as e:
            logger.warning(f"Failed to get user context: {e}")
            # Return default context
            return {
                'skill_level': 'beginner',
                'preferred_language': 'en',
                'completed_topics': [],
                'weak_areas': [],
                'frequent_errors': []
            }
    
    def _select_model(self, code: str, programming_language: str) -> Any:
        """
        Select appropriate Bedrock model for code review
        
        Args:
            code: Source code
            programming_language: Programming language
            
        Returns:
            Model configuration
        """
        # Code review requires deep analysis - always use Sonnet
        return self.model_selector.select_model(
            query_type='code_review',
            input_length=len(code),
            expected_output_length='long'
        )
    
    def _build_prompt(
        self,
        code: str,
        programming_language: str,
        review_language: str,
        user_context: Dict[str, Any]
    ) -> str:
        """
        Build context-aware prompt for code review
        
        Args:
            code: Source code to review
            programming_language: Programming language
            review_language: Target language for review
            user_context: User context for personalization
            
        Returns:
            Formatted prompt string
        """
        skill_level = user_context.get('skill_level', 'beginner')
        weak_areas = user_context.get('weak_areas', [])
        
        # Build tone guidance based on skill level
        tone_guidance = {
            'beginner': 'Use an encouraging and patient tone. Focus on learning opportunities. Avoid overwhelming with too many issues at once.',
            'intermediate': 'Provide balanced feedback. Point out both strengths and areas for improvement. Include best practices.',
            'advanced': 'Provide detailed technical analysis. Focus on optimization, design patterns, and advanced concepts.'
        }.get(skill_level, 'Use an encouraging tone suitable for learners.')
        
        # Build weak areas context
        weak_areas_context = ""
        if weak_areas:
            weak_areas_context = f"\n\nThe user has struggled with: {', '.join(weak_areas)}. Pay special attention to these areas if relevant."
        
        prompt = f"""You are an expert code reviewer providing constructive feedback to help developers improve their skills.

Review the following {programming_language} code and provide structured feedback in {review_language if review_language != 'en' else 'English'}.

User Skill Level: {skill_level}
{weak_areas_context}

{tone_guidance}

Code to review:
```{programming_language}
{code}
```

Provide your review in the following structured format:

## What's Done Well
List 2-3 positive aspects of the code. What did the developer do right?

## Bugs and Issues
List any bugs, errors, or correctness issues. Be specific about what's wrong and why.

## Better Approaches
Suggest alternative approaches or optimizations. Explain why they're better.

## Style Improvements
Suggest improvements for readability, naming conventions, and code organization.

## Learning Resources
Recommend 2-3 specific resources (topics, not URLs) for the developer to learn more.

## Overall Assessment
Provide an encouraging summary with 1-2 key takeaways.

IMPORTANT:
- Preserve all code snippets in their original form
- Use technical terms in English even when explaining in other languages
- Be specific with line numbers or code references when pointing out issues
- Explain the "why" behind each suggestion
- Keep the tone constructive and encouraging
- Focus on the most important issues first
"""
        
        return prompt
    
    def _generate_review(self, prompt: str, model_config: Any) -> str:
        """
        Generate code review using Bedrock
        
        Args:
            prompt: Formatted prompt
            model_config: Model configuration
            
        Returns:
            Generated review text
            
        Raises:
            Exception: If Bedrock call fails
        """
        try:
            # Import ModelType
            from bedrock_client import ModelType
            
            # Determine model type from model_id
            if 'haiku' in model_config.model_id.lower():
                model_type = ModelType.HAIKU
            else:
                model_type = ModelType.SONNET
            
            # Call Bedrock with correct API
            response = self.bedrock_client.converse(
                prompt=prompt,
                model_type=model_type,
                max_tokens=model_config.max_tokens,
                temperature=model_config.temperature
            )
            
            # Extract text from response
            review_text = response['content']
            
            logger.info(
                f"Generated code review "
                f"(tokens: {response.get('usage', {}).get('totalTokens', 0)})"
            )
            
            return review_text
            
        except Exception as e:
            logger.error(f"Bedrock review generation failed: {e}")
            raise Exception(f"Failed to generate code review: {str(e)}")
    
    def _parse_review_structure(self, review_text: str) -> Dict[str, Any]:
        """
        Parse structured review from generated text
        
        Args:
            review_text: Generated review text
            
        Returns:
            Dictionary with structured review sections
        """
        # Initialize structure
        structure = {
            'whats_done_well': [],
            'bugs_and_issues': [],
            'better_approaches': [],
            'style_improvements': [],
            'learning_resources': [],
            'overall_assessment': ''
        }
        
        # Split by sections
        sections = {
            'whats_done_well': ['## What\'s Done Well', '## Whats Done Well', '##What\'s Done Well'],
            'bugs_and_issues': ['## Bugs and Issues', '## Bugs And Issues', '##Bugs and Issues'],
            'better_approaches': ['## Better Approaches', '##Better Approaches'],
            'style_improvements': ['## Style Improvements', '##Style Improvements'],
            'learning_resources': ['## Learning Resources', '##Learning Resources'],
            'overall_assessment': ['## Overall Assessment', '##Overall Assessment']
        }
        
        # Parse each section
        for key, headers in sections.items():
            for header in headers:
                if header in review_text:
                    # Find section content
                    start_idx = review_text.find(header) + len(header)
                    
                    # Find next section or end
                    next_section_idx = len(review_text)
                    for other_key, other_headers in sections.items():
                        if other_key != key:
                            for other_header in other_headers:
                                idx = review_text.find(other_header, start_idx)
                                if idx != -1 and idx < next_section_idx:
                                    next_section_idx = idx
                    
                    section_content = review_text[start_idx:next_section_idx].strip()
                    
                    # Parse content
                    if key == 'overall_assessment':
                        structure[key] = section_content
                    else:
                        # Split by bullet points or numbered lists
                        lines = section_content.split('\n')
                        items = []
                        current_item = ""
                        
                        for line in lines:
                            line = line.strip()
                            if line.startswith(('-', '*', '•')) or (len(line) > 0 and line[0].isdigit() and '.' in line[:3]):
                                if current_item:
                                    items.append(current_item.strip())
                                # Remove bullet/number
                                if line.startswith(('-', '*', '•')):
                                    current_item = line[1:].strip()
                                else:
                                    current_item = line.split('.', 1)[1].strip() if '.' in line else line
                            elif line:
                                current_item += " " + line
                        
                        if current_item:
                            items.append(current_item.strip())
                        
                        structure[key] = items if items else [section_content]
                    
                    break
        
        return structure
    
    def _translate_review(
        self,
        structured_review: Dict[str, Any],
        target_language: str
    ) -> Dict[str, Any]:
        """
        Translate review sections to target language
        
        Args:
            structured_review: Structured review dictionary
            target_language: Target language code
            
        Returns:
            Translated structured review
        """
        try:
            translated_review = {}
            
            for key, value in structured_review.items():
                if isinstance(value, list):
                    # Translate each item in list
                    translated_items = []
                    for item in value:
                        if item:
                            translated_item = self.translate_client.translate_text(
                                text=item,
                                target_language=target_language
                            )
                            translated_items.append(translated_item)
                        else:
                            translated_items.append(item)
                    translated_review[key] = translated_items
                elif isinstance(value, str):
                    # Translate string
                    if value:
                        translated_review[key] = self.translate_client.translate_text(
                            text=value,
                            target_language=target_language
                        )
                    else:
                        translated_review[key] = value
                else:
                    translated_review[key] = value
            
            return translated_review
            
        except Exception as e:
            logger.warning(f"Translation failed: {e}. Returning original review.")
            return structured_review
