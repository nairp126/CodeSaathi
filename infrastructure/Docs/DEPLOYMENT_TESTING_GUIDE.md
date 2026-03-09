# Deployment Testing Guide

This guide explains how to test your AWS Amplify deployment to ensure everything is working correctly.

## Overview

The deployment validation tests verify:
1. Application loads correctly
2. API connectivity works
3. Authentication flow is functional
4. Performance meets requirements
5. Security headers are configured

## Quick Start

### Automated Testing

**Windows:**
```cmd
cd infrastructure/script
validate_deployment.bat https://your-app-url.amplifyapp.com
```

**Linux/Mac:**
```bash
cd infrastructure/script
chmod +x validate_deployment.sh
./validate_deployment.sh https://your-app-url.amplifyapp.com
```

### With API URL

If you want to test API connectivity:

**Windows:**
```cmd
validate_deployment.bat https://your-app-url.amplifyapp.com https://your-api-url.execute-api.region.amazonaws.com/prod
```

**Linux/Mac:**
```bash
./validate_deployment.sh https://your-app-url.amplifyapp.com https://your-api-url.execute-api.region.amazonaws.com/prod
```

## Manual Testing Checklist

### 1. Application Loading

- [ ] Homepage loads without errors
- [ ] Page loads in < 3 seconds
- [ ] No console errors in browser
- [ ] React app initializes correctly

**How to test:**
1. Open deployment URL in browser
2. Open browser DevTools (F12)
3. Check Console tab for errors
4. Check Network tab for failed requests

### 2. Navigation and Routing

- [ ] All pages are accessible
- [ ] Navigation between pages works
- [ ] Direct URL access works (e.g., /dashboard)
- [ ] 404 pages don't appear for valid routes

**How to test:**
1. Click through all navigation links
2. Try accessing URLs directly:
   - /login
   - /signup
   - /dashboard
   - /explain
   - /debug
   - /query
3. Verify each page loads correctly

### 3. Static Assets

- [ ] JavaScript files load
- [ ] CSS files load
- [ ] Images load
- [ ] Fonts load (if any)
- [ ] Monaco Editor loads

**How to test:**
1. Open Network tab in DevTools
2. Reload page
3. Check that all assets return 200 status
4. Verify no 404 errors

### 4. API Connectivity

- [ ] API endpoints are reachable
- [ ] CORS is configured correctly
- [ ] API returns expected responses
- [ ] Error handling works

**How to test:**
1. Open Network tab in DevTools
2. Try using a feature (e.g., code explanation)
3. Check API requests in Network tab
4. Verify responses are correct

### 5. Authentication

- [ ] Login page loads
- [ ] Signup page loads
- [ ] Password reset works
- [ ] Google OAuth works (if configured)
- [ ] Protected routes redirect to login
- [ ] Logout works

**How to test:**
1. Navigate to /login
2. Try logging in with test credentials
3. Check that authentication flow works
4. Try accessing protected routes without auth
5. Verify redirect to login

### 6. Core Features

- [ ] Code Explainer works
- [ ] Debug Assistant works
- [ ] Hinglish Query works
- [ ] Language switching works
- [ ] Dark mode toggle works

**How to test:**
1. Test each feature with sample input
2. Verify responses are correct
3. Check that UI updates properly
4. Test error handling

### 7. Performance

- [ ] Initial page load < 3 seconds
- [ ] Navigation is smooth
- [ ] No lag when typing
- [ ] API responses < 2 seconds
- [ ] No memory leaks

**How to test:**
1. Use Lighthouse in Chrome DevTools
2. Run performance audit
3. Check metrics:
   - First Contentful Paint < 1.5s
   - Time to Interactive < 3s
   - Largest Contentful Paint < 2.5s

### 8. Mobile Responsiveness

- [ ] Works on mobile devices
- [ ] Layout adapts to screen size
- [ ] Touch interactions work
- [ ] No horizontal scrolling

**How to test:**
1. Open DevTools
2. Toggle device toolbar (Ctrl+Shift+M)
3. Test different screen sizes
4. Test on actual mobile device

### 9. Security

- [ ] HTTPS is enforced
- [ ] HTTP redirects to HTTPS
- [ ] Security headers present
- [ ] No sensitive data in console
- [ ] No API keys exposed

**How to test:**
1. Try accessing via HTTP
2. Check response headers in Network tab
3. Search page source for sensitive patterns
4. Check console for warnings

### 10. Error Handling

- [ ] Network errors show user-friendly messages
- [ ] API errors are handled gracefully
- [ ] Invalid input is validated
- [ ] Loading states are shown

**How to test:**
1. Disconnect network and try using app
2. Submit invalid form data
3. Try accessing non-existent routes
4. Check error messages are helpful

## Automated Test Suites

### Running All Tests

```bash
# From infrastructure directory
pytest ../tests/test_deployment_validation.py \
    --deployment-url=https://your-app.amplifyapp.com \
    --api-url=https://your-api.execute-api.region.amazonaws.com/prod \
    -v
```

### Running Specific Test Classes

**Application Loading Tests:**
```bash
pytest ../tests/test_deployment_validation.py::TestApplicationLoading -v
```

**API Connectivity Tests:**
```bash
pytest ../tests/test_deployment_validation.py::TestAPIConnectivity -v
```

**Authentication Tests:**
```bash
pytest ../tests/test_deployment_validation.py::TestAuthenticationFlow -v
```

**Performance Tests:**
```bash
pytest ../tests/test_deployment_validation.py::TestPerformance -v
```

**Security Tests:**
```bash
pytest ../tests/test_deployment_validation.py::TestSecurityHeaders -v
```

### Skipping Authentication Tests

If Cognito is not configured yet:

```bash
pytest ../tests/test_deployment_validation.py \
    --deployment-url=https://your-app.amplifyapp.com \
    --skip-auth-tests \
    -v
```

## Test Results Interpretation

### All Tests Pass ✅

Your deployment is working correctly! You can proceed with:
- Sharing the URL with stakeholders
- Running user acceptance testing
- Deploying to production

### Some Tests Fail ❌

Common issues and solutions:

**Homepage doesn't load:**
- Check Amplify build logs
- Verify build completed successfully
- Check environment variables

**Static assets fail to load:**
- Verify build output directory is correct
- Check that files are in dist/ folder
- Review Amplify build artifacts

**API connectivity fails:**
- Verify API Gateway URL is correct
- Check CORS configuration
- Ensure API is deployed

**Authentication fails:**
- Verify Cognito configuration
- Check User Pool ID and Client ID
- Ensure environment variables are set

**Performance issues:**
- Check CloudFront caching
- Optimize bundle size
- Enable compression

## Performance Benchmarks

Target metrics for CodeSaathi:

| Metric | Target | Acceptable |
|--------|--------|------------|
| Initial Load | < 2s | < 3s |
| Time to Interactive | < 2s | < 3s |
| API Response | < 1s | < 2s |
| Navigation | < 500ms | < 1s |

## Continuous Monitoring

### Set Up Monitoring

1. **Enable Amplify Analytics**
   - Go to Amplify Console
   - Enable Analytics
   - View user metrics

2. **CloudWatch Dashboards**
   - Create dashboard for key metrics
   - Monitor error rates
   - Track performance

3. **Real User Monitoring**
   - Use CloudWatch RUM
   - Track actual user experience
   - Identify issues proactively

### Alerts

Set up alerts for:
- Error rate > 5%
- Page load time > 3s
- API response time > 2s
- Build failures

## Troubleshooting

### Application Shows Blank Page

**Possible causes:**
1. JavaScript errors
2. Environment variables missing
3. Build artifacts incorrect

**Solutions:**
1. Check browser console for errors
2. Verify environment variables in Amplify
3. Check build logs
4. Rebuild and redeploy

### API Calls Fail with CORS Error

**Possible causes:**
1. CORS not configured on API Gateway
2. Wrong API URL
3. Missing headers

**Solutions:**
1. Configure CORS in API Gateway
2. Verify API URL in environment variables
3. Check request headers

### Authentication Doesn't Work

**Possible causes:**
1. Cognito not configured
2. Wrong User Pool ID or Client ID
3. Redirect URLs not configured

**Solutions:**
1. Verify Cognito configuration
2. Check environment variables
3. Configure callback URLs in Cognito

### Slow Performance

**Possible causes:**
1. Large bundle size
2. No caching
3. Unoptimized images

**Solutions:**
1. Analyze bundle with webpack-bundle-analyzer
2. Enable CloudFront caching
3. Optimize and compress images
4. Use code splitting

## Best Practices

1. **Test After Every Deployment**
   - Run automated tests
   - Do manual smoke testing
   - Check key user flows

2. **Monitor Continuously**
   - Set up alerts
   - Review metrics regularly
   - Track user feedback

3. **Document Issues**
   - Keep a log of issues found
   - Document solutions
   - Share with team

4. **Automate Testing**
   - Add tests to CI/CD pipeline
   - Run tests on every PR
   - Block deployment if tests fail

5. **Test in Multiple Environments**
   - Test in dev before prod
   - Use preview environments
   - Test on different devices/browsers

## Additional Resources

- [AWS Amplify Testing Guide](https://docs.aws.amazon.com/amplify/latest/userguide/testing.html)
- [Lighthouse Performance Testing](https://developers.google.com/web/tools/lighthouse)
- [Chrome DevTools](https://developer.chrome.com/docs/devtools/)
- [pytest Documentation](https://docs.pytest.org/)

## Support

If you encounter issues:
1. Check this guide for solutions
2. Review Amplify build logs
3. Check CloudWatch logs
4. Contact team lead or AWS support
