"""
Model Selection Service for CodeSaathi Platform

This module provides intelligent routing between AWS Bedrock models based on query
complexity to optimize costs while maintaining quality. Routes simple queries to
Claude 3 Haiku (fast, cheap) and complex queries to Claude 3.5 Sonnet (powerful, expensive).

Requirements: 11.1, 11.2, 11.3, 11.8
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional


class QueryType(Enum):
    """Types of queries that can be processed"""
    SIMPLE_EXPLANATION = "simple_explanation"
    COMPLEX_EXPLANATION = "complex_explanation"
    DEBUGGING = "debugging"
    CODE_REVIEW = "code_review"
    QUERY_PARSING = "query_parsing"
    SOLUTION_GENERATION = "solution_generation"
    LEARNING_PATH = "learning_path"
    INTERVIEW = "interview"


@dataclass
class ModelConfig:
    """Configuration for a specific Bedrock model"""
    model_id: str
    max_tokens: int
    temperature: float
    model_name: str  # Human-readable name for logging


class ModelSelector:
    """
    Selects appropriate Bedrock model based on query complexity.
    
    Strategy:
    - Simple queries (short, straightforward) → Claude 3 Haiku (fast, cheap)
    - Complex queries (debugging, reasoning) → Claude 3.5 Sonnet (powerful)
    - Query parsing → Claude 3 Haiku (fast intent extraction)
    
    Target distribution: 60% Haiku, 40% Sonnet for cost optimization
    """
    
    # Model IDs for AWS Bedrock
    HAIKU_MODEL_ID = "anthropic.claude-3-haiku-20240307-v1:0"
    # Using Claude 3 Sonnet instead of 3.5 - Claude 3.5 requires inference profiles in ap-south-1
    SONNET_MODEL_ID = "anthropic.claude-3-sonnet-20240229-v1:0"
    
    # Thresholds for complexity analysis
    SIMPLE_QUERY_MAX_LENGTH = 100  # tokens (approximate)
    SIMPLE_CODE_MAX_LENGTH = 200   # tokens (approximate)
    
    def __init__(self):
        """Initialize the ModelSelector with predefined configurations"""
        # Haiku configuration - optimized for speed and cost
        self.haiku_config = ModelConfig(
            model_id=self.HAIKU_MODEL_ID,
            max_tokens=1000,
            temperature=0.5,
            model_name="Claude 3 Haiku"
        )
        
        # Sonnet configuration - optimized for quality and reasoning
        self.sonnet_config = ModelConfig(
            model_id=self.SONNET_MODEL_ID,
            max_tokens=2048,
            temperature=0.7,
            model_name="Claude 3 Sonnet"
        )
        
        # Query parsing configuration - fast intent extraction
        self.query_parsing_config = ModelConfig(
            model_id=self.HAIKU_MODEL_ID,
            max_tokens=500,
            temperature=0.3,
            model_name="Claude 3 Haiku (Query Parsing)"
        )
    
    def select_model(
        self,
        query_type: QueryType,
        input_length: int,
        expected_output_length: str = "medium",
        code_length: Optional[int] = None
    ) -> ModelConfig:
        """
        Determines which Bedrock model to use based on query characteristics.
        
        Args:
            query_type: Type of query being processed
            input_length: Length of input text in characters
            expected_output_length: Expected response length ("short", "medium", "long")
            code_length: Optional length of code snippet in characters
            
        Returns:
            ModelConfig with model_id, max_tokens, and temperature
            
        Selection Logic:
            - Simple explanations with short input → Haiku
            - Complex reasoning (debugging, code review) → Sonnet
            - Query parsing → Haiku (fast)
            - Learning paths and interviews → Sonnet (quality)
            - Default → Haiku (cost efficiency)
        """
        # Complex query types always use Sonnet for better reasoning
        if query_type in [
            QueryType.DEBUGGING,
            QueryType.CODE_REVIEW,
            QueryType.LEARNING_PATH,
            QueryType.INTERVIEW
        ]:
            return self._get_sonnet_config(expected_output_length)
        
        # Query parsing uses optimized Haiku configuration
        if query_type == QueryType.QUERY_PARSING:
            return self.query_parsing_config
        
        # Solution generation uses Sonnet for quality
        if query_type == QueryType.SOLUTION_GENERATION:
            return self._get_sonnet_config(expected_output_length)
        
        # For explanations, analyze complexity
        if query_type in [QueryType.SIMPLE_EXPLANATION, QueryType.COMPLEX_EXPLANATION]:
            complexity = self._analyze_complexity(input_length, code_length)
            
            if complexity == "simple":
                return self._get_haiku_config(expected_output_length)
            else:
                return self._get_sonnet_config(expected_output_length)
        
        # Default to Haiku for cost efficiency
        return self._get_haiku_config(expected_output_length)
    
    def _analyze_complexity(
        self,
        input_length: int,
        code_length: Optional[int] = None
    ) -> str:
        """
        Analyzes query complexity based on input characteristics.
        
        Args:
            input_length: Length of query text in characters
            code_length: Optional length of code snippet in characters
            
        Returns:
            "simple" or "complex"
            
        Complexity Heuristics:
            - Short query (<100 chars) + short code (<200 chars) → simple
            - Long query or long code → complex
            - No code provided but long query → complex
        """
        # Approximate token count (rough estimate: 1 token ≈ 4 characters)
        query_tokens = input_length // 4
        code_tokens = (code_length // 4) if code_length else 0
        
        # Simple query: short input and short code
        if query_tokens < self.SIMPLE_QUERY_MAX_LENGTH:
            if code_tokens == 0 or code_tokens < self.SIMPLE_CODE_MAX_LENGTH:
                return "simple"
        
        # Everything else is complex
        return "complex"
    
    def _get_haiku_config(self, expected_output_length: str) -> ModelConfig:
        """
        Returns Haiku configuration with adjusted max_tokens based on expected output.
        
        Args:
            expected_output_length: "short", "medium", or "long"
            
        Returns:
            ModelConfig for Haiku
        """
        max_tokens_map = {
            "short": 500,
            "medium": 1000,
            "long": 1500
        }
        
        max_tokens = max_tokens_map.get(expected_output_length, 1000)
        
        return ModelConfig(
            model_id=self.HAIKU_MODEL_ID,
            max_tokens=max_tokens,
            temperature=0.5,
            model_name="Claude 3 Haiku"
        )
    
    def _get_sonnet_config(self, expected_output_length: str) -> ModelConfig:
        """
        Returns Sonnet configuration with adjusted max_tokens based on expected output.
        
        Args:
            expected_output_length: "short", "medium", or "long"
            
        Returns:
            ModelConfig for Sonnet
        """
        max_tokens_map = {
            "short": 1000,
            "medium": 2048,
            "long": 3000
        }
        
        max_tokens = max_tokens_map.get(expected_output_length, 2048)
        
        return ModelConfig(
            model_id=self.SONNET_MODEL_ID,
            max_tokens=max_tokens,
            temperature=0.7,
            model_name="Claude 3.5 Sonnet"
        )
    
    def get_model_name(self, model_id: str) -> str:
        """
        Returns human-readable model name for logging and metrics.
        
        Args:
            model_id: AWS Bedrock model ID
            
        Returns:
            Human-readable model name
        """
        if model_id == self.HAIKU_MODEL_ID:
            return "haiku"
        elif model_id == self.SONNET_MODEL_ID:
            return "sonnet"
        else:
            return "unknown"
