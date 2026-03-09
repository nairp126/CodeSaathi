# AWS Amplify Deployment Checklist

Use this checklist to ensure all steps are completed for a successful deployment.

## Pre-Deployment Checklist

### Backend Prerequisites
- [ ] Backend API is deployed and accessible
- [ ] CloudFormation stack is successfully created
- [ ] API Gateway endpoints are working
- [ ] Cognito User Pool is configured
- [ ] Lambda functions are deployed and tested
- [ ] DynamoDB tables are created
- [ ] ElastiCache cluster is running

### Frontend Prerequisites
- [ ] Frontend code is committed to GitHub
- [ ] All tests pass locally (`npm test`)
- [ ] Build succeeds locally (`npm run build`)
- [ ] Environment variables are documented
- [ ] Dependencies are up to date
- [ ] No console errors in development mode

## Task 15.1: Set Up AWS Amplify Hosting

### Step 1: Extract Configuration Values
- [ ] Run `get_amplify_env_vars.bat` or `get_amplify_env_vars.sh`
- [ ] Verify API Gateway URL is retrieved
- [ ] Verify Cognito User Pool ID is retrieved
- [ ] Verify Cognito Client ID is retrieved
- [ ] Verify AWS Region is correct
- [ ] Save output file for reference

### Step 2: Create Amplify App
- [ ] Navigate to AWS Amplify Console
- [ ] Click "New app" → "Host web app"
- [ ] Select GitHub as repository service
- [ ] Authorize GitHub access
- [ ] Select CodeSaathi repository
- [ ] Select branch to deploy (main/dev)

### Step 3: Configure Build Settings
- [ ] Set app name: `codesaathi-platform`
- [ ] Set environment: `dev` or `prod`
- [ ] Verify `amplify.yml` is detected
- [ ] Set root directory: `frontend`
- [ ] Verify build command: `npm run build`
- [ ] Verify output directory: `dist`
- [ ] Select build image: Amazon Linux:2023

### Step 4: Add Environment Variables
- [ ] Navigate to App settings → Environment variables
- [ ] Add `VITE_API_BASE_URL`
- [ ] Add `VITE_API_GATEWAY_URL`
- [ ] Add `VITE_COGNITO_USER_POOL_ID`
- [ ] Add `VITE_COGNITO_CLIENT_ID`
- [ ] Add `VITE_COGNITO_REGION`
- [ ] Add `VITE_ENABLE_GOOGLE_AUTH=true`
- [ ] Add `VITE_ENABLE_GUEST_MODE=true`
- [ ] Save environment variables

### Step 5: Initial Deployment
- [ ] Click "Save and deploy"
- [ ] Monitor build logs
- [ ] Wait for "Provision" phase to complete
- [ ] Wait for "Build" phase to complete
- [ ] Wait for "Deploy" phase to complete
- [ ] Wait for "Verify" phase to complete
- [ ] Note the deployment URL

### Step 6: Configure Redirects
- [ ] Navigate to App settings → Rewrites and redirects
- [ ] Click "Add rule"
- [ ] Set source: `</^[^.]+$|\.(?!(css|gif|ico|jpg|js|png|txt|svg|woff|woff2|ttf|map|json)$)([^.]+$)/>`
- [ ] Set target: `/index.html`
- [ ] Set type: `200 (Rewrite)`
- [ ] Save redirect rule

### Step 7: Custom Domain (Optional)
- [ ] Navigate to App settings → Domain management
- [ ] Click "Add domain"
- [ ] Enter domain name
- [ ] Configure DNS records
- [ ] Wait for SSL certificate provisioning
- [ ] Verify domain is accessible

### Step 8: Verify Deployment
- [ ] Access deployment URL
- [ ] Verify homepage loads
- [ ] Check browser console for errors
- [ ] Test navigation between pages
- [ ] Verify API connectivity
- [ ] Test authentication flow
- [ ] Check responsive design on mobile

## Task 15.2: Configure Amplify CI/CD Pipeline

### Automatic Deployments
- [ ] Navigate to App settings → Build settings
- [ ] Verify "Automatically deploy all branches" is enabled
- [ ] Configure branch patterns if needed
- [ ] Test automatic deployment with a commit

### Branch Deployments
- [ ] Navigate to App settings → Branch deployments
- [ ] Enable "Preview" for pull requests
- [ ] Configure branch auto-detection
- [ ] Test PR preview deployment

### Build Notifications
- [ ] Navigate to App settings → Notifications
- [ ] Configure email notifications
- [ ] Add SNS topic for build status
- [ ] Test notification delivery

### Build Settings Optimization
- [ ] Review build time
- [ ] Verify caching is enabled
- [ ] Check dependency installation time
- [ ] Optimize if build time > 5 minutes

## Task 15.3: Write Deployment Validation Tests

### Manual Testing
- [ ] Application loads successfully
- [ ] All pages are accessible
- [ ] API calls work correctly
- [ ] Authentication flow works
- [ ] Code explanation feature works
- [ ] Debug assistant feature works
- [ ] Hinglish query feature works
- [ ] Language switching works
- [ ] Dark mode toggle works

### Automated Testing
- [ ] Create deployment validation test script
- [ ] Test homepage accessibility
- [ ] Test API endpoint connectivity
- [ ] Test authentication endpoints
- [ ] Test error handling
- [ ] Run tests against deployed URL
- [ ] Document test results

## Post-Deployment Checklist

### Monitoring Setup
- [ ] Enable Amplify access logs
- [ ] Configure CloudWatch dashboard
- [ ] Set up performance monitoring
- [ ] Configure error tracking
- [ ] Set up user analytics

### Security Configuration
- [ ] Verify HTTPS is enforced
- [ ] Check security headers
- [ ] Review IAM permissions
- [ ] Verify environment variables are secure
- [ ] Enable MFA for AWS account

### Performance Optimization
- [ ] Check page load times
- [ ] Verify asset caching
- [ ] Test from different regions
- [ ] Optimize bundle size if needed
- [ ] Enable compression

### Documentation
- [ ] Document deployment URL
- [ ] Update README with deployment info
- [ ] Document environment variables
- [ ] Create runbook for common issues
- [ ] Share access with team members

## Rollback Plan

### If Deployment Fails
- [ ] Check build logs for errors
- [ ] Verify environment variables
- [ ] Test build locally
- [ ] Fix issues and redeploy
- [ ] Document the issue

### If Application Doesn't Work
- [ ] Check browser console errors
- [ ] Verify API connectivity
- [ ] Check Cognito configuration
- [ ] Review CloudWatch logs
- [ ] Rollback to previous deployment if needed

### Rollback Steps
1. Navigate to Amplify Console
2. Go to app → Deployments
3. Find last working deployment
4. Click "Redeploy this version"
5. Monitor rollback progress
6. Verify application works

## Success Criteria

Deployment is successful when:
- [ ] Application is accessible via public URL
- [ ] All pages load without errors
- [ ] API calls work correctly
- [ ] Authentication flow is functional
- [ ] All core features work as expected
- [ ] No console errors in browser
- [ ] Performance is acceptable (<2s load time)
- [ ] Automatic deployments work
- [ ] Monitoring is configured
- [ ] Team has access to deployment

## Next Steps

After successful deployment:
1. Update project documentation with deployment URL
2. Configure custom domain (if not done)
3. Set up monitoring and alerts
4. Plan for production deployment
5. Document lessons learned

## Support Resources

- AWS Amplify Documentation: https://docs.aws.amazon.com/amplify/
- Troubleshooting Guide: See `AMPLIFY_DEPLOYMENT_GUIDE.md`
- Team Contact: [Add team contact information]
- AWS Support: [Add AWS support details]
