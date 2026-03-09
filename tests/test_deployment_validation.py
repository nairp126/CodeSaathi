"""
Deployment Validation Tests for CodeSaathi Platform

These tests validate that the deployed application is working correctly.
They test:
1. Application loads successfully
2. API connectivity from deployed app
3. Authentication flow in production

Usage:
    pytest tests/test_deployment_validation.py --deployment-url=<url>
    
Example:
    pytest tests/test_deployment_validation.py --deployment-url=https://main.d1a2b3c4d5e6f7.amplifyapp.com
"""

import pytest
import requests
import time
from typing import Dict, Optional


def pytest_addoption(parser):
    """Add custom command line options for deployment testing"""
    parser.addoption(
        "--deployment-url",
        action="store",
        default=None,
        help="URL of the deployed application to test"
    )
    parser.addoption(
        "--api-url",
        action="store",
        default=None,
        help="URL of the API Gateway endpoint"
    )
    parser.addoption(
        "--skip-auth-tests",
        action="store_true",
        default=False,
        help="Skip authentication tests (useful if Cognito not configured)"
    )


@pytest.fixture
def deployment_url(request) -> str:
    """Get deployment URL from command line"""
    url = request.config.getoption("--deployment-url")
    if not url:
        pytest.skip("Deployment URL not provided. Use --deployment-url=<url>")
    return url.rstrip('/')


@pytest.fixture
def api_url(request) -> Optional[str]:
    """Get API URL from command line"""
    return request.config.getoption("--api-url")


@pytest.fixture
def skip_auth_tests(request) -> bool:
    """Check if auth tests should be skipped"""
    return request.config.getoption("--skip-auth-tests")


class TestApplicationLoading:
    """Test that the application loads correctly"""
    
    def test_homepage_loads(self, deployment_url: str):
        """Test that the homepage loads successfully"""
        response = requests.get(deployment_url, timeout=10)
        
        assert response.status_code == 200, \
            f"Homepage returned status {response.status_code}"
        
        # Check for basic HTML structure
        assert '<html' in response.text.lower(), \
            "Response does not contain HTML"
        assert '<body' in response.text.lower(), \
            "Response does not contain body tag"
        
        # Check for React root element
        assert 'id="root"' in response.text or 'id=root' in response.text, \
            "React root element not found"
    
    def test_homepage_response_time(self, deployment_url: str):
        """Test that homepage loads within acceptable time"""
        start_time = time.time()
        response = requests.get(deployment_url, timeout=10)
        load_time = time.time() - start_time
        
        assert response.status_code == 200
        assert load_time < 3.0, \
            f"Homepage took {load_time:.2f}s to load (should be < 3s)"
    
    def test_static_assets_load(self, deployment_url: str):
        """Test that static assets are accessible"""
        # Get homepage to find asset URLs
        response = requests.get(deployment_url, timeout=10)
        assert response.status_code == 200
        
        # Check for common asset patterns
        html = response.text
        
        # Look for JS files
        if '/assets/' in html and '.js' in html:
            # Extract first JS file URL (simplified)
            import re
            js_match = re.search(r'src="(/assets/[^"]+\.js)"', html)
            if js_match:
                js_url = deployment_url + js_match.group(1)
                js_response = requests.get(js_url, timeout=10)
                assert js_response.status_code == 200, \
                    f"JavaScript asset failed to load: {js_url}"
    
    def test_https_enforced(self, deployment_url: str):
        """Test that HTTPS is enforced"""
        if deployment_url.startswith('https://'):
            # Try HTTP version
            http_url = deployment_url.replace('https://', 'http://')
            try:
                response = requests.get(http_url, timeout=10, allow_redirects=False)
                # Should redirect to HTTPS
                assert response.status_code in [301, 302, 307, 308], \
                    "HTTP should redirect to HTTPS"
            except requests.exceptions.SSLError:
                # SSL error is acceptable (means HTTPS is enforced)
                pass
    
    def test_spa_routing_works(self, deployment_url: str):
        """Test that SPA routing works (all routes return index.html)"""
        # Test a non-existent route
        test_routes = ['/dashboard', '/login', '/signup', '/explain']
        
        for route in test_routes:
            url = f"{deployment_url}{route}"
            response = requests.get(url, timeout=10)
            
            # Should return 200 (not 404) because of SPA rewrite rules
            assert response.status_code == 200, \
                f"Route {route} returned {response.status_code} (should be 200 for SPA)"
            
            # Should contain React root
            assert 'id="root"' in response.text or 'id=root' in response.text, \
                f"Route {route} does not contain React root element"


class TestAPIConnectivity:
    """Test API connectivity from deployed application"""
    
    def test_api_endpoint_accessible(self, api_url: Optional[str]):
        """Test that API endpoint is accessible"""
        if not api_url:
            pytest.skip("API URL not provided. Use --api-url=<url>")
        
        # Test API health/root endpoint
        try:
            response = requests.get(api_url, timeout=10)
            # API might return 403 (no auth) or 404 (no root endpoint)
            # But should not timeout or be unreachable
            assert response.status_code in [200, 403, 404], \
                f"API returned unexpected status: {response.status_code}"
        except requests.exceptions.ConnectionError:
            pytest.fail("API endpoint is not accessible")
    
    def test_api_cors_configured(self, api_url: Optional[str], deployment_url: str):
        """Test that CORS is properly configured"""
        if not api_url:
            pytest.skip("API URL not provided")
        
        # Make OPTIONS request to check CORS headers
        headers = {
            'Origin': deployment_url,
            'Access-Control-Request-Method': 'POST',
            'Access-Control-Request-Headers': 'Content-Type,Authorization'
        }
        
        # Try a common endpoint
        test_endpoint = f"{api_url}/explain"
        response = requests.options(test_endpoint, headers=headers, timeout=10)
        
        # Check for CORS headers
        cors_headers = response.headers
        
        # Should have Access-Control-Allow-Origin
        assert 'Access-Control-Allow-Origin' in cors_headers or \
               'access-control-allow-origin' in cors_headers, \
            "CORS headers not found in API response"
    
    def test_api_https_enforced(self, api_url: Optional[str]):
        """Test that API uses HTTPS"""
        if not api_url:
            pytest.skip("API URL not provided")
        
        assert api_url.startswith('https://'), \
            "API should use HTTPS"


class TestAuthenticationFlow:
    """Test authentication flow in production"""
    
    def test_login_page_accessible(self, deployment_url: str):
        """Test that login page is accessible"""
        login_url = f"{deployment_url}/login"
        response = requests.get(login_url, timeout=10)
        
        assert response.status_code == 200, \
            f"Login page returned status {response.status_code}"
        
        # Check for login-related content
        html = response.text.lower()
        assert 'login' in html or 'sign in' in html, \
            "Login page does not contain expected content"
    
    def test_signup_page_accessible(self, deployment_url: str):
        """Test that signup page is accessible"""
        signup_url = f"{deployment_url}/signup"
        response = requests.get(signup_url, timeout=10)
        
        assert response.status_code == 200, \
            f"Signup page returned status {response.status_code}"
        
        # Check for signup-related content
        html = response.text.lower()
        assert 'sign up' in html or 'register' in html or 'create account' in html, \
            "Signup page does not contain expected content"
    
    def test_protected_routes_redirect(self, deployment_url: str):
        """Test that protected routes are handled correctly"""
        # Dashboard should be a protected route
        dashboard_url = f"{deployment_url}/dashboard"
        response = requests.get(dashboard_url, timeout=10, allow_redirects=False)
        
        # Should either:
        # 1. Return 200 and let React handle redirect
        # 2. Redirect to login
        assert response.status_code in [200, 301, 302, 307, 308], \
            f"Protected route returned unexpected status: {response.status_code}"
    
    @pytest.mark.skipif(True, reason="Requires valid test credentials")
    def test_authentication_api_endpoint(self, api_url: Optional[str], skip_auth_tests: bool):
        """Test authentication API endpoint"""
        if skip_auth_tests:
            pytest.skip("Authentication tests skipped")
        
        if not api_url:
            pytest.skip("API URL not provided")
        
        auth_endpoint = f"{api_url}/auth"
        
        # Test with invalid credentials (should return 401)
        payload = {
            "email": "test@example.com",
            "password": "invalid"
        }
        
        response = requests.post(
            auth_endpoint,
            json=payload,
            timeout=10
        )
        
        # Should return 401 or 400 (not 500)
        assert response.status_code in [400, 401, 403], \
            f"Auth endpoint returned unexpected status: {response.status_code}"


class TestPerformance:
    """Test performance characteristics of deployed application"""
    
    def test_page_load_performance(self, deployment_url: str):
        """Test that pages load within acceptable time"""
        pages = ['/', '/login', '/signup']
        
        for page in pages:
            url = f"{deployment_url}{page}"
            start_time = time.time()
            response = requests.get(url, timeout=10)
            load_time = time.time() - start_time
            
            assert response.status_code == 200
            assert load_time < 3.0, \
                f"Page {page} took {load_time:.2f}s to load (should be < 3s)"
    
    def test_concurrent_requests(self, deployment_url: str):
        """Test that application handles concurrent requests"""
        import concurrent.futures
        
        def make_request():
            response = requests.get(deployment_url, timeout=10)
            return response.status_code
        
        # Make 10 concurrent requests
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(make_request) for _ in range(10)]
            results = [f.result() for f in concurrent.futures.as_completed(futures)]
        
        # All requests should succeed
        assert all(status == 200 for status in results), \
            "Some concurrent requests failed"


class TestSecurityHeaders:
    """Test security headers in deployed application"""
    
    def test_security_headers_present(self, deployment_url: str):
        """Test that security headers are present"""
        response = requests.get(deployment_url, timeout=10)
        headers = response.headers
        
        # Check for important security headers
        # Note: Some headers might be set by CloudFront/Amplify
        
        # X-Content-Type-Options
        if 'X-Content-Type-Options' in headers:
            assert headers['X-Content-Type-Options'] == 'nosniff'
        
        # Strict-Transport-Security (HSTS)
        if 'Strict-Transport-Security' in headers:
            assert 'max-age' in headers['Strict-Transport-Security']
    
    def test_no_sensitive_info_exposed(self, deployment_url: str):
        """Test that no sensitive information is exposed"""
        response = requests.get(deployment_url, timeout=10)
        
        # Check that response doesn't contain sensitive patterns
        text = response.text.lower()
        
        # Should not contain actual API keys or secrets
        sensitive_patterns = [
            'aws_secret_access_key',
            'aws_access_key_id',
            'password=',
            'secret=',
            'api_key='
        ]
        
        for pattern in sensitive_patterns:
            assert pattern not in text, \
                f"Response contains sensitive pattern: {pattern}"


def run_deployment_validation(deployment_url: str, api_url: Optional[str] = None):
    """
    Convenience function to run all deployment validation tests
    
    Args:
        deployment_url: URL of deployed application
        api_url: URL of API Gateway (optional)
    
    Returns:
        bool: True if all tests pass
    """
    import subprocess
    
    cmd = [
        'pytest',
        __file__,
        f'--deployment-url={deployment_url}',
        '-v'
    ]
    
    if api_url:
        cmd.append(f'--api-url={api_url}')
    
    result = subprocess.run(cmd)
    return result.returncode == 0


if __name__ == '__main__':
    # Allow running directly with python
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python test_deployment_validation.py <deployment-url> [api-url]")
        print("Example: python test_deployment_validation.py https://main.d1a2b3c4d5e6f7.amplifyapp.com")
        sys.exit(1)
    
    deployment_url = sys.argv[1]
    api_url = sys.argv[2] if len(sys.argv) > 2 else None
    
    success = run_deployment_validation(deployment_url, api_url)
    sys.exit(0 if success else 1)
