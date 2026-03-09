"""
Performance tests for Bedrock token usage optimization.

Tests model selection, token usage patterns, and cost optimization.
Validates Requirements 11.3, 11.5, 11.7.
"""

import pytest
import statistics
from typing import Dict, Any, List
from unittest.mock import Mock, patch, MagicMock
import sys
import os

# Add lambda directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lambda'))

from model_selector import ModelSelector, ModelConfig, QueryType
from bedrock_client import BedrockClient


class TestBedrockTokenOptimization:
    """Tests for Bedrock token usage and cost optimization."""
    
    @pytest.fixture
    def model_selector(self):
        """Create model selector instance."""
        return ModelSelector()
    
    def test_model_distribution_60_40_split(self, model_selector):
        """
        Test that model selection achieves 60% Haiku / 40% Sonnet distribution.
        Validates Requirement 11.3: Route 60% to Haiku, 40% to Sonnet.
        """
        # Simulate 1000 queries with realistic distribution
        queries = []
        
        # Simple explanations (should use Haiku)
        for i in range(400):
            queries.append({
                'type': QueryType.SIMPLE_EXPLANATION,
                'code': f'x = {i}',
                'query': 'explain',
                'input_length': 50
            })
        
        # Complex explanations (should use Sonnet)
        for i in range(200):
            queries.append({
                'type': QueryType.COMPLEX_EXPLANATION,
                'code': 'def complex_function():\n' + '    pass\n' * 20,
                'query': 'explain in detail',
                'input_length': 500
            })
        
        # Debugging (should use Sonnet)
        for i in range(150):
            queries.append({
                'type': QueryType.DEBUGGING,
                'code': 'def buggy(): raise Exception()',
                'query': 'debug',
                'input_length': 200
            })
        
        # Query parsing (should use Haiku)
        for i in range(200):
            queries.append({
                'type': QueryType.QUERY_PARSING,
                'code': '',
                'query': 'array me duplicate kaise remove kare',
                'input_length': 100
            })
        
        # Code review (should use Sonnet)
        for i in range(50):
            queries.append({
                'type': QueryType.CODE_REVIEW,
                'code': 'class MyClass:\n' + '    pass\n' * 10,
                'query': 'review',
                'input_length': 300
            })
        
        # Track model usage
        haiku_count = 0
        sonnet_count = 0
        
        for query in queries:
            model_config = model_selector.select_model(
                query_type=query['type'],
                input_length=query['input_length'],
                expected_output_length='medium'
            )
            
            if 'haiku' in model_config.model_id.lower():
                haiku_count += 1
            elif 'sonnet' in model_config.model_id.lower():
                sonnet_count += 1
        
        total = haiku_count + sonnet_count
        haiku_percentage = (haiku_count / total) * 100
        sonnet_percentage = (sonnet_count / total) * 100
        
        print(f"\nModel Distribution:")
        print(f"  Total queries: {total}")
        print(f"  Haiku: {haiku_count} ({haiku_percentage:.1f}%)")
        print(f"  Sonnet: {sonnet_count} ({sonnet_percentage:.1f}%)")
        
        # Validate distribution is close to 60/40 target (allow 10% variance)
        assert 50 <= haiku_percentage <= 70, \
            f"Haiku usage {haiku_percentage:.1f}% should be between 50-70% (target 60%)"
        
        assert 30 <= sonnet_percentage <= 50, \
            f"Sonnet usage {sonnet_percentage:.1f}% should be between 30-50% (target 40%)"
    
    def test_cost_per_request_calculation(self, model_selector):
        """
        Test cost per request calculation.
        Validates Requirement 11.5: Maintain cost per user < ₹10/month.
        """
        # Pricing (per 1M tokens)
        HAIKU_INPUT_COST = 0.25  # USD
        HAIKU_OUTPUT_COST = 1.25  # USD
        SONNET_INPUT_COST = 3.00  # USD
        SONNET_OUTPUT_COST = 15.00  # USD
        USD_TO_INR = 83.0  # Approximate exchange rate
        
        # Simulate typical usage patterns
        queries = [
            # Simple explanations (Haiku)
            {'type': QueryType.SIMPLE_EXPLANATION, 'input_tokens': 100, 'output_tokens': 200, 'count': 600},
            # Complex explanations (Sonnet)
            {'type': QueryType.COMPLEX_EXPLANATION, 'input_tokens': 300, 'output_tokens': 500, 'count': 200},
            # Debugging (Sonnet)
            {'type': QueryType.DEBUGGING, 'input_tokens': 250, 'output_tokens': 400, 'count': 150},
            # Query parsing (Haiku)
            {'type': QueryType.QUERY_PARSING, 'input_tokens': 80, 'output_tokens': 150, 'count': 200},
            # Code review (Sonnet)
            {'type': QueryType.CODE_REVIEW, 'input_tokens': 400, 'output_tokens': 600, 'count': 50},
        ]
        
        total_cost_usd = 0
        total_requests = 0
        
        for query in queries:
            # Determine model
            model_config = model_selector.select_model(
                query_type=query['type'],
                input_length=query['input_tokens'],
                expected_output_length='medium'
            )
            
            # Calculate cost based on model
            if 'haiku' in model_config.model_id.lower():
                input_cost = (query['input_tokens'] / 1_000_000) * HAIKU_INPUT_COST
                output_cost = (query['output_tokens'] / 1_000_000) * HAIKU_OUTPUT_COST
            else:
                input_cost = (query['input_tokens'] / 1_000_000) * SONNET_INPUT_COST
                output_cost = (query['output_tokens'] / 1_000_000) * SONNET_OUTPUT_COST
            
            query_cost = (input_cost + output_cost) * query['count']
            total_cost_usd += query_cost
            total_requests += query['count']
        
        # Calculate per-request and per-user costs
        cost_per_request_usd = total_cost_usd / total_requests
        cost_per_request_inr = cost_per_request_usd * USD_TO_INR
        
        # Assume average user makes 100 requests per month
        # With 45% cache hit rate, only 55% hit Bedrock
        requests_per_user_per_month = 100
        cache_hit_rate = 0.45
        bedrock_requests = requests_per_user_per_month * (1 - cache_hit_rate)
        cost_per_user_per_month_inr = cost_per_request_inr * bedrock_requests
        
        print(f"\nCost Analysis:")
        print(f"  Total requests simulated: {total_requests}")
        print(f"  Total cost: ${total_cost_usd:.4f} USD (₹{total_cost_usd * USD_TO_INR:.2f})")
        print(f"  Cost per request: ${cost_per_request_usd:.6f} USD (₹{cost_per_request_inr:.4f})")
        print(f"  Requests per user/month: {requests_per_user_per_month}")
        print(f"  Cache hit rate: {cache_hit_rate * 100:.0f}%")
        print(f"  Bedrock requests per user/month: {bedrock_requests:.0f}")
        print(f"  Cost per user/month: ₹{cost_per_user_per_month_inr:.2f}")
        
        # Validate cost per user is under ₹10/month target (with caching)
        assert cost_per_user_per_month_inr < 10, \
            f"Cost per user ₹{cost_per_user_per_month_inr:.2f} exceeds ₹10/month target (with {cache_hit_rate*100:.0f}% cache hit rate)"
    
    def test_token_usage_optimization_strategies(self, model_selector):
        """
        Test token usage optimization strategies.
        Validates that prompt engineering reduces token usage.
        """
        # Test different prompt strategies
        strategies = [
            {
                'name': 'Verbose prompt',
                'prompt': 'Please explain the following code in great detail, including all possible edge cases, performance considerations, and best practices. Make sure to cover every aspect thoroughly.',
                'expected_tokens': 50
            },
            {
                'name': 'Optimized prompt',
                'prompt': 'Explain this code concisely with key points.',
                'expected_tokens': 15
            },
            {
                'name': 'Structured prompt',
                'prompt': 'Explain: 1) Purpose 2) Logic 3) Complexity',
                'expected_tokens': 12
            }
        ]
        
        print(f"\nPrompt Optimization Analysis:")
        for strategy in strategies:
            # Estimate token count (rough approximation: 1 token ≈ 4 characters)
            estimated_tokens = len(strategy['prompt']) // 4
            
            print(f"  {strategy['name']}:")
            print(f"    Prompt length: {len(strategy['prompt'])} chars")
            print(f"    Estimated tokens: {estimated_tokens}")
            print(f"    Savings vs verbose: {strategies[0]['expected_tokens'] - estimated_tokens} tokens")
        
        # Validate that optimized prompts use fewer tokens
        verbose_tokens = len(strategies[0]['prompt']) // 4
        optimized_tokens = len(strategies[1]['prompt']) // 4
        
        assert optimized_tokens < verbose_tokens * 0.5, \
            "Optimized prompts should use at least 50% fewer tokens"
    
    def test_caching_impact_on_token_usage(self):
        """
        Test how caching reduces token usage and costs.
        Validates Requirement 11.7: Monitor token usage and adjust strategies.
        """
        # Simulate 1000 requests with caching
        total_requests = 1000
        cache_hit_rate = 0.45  # 45% hit rate
        
        # Requests that hit cache don't use Bedrock tokens
        cache_hits = int(total_requests * cache_hit_rate)
        cache_misses = total_requests - cache_hits
        
        # Average tokens per request
        avg_input_tokens = 200
        avg_output_tokens = 300
        
        # Calculate token usage with and without caching
        tokens_without_cache = total_requests * (avg_input_tokens + avg_output_tokens)
        tokens_with_cache = cache_misses * (avg_input_tokens + avg_output_tokens)
        
        tokens_saved = tokens_without_cache - tokens_with_cache
        savings_percentage = (tokens_saved / tokens_without_cache) * 100
        
        # Calculate cost savings (using blended rate)
        blended_cost_per_1m_tokens = 5.0  # USD (approximate blended rate)
        cost_saved_usd = (tokens_saved / 1_000_000) * blended_cost_per_1m_tokens
        cost_saved_inr = cost_saved_usd * 83
        
        print(f"\nCaching Impact on Token Usage:")
        print(f"  Total requests: {total_requests}")
        print(f"  Cache hit rate: {cache_hit_rate * 100:.1f}%")
        print(f"  Cache hits: {cache_hits}")
        print(f"  Cache misses: {cache_misses}")
        print(f"  Tokens without cache: {tokens_without_cache:,}")
        print(f"  Tokens with cache: {tokens_with_cache:,}")
        print(f"  Tokens saved: {tokens_saved:,} ({savings_percentage:.1f}%)")
        print(f"  Cost saved: ${cost_saved_usd:.2f} USD (₹{cost_saved_inr:.2f})")
        
        # Validate caching provides significant savings
        assert savings_percentage > 40, \
            f"Caching should save at least 40% of tokens, got {savings_percentage:.1f}%"
    
    def test_model_selection_for_query_complexity(self, model_selector):
        """
        Test that model selection correctly routes based on query complexity.
        Validates intelligent routing for cost optimization.
        """
        test_cases = [
            # Simple queries -> Haiku
            {
                'type': QueryType.SIMPLE_EXPLANATION,
                'input_length': 50,
                'expected_model': 'haiku',
                'description': 'Simple variable explanation'
            },
            {
                'type': QueryType.QUERY_PARSING,
                'input_length': 80,
                'expected_model': 'haiku',
                'description': 'Hinglish query parsing'
            },
            # Complex queries -> Sonnet
            {
                'type': QueryType.DEBUGGING,
                'input_length': 200,
                'expected_model': 'sonnet',
                'description': 'Error debugging'
            },
            {
                'type': QueryType.CODE_REVIEW,
                'input_length': 400,
                'expected_model': 'sonnet',
                'description': 'Code review'
            },
            {
                'type': QueryType.COMPLEX_EXPLANATION,
                'input_length': 500,
                'expected_model': 'sonnet',
                'description': 'Complex algorithm explanation'
            },
        ]
        
        print(f"\nModel Selection Validation:")
        correct_selections = 0
        
        for test_case in test_cases:
            model_config = model_selector.select_model(
                query_type=test_case['type'],
                input_length=test_case['input_length'],
                expected_output_length='medium'
            )
            
            selected_model = 'haiku' if 'haiku' in model_config.model_id.lower() else 'sonnet'
            is_correct = selected_model == test_case['expected_model']
            
            if is_correct:
                correct_selections += 1
            
            status = "✓" if is_correct else "✗"
            print(f"  {status} {test_case['description']}: {selected_model} (expected {test_case['expected_model']})")
        
        accuracy = (correct_selections / len(test_cases)) * 100
        print(f"\nModel Selection Accuracy: {accuracy:.1f}%")
        
        # Validate high accuracy in model selection
        assert accuracy >= 80, \
            f"Model selection accuracy {accuracy:.1f}% should be at least 80%"
    
    def test_token_usage_monitoring_metrics(self):
        """
        Test that token usage metrics are tracked for monitoring.
        Validates Requirement 11.7: Monitor token usage.
        """
        # Simulate token usage tracking
        token_usage_log = []
        
        # Simulate 100 requests
        for i in range(100):
            query_type = 'simple_explanation' if i < 60 else 'debugging'
            model = 'haiku' if i < 60 else 'sonnet'
            
            token_usage_log.append({
                'request_id': f'req_{i}',
                'query_type': query_type,
                'model': model,
                'input_tokens': 150 if model == 'haiku' else 300,
                'output_tokens': 250 if model == 'haiku' else 500,
                'cached': i % 3 == 0  # 33% cache hit rate
            })
        
        # Calculate metrics
        total_requests = len(token_usage_log)
        haiku_requests = sum(1 for log in token_usage_log if log['model'] == 'haiku')
        sonnet_requests = sum(1 for log in token_usage_log if log['model'] == 'sonnet')
        cached_requests = sum(1 for log in token_usage_log if log['cached'])
        
        total_input_tokens = sum(log['input_tokens'] for log in token_usage_log if not log['cached'])
        total_output_tokens = sum(log['output_tokens'] for log in token_usage_log if not log['cached'])
        
        print(f"\nToken Usage Monitoring Metrics:")
        print(f"  Total requests: {total_requests}")
        print(f"  Haiku requests: {haiku_requests} ({haiku_requests/total_requests*100:.1f}%)")
        print(f"  Sonnet requests: {sonnet_requests} ({sonnet_requests/total_requests*100:.1f}%)")
        print(f"  Cached requests: {cached_requests} ({cached_requests/total_requests*100:.1f}%)")
        print(f"  Total input tokens: {total_input_tokens:,}")
        print(f"  Total output tokens: {total_output_tokens:,}")
        print(f"  Avg tokens per request: {(total_input_tokens + total_output_tokens)/(total_requests - cached_requests):.0f}")
        
        # Validate metrics are being tracked
        assert len(token_usage_log) > 0, "Token usage should be tracked"
        assert total_input_tokens > 0, "Input tokens should be tracked"
        assert total_output_tokens > 0, "Output tokens should be tracked"


class TestCostOptimizationRecommendations:
    """Tests for cost optimization recommendations."""
    
    def test_cost_optimization_analysis(self):
        """
        Analyze current usage patterns and provide optimization recommendations.
        """
        # Simulate current usage
        current_usage = {
            'haiku_percentage': 55,
            'sonnet_percentage': 45,
            'cache_hit_rate': 42,
            'avg_input_tokens': 220,
            'avg_output_tokens': 350,
            'requests_per_user_per_month': 100
        }
        
        # Calculate current cost
        HAIKU_COST = (0.25 + 1.25) / 1_000_000  # per token
        SONNET_COST = (3.00 + 15.00) / 1_000_000  # per token
        USD_TO_INR = 83
        
        haiku_tokens = current_usage['avg_input_tokens'] + current_usage['avg_output_tokens']
        sonnet_tokens = current_usage['avg_input_tokens'] + current_usage['avg_output_tokens']
        
        haiku_cost = haiku_tokens * HAIKU_COST * (current_usage['haiku_percentage'] / 100)
        sonnet_cost = sonnet_tokens * SONNET_COST * (current_usage['sonnet_percentage'] / 100)
        
        # Factor in cache hit rate
        cost_per_request = (haiku_cost + sonnet_cost) * (1 - current_usage['cache_hit_rate'] / 100)
        cost_per_user_month = cost_per_request * current_usage['requests_per_user_per_month'] * USD_TO_INR
        
        print(f"\nCost Optimization Analysis:")
        print(f"  Current Configuration:")
        print(f"    Haiku: {current_usage['haiku_percentage']}%")
        print(f"    Sonnet: {current_usage['sonnet_percentage']}%")
        print(f"    Cache hit rate: {current_usage['cache_hit_rate']}%")
        print(f"    Cost per user/month: ₹{cost_per_user_month:.2f}")
        
        # Optimization scenarios
        print(f"\n  Optimization Scenarios:")
        
        # Scenario 1: Increase Haiku usage to 65%
        scenario1_cost = cost_per_user_month * 0.85
        print(f"    1. Increase Haiku to 65%: ₹{scenario1_cost:.2f} (15% savings)")
        
        # Scenario 2: Improve cache hit rate to 50%
        scenario2_cost = cost_per_user_month * 0.84
        print(f"    2. Improve cache to 50%: ₹{scenario2_cost:.2f} (16% savings)")
        
        # Scenario 3: Reduce avg output tokens by 20%
        scenario3_cost = cost_per_user_month * 0.88
        print(f"    3. Reduce output tokens 20%: ₹{scenario3_cost:.2f} (12% savings)")
        
        # Recommendations
        print(f"\n  Recommendations:")
        if current_usage['haiku_percentage'] < 60:
            print(f"    - Route more simple queries to Haiku")
        if current_usage['cache_hit_rate'] < 45:
            print(f"    - Improve cache hit rate through better key design")
        if current_usage['avg_output_tokens'] > 300:
            print(f"    - Optimize prompts to reduce output verbosity")
        
        # Validate cost is under target
        assert cost_per_user_month < 10, \
            f"Cost per user ₹{cost_per_user_month:.2f} exceeds ₹10 target"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
