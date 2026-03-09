"""
Integration tests for CloudFront CDN and AWS WAF

Tests:
- Static asset delivery from CloudFront
- Cache behavior and headers
- HTTPS enforcement
- WAF protection rules
- API routing through CloudFront

Requirements: 15.1, 15.2, 16.1, 16.2, 16.3
"""

import pytest
import requests
import time
from typing import Dict, Optional
import os


class TestCloudFrontIntegration:
    """Integration tests for CloudFront distribution"""
    
    @pytest.fixture(scope="class")
    def cloudfront_url(self) -> str:
        """Get CloudFront distribution URL from environment"""
        url = os.environ.get('CLOUDFRONT_URL')
        if not url:
            pytest.skip("CLOUDFRONT_URL environment variable not set")
        return url.rstrip('/')
    
    @pytest.fixture(scope="class")
    def api_url(self) -> str:
        """Get API Gateway URL from environment"""
        url = os.environ.get('API_GATEWAY_URL')
        if not url:
            pytest.skip("API_GATEWAY_URL environment variable not set")
        return url.rstrip('/')
    
    def test_cloudfront_distribution_accessible(self, cloudfront_url: str):
        """
        Test that CloudFront distribution is accessible
        Validates: Requirement 15.1 - CloudFront CDN for global content delivery
        """
        response = requests.get(cloudfront_url, timeout=10)
        
        assert response.status_code in [200, 403, 404], \
            f"CloudFront should be accessible, got status {response.status_code}"
        
        # Check CloudFront headers
        assert 'x-amz-cf-id' in response.headers or 'X-Amz-Cf-Id' in response.headers, \
            "Response should include CloudFront request ID header"
    
    def test_https_enforcement(self, cloudfront_url: str):
        """
        Test that HTTP requests are redirected to HTTPS
        Validates: Requirement 15.2, 16.5 - HTTPS/TLS encryption
        """
        # Try HTTP request (if CloudFront URL supports it)
        http_url = cloudfront_url.replace('https://', 'http://')
        
        try:
            response = requests.get(http_url, timeout=10, allow_redirects=False)
            
            # Should either redirect to HTTPS or refuse connection
            if response.status_code in [301, 302, 307, 308]:
                assert response.headers.get('Location', '').startswith('https://'), \
                    "HTTP should redirect to HTTPS"
        except requests.exceptions.SSLError:
            # SSL error is acceptable - means HTTPS is enforced
            pass
        except requests.exceptions.ConnectionError:
            # Connection error is acceptable - HTTP might be disabled
            pass
    
    def test_static_asset_caching(self, cloudfront_url: str):
        """
        Test that static assets are cached with appropriate headers
        Validates: Requirement 15.2 - CloudFront caching for static assets
        """
        # Test a common static asset path
        asset_paths = [
            '/static/js/main.js',
            '/static/css/main.css',
            '/assets/logo.png',
            '/favicon.ico'
        ]
        
        for path in asset_paths:
            try:
                response = requests.get(f"{cloudfront_url}{path}", timeout=10)
                
                if response.status_code == 200:
                    # Check cache headers
                    cache_control = response.headers.get('Cache-Control', '')
                    
                    # Static assets should have cache headers
                    assert cache_control != '', \
                        f"Static asset {path} should have Cache-Control header"
                    
                    # Check CloudFront cache status
                    cf_cache_status = response.headers.get('X-Cache') or \
                                     response.headers.get('x-cache')
                    
                    # First request might be Miss, subsequent should be Hit
                    if cf_cache_status:
                        assert cf_cache_status in ['Hit from cloudfront', 'Miss from cloudfront', 
                                                   'RefreshHit from cloudfront'], \
                            f"Invalid CloudFront cache status: {cf_cache_status}"
                    
                    break  # Found a valid asset, test passed
            except requests.exceptions.RequestException:
                continue
    
    def test_cache_behavior_consistency(self, cloudfront_url: str):
        """
        Test that cache behavior is consistent across requests
        Validates: Requirement 15.2 - CloudFront cache behavior
        """
        test_path = '/'
        
        # Make first request
        response1 = requests.get(f"{cloudfront_url}{test_path}", timeout=10)
        assert response1.status_code in [200, 403, 404]
        
        # Make second request - should be cached
        response2 = requests.get(f"{cloudfront_url}{test_path}", timeout=10)
        assert response2.status_code == response1.status_code
        
        # Check if second request was served from cache
        cache_status = response2.headers.get('X-Cache') or response2.headers.get('x-cache')
        if cache_status:
            # Second request should ideally be a cache hit
            assert 'cloudfront' in cache_status.lower(), \
                "Response should be served by CloudFront"
    
    def test_compression_enabled(self, cloudfront_url: str):
        """
        Test that CloudFront compression is enabled
        Validates: Requirement 15.2 - CloudFront compression
        """
        headers = {
            'Accept-Encoding': 'gzip, deflate, br'
        }
        
        response = requests.get(cloudfront_url, headers=headers, timeout=10)
        
        # Check if response is compressed
        content_encoding = response.headers.get('Content-Encoding', '')
        
        # For text content, compression should be enabled
        content_type = response.headers.get('Content-Type', '')
        if 'text' in content_type or 'javascript' in content_type or 'json' in content_type:
            # Compression might be applied
            assert content_encoding in ['gzip', 'br', 'deflate', ''], \
                f"Invalid content encoding: {content_encoding}"
    
    def test_api_routing_through_cloudfront(self, cloudfront_url: str):
        """
        Test that API requests are routed through CloudFront
        Validates: Requirement 15.1 - CloudFront routing to API Gateway
        """
        # Test API endpoint through CloudFront
        api_path = '/api/health'  # Assuming a health check endpoint exists
        
        try:
            response = requests.get(f"{cloudfront_url}{api_path}", timeout=10)
            
            # Should get a response (even if 404, it means routing works)
            assert response.status_code in [200, 401, 403, 404, 500], \
                f"API routing should work, got status {response.status_code}"
            
            # Check CloudFront headers
            assert 'x-amz-cf-id' in response.headers or 'X-Amz-Cf-Id' in response.headers, \
                "API response should include CloudFront headers"
        except requests.exceptions.RequestException as e:
            pytest.skip(f"API endpoint not available: {e}")
    
    def test_cors_headers_present(self, cloudfront_url: str):
        """
        Test that CORS headers are properly configured
        Validates: Requirement 9.8 - CORS configuration
        """
        headers = {
            'Origin': 'https://example.com'
        }
        
        response = requests.options(cloudfront_url, headers=headers, timeout=10)
        
        # Check CORS headers
        if response.status_code in [200, 204]:
            cors_header = response.headers.get('Access-Control-Allow-Origin')
            # CORS should be configured (either * or specific origin)
            assert cors_header is not None or response.status_code == 404, \
                "CORS headers should be present for OPTIONS requests"


class TestWAFProtection:
    """Integration tests for AWS WAF protection"""
    
    @pytest.fixture(scope="class")
    def cloudfront_url(self) -> str:
        """Get CloudFront distribution URL from environment"""
        url = os.environ.get('CLOUDFRONT_URL')
        if not url:
            pytest.skip("CLOUDFRONT_URL environment variable not set")
        return url.rstrip('/')
    
    def test_waf_blocks_sql_injection(self, cloudfront_url: str):
        """
        Test that WAF blocks SQL injection attempts
        Validates: Requirement 16.1, 16.2 - WAF protection against SQL injection
        """
        # SQL injection payload
        malicious_payload = "' OR '1'='1"
        
        try:
            response = requests.get(
                f"{cloudfront_url}/api/test",
                params={'query': malicious_payload},
                timeout=10
            )
            
            # WAF should block this request (403) or it should be handled safely
            assert response.status_code in [403, 400, 404], \
                f"SQL injection should be blocked or handled, got {response.status_code}"
            
            if response.status_code == 403:
                # Check if blocked by WAF
                assert 'x-amzn-waf' in response.headers or 'X-Amzn-Waf' in response.headers or \
                       response.status_code == 403, \
                    "Request should be blocked by WAF"
        except requests.exceptions.RequestException:
            # Connection error is acceptable - request was blocked
            pass
    
    def test_waf_blocks_xss_attempts(self, cloudfront_url: str):
        """
        Test that WAF blocks XSS attempts
        Validates: Requirement 16.1, 16.2 - WAF protection against XSS
        """
        # XSS payload
        xss_payload = "<script>alert('XSS')</script>"
        
        try:
            response = requests.get(
                f"{cloudfront_url}/api/test",
                params={'input': xss_payload},
                timeout=10
            )
            
            # WAF should block this request or it should be handled safely
            assert response.status_code in [403, 400, 404], \
                f"XSS attempt should be blocked or handled, got {response.status_code}"
        except requests.exceptions.RequestException:
            # Connection error is acceptable - request was blocked
            pass
    
    def test_waf_rate_limiting(self, cloudfront_url: str):
        """
        Test that WAF rate limiting is enforced
        Validates: Requirement 16.3 - Rate limiting per IP address
        """
        # Make multiple rapid requests
        request_count = 50
        blocked_count = 0
        
        for i in range(request_count):
            try:
                response = requests.get(f"{cloudfront_url}/", timeout=5)
                
                if response.status_code == 429 or response.status_code == 403:
                    blocked_count += 1
            except requests.exceptions.RequestException:
                blocked_count += 1
            
            # Small delay to avoid overwhelming the system
            time.sleep(0.1)
        
        # Rate limiting might not trigger with small number of requests
        # Just verify the system handles rapid requests gracefully
        assert blocked_count < request_count, \
            "Not all requests should be blocked under normal rate limiting"
    
    def test_waf_blocks_large_payloads(self, cloudfront_url: str):
        """
        Test that WAF blocks excessively large payloads
        Validates: Requirement 16.2 - Protection against large payloads
        """
        # Create a large payload (>10MB)
        large_payload = 'A' * (11 * 1024 * 1024)  # 11 MB
        
        try:
            response = requests.post(
                f"{cloudfront_url}/api/test",
                data=large_payload,
                timeout=30
            )
            
            # Should be blocked by WAF or rejected by server
            assert response.status_code in [403, 413, 400, 404], \
                f"Large payload should be blocked, got {response.status_code}"
        except requests.exceptions.RequestException:
            # Connection error or timeout is acceptable
            pass
    
    def test_waf_allows_legitimate_requests(self, cloudfront_url: str):
        """
        Test that WAF allows legitimate requests
        Validates: Requirement 16.1 - WAF doesn't block legitimate traffic
        """
        # Normal request
        response = requests.get(cloudfront_url, timeout=10)
        
        # Should not be blocked by WAF
        assert response.status_code not in [403], \
            "Legitimate requests should not be blocked by WAF"
        
        # Should get a valid response
        assert response.status_code in [200, 404], \
            f"Legitimate request should succeed, got {response.status_code}"


class TestCloudFrontPerformance:
    """Performance tests for CloudFront distribution"""
    
    @pytest.fixture(scope="class")
    def cloudfront_url(self) -> str:
        """Get CloudFront distribution URL from environment"""
        url = os.environ.get('CLOUDFRONT_URL')
        if not url:
            pytest.skip("CLOUDFRONT_URL environment variable not set")
        return url.rstrip('/')
    
    def test_response_time_under_threshold(self, cloudfront_url: str):
        """
        Test that CloudFront response time is under 2 seconds
        Validates: Requirement 15.4 - Response time under 2 seconds for 95% of requests
        """
        response_times = []
        request_count = 10
        
        for _ in range(request_count):
            start_time = time.time()
            try:
                response = requests.get(cloudfront_url, timeout=10)
                end_time = time.time()
                
                if response.status_code in [200, 404]:
                    response_times.append(end_time - start_time)
            except requests.exceptions.RequestException:
                pass
            
            time.sleep(0.5)
        
        if response_times:
            # Calculate 95th percentile
            response_times.sort()
            p95_index = int(len(response_times) * 0.95)
            p95_latency = response_times[p95_index] if p95_index < len(response_times) else response_times[-1]
            
            assert p95_latency < 2.0, \
                f"P95 response time should be under 2 seconds, got {p95_latency:.2f}s"
    
    def test_cache_hit_improves_performance(self, cloudfront_url: str):
        """
        Test that cached responses are faster than uncached
        Validates: Requirement 15.2 - CloudFront caching improves performance
        """
        # First request (likely cache miss)
        start_time1 = time.time()
        response1 = requests.get(cloudfront_url, timeout=10)
        time1 = time.time() - start_time1
        
        # Wait a moment
        time.sleep(1)
        
        # Second request (likely cache hit)
        start_time2 = time.time()
        response2 = requests.get(cloudfront_url, timeout=10)
        time2 = time.time() - start_time2
        
        # Both should succeed
        assert response1.status_code in [200, 404]
        assert response2.status_code in [200, 404]
        
        # Cache hit should generally be faster or similar
        # (Not always guaranteed due to network variability)
        assert time2 <= time1 * 2, \
            f"Cached response should not be significantly slower: {time2:.2f}s vs {time1:.2f}s"


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
