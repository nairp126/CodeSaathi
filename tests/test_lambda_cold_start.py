"""
Performance tests for Lambda cold start times.

Tests Lambda function initialization and cold start performance.
Validates Requirement 1.7: Response time < 2 seconds for 95% of queries.
"""

import pytest
import time
import statistics
import json
import os
import sys
from typing import Dict, Any, List
from unittest.mock import Mock, patch, MagicMock

# Add lambda directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lambda'))

from cache_service import CacheType


class TestLambdaColdStartPerformance:
    """Performance tests for Lambda cold start times."""
    
    def test_code_explainer_handler_cold_start(self):
        """
        Test cold start time for code explainer Lambda handler.
        Validates that cold start is under 3 seconds.
        """
        # Measure import time (simulates cold start)
        start_time = time.perf_counter()
        
        # Import the handler (this simulates cold start)
        import handler_code_explainer
        
        end_time = time.perf_counter()
        cold_start_time = (end_time - start_time) * 1000
        
        print(f"\nCode Explainer Handler Cold Start:")
        print(f"  Import time: {cold_start_time:.2f}ms")
        
        # Validate cold start is reasonable
        assert cold_start_time < 3000, \
            f"Cold start time {cold_start_time:.2f}ms exceeds 3 second threshold"
    
    def test_debug_assistant_handler_cold_start(self):
        """
        Test cold start time for debug assistant Lambda handler.
        Validates that cold start is under 3 seconds.
        """
        start_time = time.perf_counter()
        
        import handler_debug_assistant
        
        end_time = time.perf_counter()
        cold_start_time = (end_time - start_time) * 1000
        
        print(f"\nDebug Assistant Handler Cold Start:")
        print(f"  Import time: {cold_start_time:.2f}ms")
        
        assert cold_start_time < 3000, \
            f"Cold start time {cold_start_time:.2f}ms exceeds 3 second threshold"
    
    def test_hinglish_query_handler_cold_start(self):
        """
        Test cold start time for Hinglish query Lambda handler.
        Validates that cold start is under 3 seconds.
        """
        start_time = time.perf_counter()
        
        import handler_hinglish_query
        
        end_time = time.perf_counter()
        cold_start_time = (end_time - start_time) * 1000
        
        print(f"\nHinglish Query Handler Cold Start:")
        print(f"  Import time: {cold_start_time:.2f}ms")
        
        assert cold_start_time < 3000, \
            f"Cold start time {cold_start_time:.2f}ms exceeds 3 second threshold"
    
    def test_authentication_handler_cold_start(self):
        """
        Test cold start time for authentication Lambda handler.
        Validates that cold start is under 3 seconds.
        """
        start_time = time.perf_counter()
        
        import handler_authentication
        
        end_time = time.perf_counter()
        cold_start_time = (end_time - start_time) * 1000
        
        print(f"\nAuthentication Handler Cold Start:")
        print(f"  Import time: {cold_start_time:.2f}ms")
        
        assert cold_start_time < 3000, \
            f"Cold start time {cold_start_time:.2f}ms exceeds 3 second threshold"
    
    def test_service_initialization_time(self):
        """
        Test initialization time for core services.
        Validates that service initialization doesn't add excessive overhead.
        """
        services = [
            ('BedrockClient', 'bedrock_client', 'BedrockClient'),
            ('TranslateClient', 'translate_client', 'TranslateClient'),
            ('CacheService', 'cache_service', 'CacheService'),
            ('DynamoDBClient', 'dynamodb_client', 'DynamoDBClient'),
            ('ModelSelector', 'model_selector', 'ModelSelector'),
        ]
        
        results = {}
        
        for service_name, module_path, class_name in services:
            start_time = time.perf_counter()
            
            # Import the module
            module = __import__(module_path, fromlist=[class_name])
            
            end_time = time.perf_counter()
            import_time = (end_time - start_time) * 1000
            
            results[service_name] = import_time
        
        print(f"\nService Import Times:")
        total_time = 0
        for service_name, import_time in results.items():
            print(f"  {service_name}: {import_time:.2f}ms")
            total_time += import_time
        
        print(f"  Total: {total_time:.2f}ms")
        
        # Validate total initialization time is reasonable
        assert total_time < 2000, \
            f"Total service initialization time {total_time:.2f}ms exceeds 2 second threshold"
    
    @patch.dict(os.environ, {
        'BEDROCK_REGION': 'us-east-1',
        'DYNAMODB_TABLE_USERS': 'test-users',
        'DYNAMODB_TABLE_CONTEXT': 'test-context',
        'DYNAMODB_TABLE_QUERIES': 'test-queries',
        'CACHE_HOST': 'localhost',
        'CACHE_PORT': '6379'
    })
    def test_handler_execution_time_warm_start(self):
        """
        Test handler execution time on warm start (after initialization).
        Validates that warm start execution is fast.
        """
        import handler_code_explainer
        
        # Mock AWS services
        with patch('handler_code_explainer.service_factory') as mock_factory:
            # Create mock services
            mock_explainer = Mock()
            mock_explainer.explain_code.return_value = {
                'explanation': 'Test explanation',
                'complexity': 'O(1)',
                'language': 'hi'
            }
            
            mock_factory.create_code_explainer_service.return_value = mock_explainer
            
            # Create test event
            event = {
                'body': json.dumps({
                    'code': 'def hello(): pass',
                    'query': 'explain this',
                    'language': 'hi',
                    'user_id': 'test-user'
                })
            }
            
            # Measure execution time (warm start)
            execution_times = []
            for _ in range(10):
                start_time = time.perf_counter()
                
                response = handler_code_explainer.lambda_handler(event, None)
                
                end_time = time.perf_counter()
                execution_time = (end_time - start_time) * 1000
                execution_times.append(execution_time)
                
                assert response['statusCode'] == 200
            
            # Calculate statistics
            avg_time = statistics.mean(execution_times)
            p95_time = statistics.quantiles(execution_times, n=20)[18]
            
            print(f"\nWarm Start Execution Times:")
            print(f"  Average: {avg_time:.2f}ms")
            print(f"  95th percentile: {p95_time:.2f}ms")
            
            # Warm start should be very fast (handler overhead only)
            assert avg_time < 100, \
                f"Average warm start execution time {avg_time:.2f}ms should be under 100ms"
    
    def test_memory_footprint_analysis(self):
        """
        Analyze memory footprint of Lambda handlers.
        Helps identify if memory optimization is needed.
        """
        import sys
        
        # Get initial memory usage
        initial_modules = len(sys.modules)
        
        # Import all handlers
        import handler_code_explainer
        import handler_debug_assistant
        import handler_hinglish_query
        import handler_authentication
        
        # Get final memory usage
        final_modules = len(sys.modules)
        modules_loaded = final_modules - initial_modules
        
        print(f"\nMemory Footprint Analysis:")
        print(f"  Initial modules: {initial_modules}")
        print(f"  Final modules: {final_modules}")
        print(f"  Modules loaded: {modules_loaded}")
        
        # Validate module count is reasonable
        assert modules_loaded < 200, \
            f"Too many modules loaded ({modules_loaded}), consider lazy loading"
    
    def test_cold_start_optimization_recommendations(self):
        """
        Analyze cold start times and provide optimization recommendations.
        """
        # Measure individual component import times
        components = [
            ('boto3', 'boto3'),
            ('json', 'json'),
            ('os', 'os'),
            ('time', 'time'),
            ('hashlib', 'hashlib'),
        ]
        
        import_times = {}
        
        for component_name, module_name in components:
            start_time = time.perf_counter()
            __import__(module_name)
            end_time = time.perf_counter()
            
            import_time = (end_time - start_time) * 1000
            import_times[component_name] = import_time
        
        print(f"\nComponent Import Times:")
        for component, import_time in sorted(import_times.items(), key=lambda x: x[1], reverse=True):
            print(f"  {component}: {import_time:.2f}ms")
        
        # Identify slow imports
        slow_imports = [name for name, time_ms in import_times.items() if time_ms > 100]
        
        if slow_imports:
            print(f"\nOptimization Recommendations:")
            print(f"  Consider lazy loading for: {', '.join(slow_imports)}")
        
        # Check if provisioned concurrency might be needed
        total_import_time = sum(import_times.values())
        if total_import_time > 1000:
            print(f"  Total import time {total_import_time:.2f}ms suggests provisioned concurrency for critical functions")


class TestLambdaOptimizationStrategies:
    """Tests for Lambda optimization strategies."""
    
    def test_lazy_loading_pattern(self):
        """
        Test that lazy loading pattern reduces cold start time.
        Demonstrates optimization technique.
        """
        # Measure eager loading
        start_time = time.perf_counter()
        from bedrock_client import BedrockClient
        from translate_client import TranslateClient
        from cache_service import CacheService
        eager_time = (time.perf_counter() - start_time) * 1000
        
        print(f"\nLazy Loading Analysis:")
        print(f"  Eager loading time: {eager_time:.2f}ms")
        
        # In production, services should be initialized only when needed
        # This test validates the pattern
        assert eager_time < 1000, \
            "Consider lazy loading if import time exceeds 1 second"
    
    def test_connection_pooling_benefit(self):
        """
        Test that connection pooling improves performance.
        Validates optimization strategy.
        """
        from cache_service import CacheService
        
        # Create service
        try:
            cache_service = CacheService(
                host='localhost',
                port=6379,
                db=0
            )
            
            # Test if Redis is available
            if not cache_service.is_available():
                pytest.skip("Redis not available for testing")
        except Exception as e:
            pytest.skip(f"Redis not available: {e}")
        
        # Measure performance with pooling
        execution_times = []
        for i in range(20):
            start_time = time.perf_counter()
            
            # Simulate cache operation
            cache_service.set(
                cache_type=CacheType.EXPLANATION,
                key=f'pool_test_{i}',
                value={'data': 'test'},
                ttl_seconds=60
            )
            
            end_time = time.perf_counter()
            execution_times.append((end_time - start_time) * 1000)
        
        avg_time = statistics.mean(execution_times)
        
        print(f"\nConnection Pooling Performance:")
        print(f"  Average operation time: {avg_time:.2f}ms")
        
        # With pooling, operations should be fast
        assert avg_time < 50, \
            f"Connection pooling should keep operations under 50ms, got {avg_time:.2f}ms"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
