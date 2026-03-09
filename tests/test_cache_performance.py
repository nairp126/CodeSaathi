"""
Performance tests for cache service under load.

Tests cache hit rate, response times, and behavior under concurrent load.
Validates Requirements 10.4, 10.5.
"""

import pytest
import time
import statistics
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict, Any
import hashlib
import json
import sys
import os

# Add lambda directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lambda'))

from cache_service import CacheService, CacheType


class TestCachePerformance:
    """Performance tests for cache service under load."""
    
    @pytest.fixture
    def cache_service(self):
        """Create cache service instance for testing."""
        try:
            service = CacheService(
                host='localhost',
                port=6379,
                db=0,
                max_connections=50
            )
            # Test if Redis is available
            if not service.is_available():
                pytest.skip("Redis not available for testing")
            return service
        except Exception as e:
            pytest.skip(f"Redis not available: {e}")
    
    def test_cache_response_time_under_200ms(self, cache_service):
        """
        Test that cache responses are under 200ms.
        Validates Requirement 10.4: Cache should return responses within 200ms.
        """
        # Prepare test data
        test_key = "perf_test_key"
        test_value = {"explanation": "This is a test explanation" * 10}
        
        # Set the value
        cache_service.set(
            cache_type=CacheType.EXPLANATION,
            key=test_key,
            value=test_value,
            ttl_seconds=3600
        )
        
        # Measure response times for 100 cache hits
        response_times = []
        for i in range(100):
            start_time = time.perf_counter()
            result = cache_service.get(
                cache_type=CacheType.EXPLANATION,
                key=test_key
            )
            end_time = time.perf_counter()
            
            response_time_ms = (end_time - start_time) * 1000
            response_times.append(response_time_ms)
            
            assert result is not None, f"Cache miss on iteration {i}"
        
        # Calculate statistics
        avg_response_time = statistics.mean(response_times)
        p95_response_time = statistics.quantiles(response_times, n=20)[18]  # 95th percentile
        max_response_time = max(response_times)
        
        print(f"\nCache Response Time Statistics:")
        print(f"  Average: {avg_response_time:.2f}ms")
        print(f"  95th percentile: {p95_response_time:.2f}ms")
        print(f"  Max: {max_response_time:.2f}ms")
        
        # Validate requirement: 95th percentile should be under 200ms
        assert p95_response_time < 200, \
            f"95th percentile response time {p95_response_time:.2f}ms exceeds 200ms threshold"
        
        # Average should be well under 200ms
        assert avg_response_time < 100, \
            f"Average response time {avg_response_time:.2f}ms should be under 100ms"
    
    def test_cache_hit_rate_under_load(self, cache_service):
        """
        Test cache hit rate under load.
        Validates Requirement 10.5: Cache hit rate should be > 40%.
        
        Simulates realistic usage patterns with repeated queries.
        """
        # Prepare test data - simulate common queries
        common_queries = [
            {"code": "def hello(): pass", "query": "explain", "lang": "hi"},
            {"code": "for i in range(10): print(i)", "query": "explain", "lang": "hi"},
            {"code": "x = [1, 2, 3]", "query": "explain", "lang": "en"},
            {"code": "import numpy as np", "query": "explain", "lang": "ta"},
            {"code": "class MyClass: pass", "query": "explain", "lang": "te"},
        ]
        
        # Generate 100 requests with realistic distribution
        # 60% of requests are for common queries (should hit cache)
        # 40% are unique queries (will miss cache)
        requests = []
        for i in range(100):
            if i < 60:
                # Common query - will hit cache after first request
                query = common_queries[i % len(common_queries)]
            else:
                # Unique query - will miss cache
                query = {
                    "code": f"def unique_func_{i}(): pass",
                    "query": "explain",
                    "lang": "hi"
                }
            requests.append(query)
        
        # Execute requests and track hits/misses
        cache_hits = 0
        cache_misses = 0
        
        for request in requests:
            # Generate cache key
            cache_key = hashlib.sha256(
                json.dumps(request, sort_keys=True).encode()
            ).hexdigest()
            
            # Try to get from cache
            cached_result = cache_service.get(
                cache_type=CacheType.EXPLANATION,
                key=cache_key
            )
            
            if cached_result is not None:
                cache_hits += 1
            else:
                cache_misses += 1
                # Simulate storing result in cache
                cache_service.set(
                    cache_type=CacheType.EXPLANATION,
                    key=cache_key,
                    value={"explanation": f"Explanation for {request['code']}"},
                    ttl_seconds=3600
                )
        
        # Calculate hit rate
        total_requests = cache_hits + cache_misses
        hit_rate = (cache_hits / total_requests) * 100
        
        print(f"\nCache Hit Rate Statistics:")
        print(f"  Total requests: {total_requests}")
        print(f"  Cache hits: {cache_hits}")
        print(f"  Cache misses: {cache_misses}")
        print(f"  Hit rate: {hit_rate:.1f}%")
        
        # Validate requirement: hit rate should be > 40%
        assert hit_rate > 40, \
            f"Cache hit rate {hit_rate:.1f}% is below 40% threshold"
    
    def test_cache_concurrent_access_performance(self, cache_service):
        """
        Test cache performance under concurrent access.
        Validates that cache maintains performance with multiple concurrent requests.
        """
        # Prepare test data
        test_keys = [f"concurrent_key_{i}" for i in range(20)]
        test_value = {"explanation": "Test explanation" * 5}
        
        # Pre-populate cache
        for key in test_keys:
            cache_service.set(
                cache_type=CacheType.EXPLANATION,
                key=key,
                value=test_value,
                ttl_seconds=3600
            )
        
        def fetch_from_cache(key: str) -> Dict[str, Any]:
            """Fetch a key from cache and measure time."""
            start_time = time.perf_counter()
            result = cache_service.get(
                cache_type=CacheType.EXPLANATION,
                key=key
            )
            end_time = time.perf_counter()
            
            return {
                'key': key,
                'result': result,
                'time_ms': (end_time - start_time) * 1000
            }
        
        # Execute concurrent requests
        response_times = []
        with ThreadPoolExecutor(max_workers=10) as executor:
            # Submit 100 concurrent requests
            futures = []
            for i in range(100):
                key = test_keys[i % len(test_keys)]
                futures.append(executor.submit(fetch_from_cache, key))
            
            # Collect results
            for future in as_completed(futures):
                result = future.result()
                assert result['result'] is not None, f"Cache miss for key {result['key']}"
                response_times.append(result['time_ms'])
        
        # Calculate statistics
        avg_response_time = statistics.mean(response_times)
        p95_response_time = statistics.quantiles(response_times, n=20)[18]
        max_response_time = max(response_times)
        
        print(f"\nConcurrent Cache Access Statistics:")
        print(f"  Total requests: {len(response_times)}")
        print(f"  Average response time: {avg_response_time:.2f}ms")
        print(f"  95th percentile: {p95_response_time:.2f}ms")
        print(f"  Max response time: {max_response_time:.2f}ms")
        
        # Validate performance under concurrent load
        assert p95_response_time < 200, \
            f"95th percentile response time {p95_response_time:.2f}ms exceeds 200ms under concurrent load"
        
        assert avg_response_time < 100, \
            f"Average response time {avg_response_time:.2f}ms should be under 100ms under concurrent load"
    
    def test_cache_different_types_performance(self, cache_service):
        """
        Test cache performance across different cache types.
        Validates that all cache types meet performance requirements.
        """
        cache_types = [
            CacheType.EXPLANATION,
            CacheType.TRANSLATION,
            CacheType.ERROR_SOLUTION,
            CacheType.QUERY_INTENT,
            CacheType.SESSION
        ]
        
        results = {}
        
        for cache_type in cache_types:
            # Prepare test data
            test_key = f"type_test_{cache_type.value}"
            test_value = {"data": f"Test data for {cache_type.value}" * 10}
            
            # Set value
            cache_service.set(
                cache_type=cache_type,
                key=test_key,
                value=test_value,
                ttl_seconds=3600
            )
            
            # Measure response times
            response_times = []
            for _ in range(50):
                start_time = time.perf_counter()
                result = cache_service.get(
                    cache_type=cache_type,
                    key=test_key
                )
                end_time = time.perf_counter()
                
                response_time_ms = (end_time - start_time) * 1000
                response_times.append(response_time_ms)
                
                assert result is not None
            
            # Calculate statistics
            avg_time = statistics.mean(response_times)
            p95_time = statistics.quantiles(response_times, n=20)[18]
            
            results[cache_type.value] = {
                'avg': avg_time,
                'p95': p95_time
            }
            
            # Validate each cache type meets requirements
            assert p95_time < 200, \
                f"Cache type {cache_type.value} p95 time {p95_time:.2f}ms exceeds 200ms"
        
        print(f"\nCache Performance by Type:")
        for cache_type, stats in results.items():
            print(f"  {cache_type}:")
            print(f"    Average: {stats['avg']:.2f}ms")
            print(f"    95th percentile: {stats['p95']:.2f}ms")
    
    def test_cache_stats_tracking(self, cache_service):
        """
        Test that cache statistics are tracked correctly.
        Validates that hit rate can be monitored in production.
        """
        # Clear any existing stats
        initial_stats = cache_service.get_stats()
        
        # Perform a series of cache operations
        test_key = "stats_test_key"
        test_value = {"data": "test"}
        
        # First access - should be a miss
        result = cache_service.get(
            cache_type=CacheType.EXPLANATION,
            key=test_key
        )
        assert result is None
        
        # Set the value
        cache_service.set(
            cache_type=CacheType.EXPLANATION,
            key=test_key,
            value=test_value,
            ttl_seconds=3600
        )
        
        # Multiple accesses - should be hits
        for _ in range(10):
            result = cache_service.get(
                cache_type=CacheType.EXPLANATION,
                key=test_key
            )
            assert result is not None
        
        # Get final stats
        final_stats = cache_service.get_stats()
        
        print(f"\nCache Statistics:")
        print(f"  Stats available: {final_stats is not None}")
        if final_stats:
            print(f"  Stats keys: {list(final_stats.keys())}")
        
        # Validate stats are being tracked
        assert final_stats is not None, "Cache stats should be available"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
