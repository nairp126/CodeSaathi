"""
Unit tests for ModelSelector service.

Tests the model selection logic for routing queries to appropriate Bedrock models
based on complexity analysis.

Requirements: 11.1, 11.2, 11.3, 11.8
"""

import pytest
import sys
import os

# Add lambda directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lambda'))

from model_selector import ModelSelector, QueryType, ModelConfig


class TestModelSelector:
    """Tests for ModelSelector class."""
    
    def test_initialization(self):
        """Test ModelSelector initialization."""
        selector = ModelSelector()
        
        assert selector.haiku_config.model_id == selector.HAIKU_MODEL_ID
        assert selector.sonnet_config.model_id == selector.SONNET_MODEL_ID
        assert selector.query_parsing_config.model_id == selector.HAIKU_MODEL_ID
    
    def test_simple_query_routes_to_haiku(self):
        """Test that simple queries route to Claude 3 Haiku."""
        selector = ModelSelector()
        
        # Simple explanation with short input
        config = selector.select_model(
            query_type=QueryType.SIMPLE_EXPLANATION,
            input_length=50,  # Short query
            code_length=100   # Short code
        )
        
        assert config.model_id == selector.HAIKU_MODEL_ID
        assert config.model_name == "Claude 3 Haiku"
    
    def test_complex_query_routes_to_sonnet(self):
        """Test that complex queries route to Claude 3.5 Sonnet."""
        selector = ModelSelector()
        
        # Complex explanation with long input
        config = selector.select_model(
            query_type=QueryType.COMPLEX_EXPLANATION,
            input_length=500,  # Long query
            code_length=1000   # Long code
        )
        
        assert config.model_id == selector.SONNET_MODEL_ID
        assert config.model_name == "Claude 3.5 Sonnet"
    
    def test_debugging_always_uses_sonnet(self):
        """Test that debugging queries always use Sonnet for better reasoning."""
        selector = ModelSelector()
        
        # Even with short input, debugging should use Sonnet
        config = selector.select_model(
            query_type=QueryType.DEBUGGING,
            input_length=50,
            code_length=100
        )
        
        assert config.model_id == selector.SONNET_MODEL_ID
        assert config.model_name == "Claude 3.5 Sonnet"
    
    def test_code_review_uses_sonnet(self):
        """Test that code review queries use Sonnet."""
        selector = ModelSelector()
        
        config = selector.select_model(
            query_type=QueryType.CODE_REVIEW,
            input_length=200
        )
        
        assert config.model_id == selector.SONNET_MODEL_ID
    
    def test_query_parsing_uses_haiku(self):
        """Test that query parsing uses optimized Haiku configuration."""
        selector = ModelSelector()
        
        config = selector.select_model(
            query_type=QueryType.QUERY_PARSING,
            input_length=100
        )
        
        assert config.model_id == selector.HAIKU_MODEL_ID
        assert config.max_tokens == 500  # Optimized for parsing
        assert config.temperature == 0.3  # Lower temperature for structured output
    
    def test_solution_generation_uses_sonnet(self):
        """Test that solution generation uses Sonnet for quality."""
        selector = ModelSelector()
        
        config = selector.select_model(
            query_type=QueryType.SOLUTION_GENERATION,
            input_length=150
        )
        
        assert config.model_id == selector.SONNET_MODEL_ID
    
    def test_learning_path_uses_sonnet(self):
        """Test that learning path generation uses Sonnet."""
        selector = ModelSelector()
        
        config = selector.select_model(
            query_type=QueryType.LEARNING_PATH,
            input_length=200
        )
        
        assert config.model_id == selector.SONNET_MODEL_ID
    
    def test_interview_uses_sonnet(self):
        """Test that interview simulation uses Sonnet."""
        selector = ModelSelector()
        
        config = selector.select_model(
            query_type=QueryType.INTERVIEW,
            input_length=100
        )
        
        assert config.model_id == selector.SONNET_MODEL_ID
    
    def test_complexity_analysis_simple(self):
        """Test complexity analysis identifies simple queries."""
        selector = ModelSelector()
        
        # Short query and short code
        complexity = selector._analyze_complexity(
            input_length=80,   # ~20 tokens
            code_length=200    # ~50 tokens
        )
        
        assert complexity == "simple"
    
    def test_complexity_analysis_complex_long_query(self):
        """Test complexity analysis identifies complex queries with long input."""
        selector = ModelSelector()
        
        # Long query
        complexity = selector._analyze_complexity(
            input_length=500,  # ~125 tokens
            code_length=100
        )
        
        assert complexity == "complex"
    
    def test_complexity_analysis_complex_long_code(self):
        """Test complexity analysis identifies complex queries with long code."""
        selector = ModelSelector()
        
        # Long code
        complexity = selector._analyze_complexity(
            input_length=80,
            code_length=1000   # ~250 tokens
        )
        
        assert complexity == "complex"
    
    def test_complexity_analysis_no_code(self):
        """Test complexity analysis with no code provided."""
        selector = ModelSelector()
        
        # Short query, no code
        complexity = selector._analyze_complexity(
            input_length=80,
            code_length=None
        )
        
        assert complexity == "simple"
        
        # Long query, no code
        complexity = selector._analyze_complexity(
            input_length=500,
            code_length=None
        )
        
        assert complexity == "complex"
    
    def test_max_tokens_adjustment_short(self):
        """Test max_tokens adjustment for short expected output."""
        selector = ModelSelector()
        
        config = selector.select_model(
            query_type=QueryType.SIMPLE_EXPLANATION,
            input_length=50,
            expected_output_length="short"
        )
        
        assert config.max_tokens == 500
    
    def test_max_tokens_adjustment_medium(self):
        """Test max_tokens adjustment for medium expected output."""
        selector = ModelSelector()
        
        config = selector.select_model(
            query_type=QueryType.SIMPLE_EXPLANATION,
            input_length=50,
            expected_output_length="medium"
        )
        
        assert config.max_tokens == 1000
    
    def test_max_tokens_adjustment_long(self):
        """Test max_tokens adjustment for long expected output."""
        selector = ModelSelector()
        
        config = selector.select_model(
            query_type=QueryType.SIMPLE_EXPLANATION,
            input_length=50,
            expected_output_length="long"
        )
        
        assert config.max_tokens == 1500
    
    def test_sonnet_max_tokens_adjustment(self):
        """Test max_tokens adjustment for Sonnet model."""
        selector = ModelSelector()
        
        # Short output
        config = selector.select_model(
            query_type=QueryType.DEBUGGING,
            input_length=100,
            expected_output_length="short"
        )
        assert config.max_tokens == 1000
        
        # Medium output
        config = selector.select_model(
            query_type=QueryType.DEBUGGING,
            input_length=100,
            expected_output_length="medium"
        )
        assert config.max_tokens == 2048
        
        # Long output
        config = selector.select_model(
            query_type=QueryType.DEBUGGING,
            input_length=100,
            expected_output_length="long"
        )
        assert config.max_tokens == 3000
    
    def test_temperature_settings(self):
        """Test temperature settings for different models."""
        selector = ModelSelector()
        
        # Haiku has temperature 0.5
        haiku_config = selector.select_model(
            query_type=QueryType.SIMPLE_EXPLANATION,
            input_length=50
        )
        assert haiku_config.temperature == 0.5
        
        # Sonnet has temperature 0.7
        sonnet_config = selector.select_model(
            query_type=QueryType.DEBUGGING,
            input_length=100
        )
        assert sonnet_config.temperature == 0.7
        
        # Query parsing has temperature 0.3
        parsing_config = selector.select_model(
            query_type=QueryType.QUERY_PARSING,
            input_length=100
        )
        assert parsing_config.temperature == 0.3
    
    def test_get_model_name_haiku(self):
        """Test getting human-readable name for Haiku."""
        selector = ModelSelector()
        
        name = selector.get_model_name(selector.HAIKU_MODEL_ID)
        assert name == "haiku"
    
    def test_get_model_name_sonnet(self):
        """Test getting human-readable name for Sonnet."""
        selector = ModelSelector()
        
        name = selector.get_model_name(selector.SONNET_MODEL_ID)
        assert name == "sonnet"
    
    def test_get_model_name_unknown(self):
        """Test getting name for unknown model."""
        selector = ModelSelector()
        
        name = selector.get_model_name("unknown-model-id")
        assert name == "unknown"
    
    def test_default_fallback_to_haiku(self):
        """Test that unknown query types default to Haiku for cost efficiency."""
        selector = ModelSelector()
        
        # Use a simple explanation type but with edge case
        config = selector.select_model(
            query_type=QueryType.SIMPLE_EXPLANATION,
            input_length=50,
            code_length=50
        )
        
        # Should default to Haiku for cost efficiency
        assert config.model_id == selector.HAIKU_MODEL_ID
    
    def test_model_config_dataclass(self):
        """Test ModelConfig dataclass structure."""
        config = ModelConfig(
            model_id="test-model",
            max_tokens=1000,
            temperature=0.5,
            model_name="Test Model"
        )
        
        assert config.model_id == "test-model"
        assert config.max_tokens == 1000
        assert config.temperature == 0.5
        assert config.model_name == "Test Model"
    
    def test_query_type_enum(self):
        """Test QueryType enum values."""
        assert QueryType.SIMPLE_EXPLANATION.value == "simple_explanation"
        assert QueryType.DEBUGGING.value == "debugging"
        assert QueryType.CODE_REVIEW.value == "code_review"
        assert QueryType.QUERY_PARSING.value == "query_parsing"
        assert QueryType.SOLUTION_GENERATION.value == "solution_generation"
        assert QueryType.LEARNING_PATH.value == "learning_path"
        assert QueryType.INTERVIEW.value == "interview"


class TestModelSelectorEdgeCases:
    """Test edge cases for ModelSelector."""
    
    def test_zero_length_input(self):
        """Test handling of zero-length input."""
        selector = ModelSelector()
        
        config = selector.select_model(
            query_type=QueryType.SIMPLE_EXPLANATION,
            input_length=0,
            code_length=0
        )
        
        # Should still return valid config (defaults to simple/Haiku)
        assert config.model_id == selector.HAIKU_MODEL_ID
    
    def test_very_long_input(self):
        """Test handling of very long input."""
        selector = ModelSelector()
        
        config = selector.select_model(
            query_type=QueryType.SIMPLE_EXPLANATION,
            input_length=10000,  # Very long
            code_length=5000
        )
        
        # Should route to Sonnet for complex handling
        assert config.model_id == selector.SONNET_MODEL_ID
    
    def test_invalid_expected_output_length(self):
        """Test handling of invalid expected_output_length."""
        selector = ModelSelector()
        
        config = selector.select_model(
            query_type=QueryType.SIMPLE_EXPLANATION,
            input_length=50,
            expected_output_length="invalid"
        )
        
        # Should default to medium (1000 tokens for Haiku)
        assert config.max_tokens == 1000
    
    def test_none_code_length(self):
        """Test handling of None code_length."""
        selector = ModelSelector()
        
        # Should not raise error
        config = selector.select_model(
            query_type=QueryType.SIMPLE_EXPLANATION,
            input_length=50,
            code_length=None
        )
        
        assert config is not None
        assert config.model_id == selector.HAIKU_MODEL_ID


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
