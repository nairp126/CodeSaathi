# AWS Amplify Deployment Guide

This guide provides step-by-step instructions for deploying the CodeSaathi frontend to AWS Amplify.

## Prerequisites

- AWS Account with appropriate permissions
- GitHub repository with the CodeSaathi codebase
- AWS CLI configured (optional, for advanced configuration)
- Backend API deployed and accessible

## Task 15.1: Set up AWS Amplify Hosting

### Step 1: Connect GitHub Repository to Amplify

1. **Navigate to AWS Amplify Console**
   - Open the AWS Management Console
   - Search for "Amplify" in the services search bar
   - Click on "AWS Amplify"

2. **Create New App**
   - Click "New app" → "Host web app"
   - Select "GitHub" as the repository service
   - Click "Continue"

3. **Authorize GitHub Access**
   - If prompted, authorize AWS Amplify to access your GitHub account
   - Select the organization/account where your repository is located
   - Select the CodeSaathi repository
   - Select the branch to deploy (typically `main` or `master`)
   - Click "Next"

### Step 2: Configure Build Settings

1. **App Name**
   - Enter app name: `codesaathi-platform`
   - Environment: `dev` (or `prod` for production)

2. **Build Settings Detection**
   - Amplify should auto-detect the `amplify.yml` file in the `frontend` directory
   - If not detected, manually specify:
     - Build command: `npm run build`
     - Base directory: `frontend`
     - Output directory: `dist`

3. **Advanced Settings**
   - Click "Advanced settings" to expand
   - Monorepo configuration:
     - Root directory: `frontend`
   - Build image: `Amazon Linux:2023` (default)

### Step 3: Set Up Environment Variables

Add the following environment variables in the Amplify console:

```
VITE_API_BASE_URL=<Your API Gateway URL>
VITE_API_GATEWAY_URL=<Your API Gateway URL>
VITE_COGNITO_USER_POOL_ID=<Your Cognito User Pool ID>
VITE_COGNITO_CLIENT_ID=<Your Cognito Client ID>
VITE_COGNITO_REGION=ap-south-1
VITE_ENABLE_GOOGLE_AUTH=true
VITE_ENABLE_GUEST_MODE=true
```

**To get these values:**

1. **API Gateway URL**: From CloudFormation stack outputs
   ```bash
   aws cloudformation describe-stacks --stack-name codesaathi-platform-dev --query "Stacks[0].Outputs[?OutputKey=='ApiGatewayUrl'].OutputValue" --output text
   ```

2. **Cognito User Pool ID**: From CloudFormation stack outputs
   ```bash
   aws cloudformation describe-stacks --stack-name codesaathi-platform-dev --query "Stacks[0].Outputs[?OutputKey=='UserPoolId'].OutputValue" --output text
   ```

3. **Cognito Client ID**: From CloudFormation stack outputs
   ```bash
   aws cloudformation describe-stacks --stack-name codesaathi-platform-dev --query "Stacks[0].Outputs[?OutputKey=='UserPoolClientId'].OutputValue" --output text
   ```

**In Amplify Console:**
- Go to "App settings" → "Environment variables"
- Click "Manage variables"
- Add each variable with its value
- Click "Save"

### Step 4: Configure Custom Domain (Optional)

If you have a custom domain:

1. **Add Custom Domain**
   - Go to "App settings" → "Domain management"
   - Click "Add domain"
   - Enter your domain name (e.g., `codesaathi.com`)
   - Follow the DNS configuration instructions
   - Wait for SSL certificate provisioning (can take up to 24 hours)

2. **Configure Subdomains**
   - Add subdomain mappings:
     - `www.codesaathi.com` → main branch
     - `dev.codesaathi.com` → dev branch (if applicable)

### Step 5: Review and Deploy

1. **Review Configuration**
   - Verify all settings are correct
   - Check environment variables
   - Confirm build settings

2. **Save and Deploy**
   - Click "Save and deploy"
   - Amplify will start the build process
   - Monitor the build logs in real-time

3. **Build Process**
   - Provision: Sets up build environment
   - Build: Runs `npm ci` and `npm run build`
   - Deploy: Uploads artifacts to Amplify hosting
   - Verify: Checks deployment health

### Step 6: Verify Deployment

1. **Access the Application**
   - Once deployment completes, click on the provided URL
   - Format: `https://<branch>.<app-id>.amplifyapp.com`
   - Example: `https://main.d1a2b3c4d5e6f7.amplifyapp.com`

2. **Test Basic Functionality**
   - Verify the application loads
   - Check that the UI renders correctly
   - Test navigation between pages
   - Verify API connectivity (check browser console for errors)

### Troubleshooting

**Build Fails:**
- Check build logs in Amplify console
- Verify `amplify.yml` configuration
- Ensure all dependencies are in `package.json`
- Check Node.js version compatibility

**Environment Variables Not Working:**
- Verify variable names start with `VITE_`
- Redeploy after adding/changing variables
- Check browser console for undefined variables

**API Connection Issues:**
- Verify API Gateway URL is correct
- Check CORS configuration on API Gateway
- Ensure Cognito configuration matches backend

**Custom Domain Issues:**
- Verify DNS records are correctly configured
- Wait for SSL certificate provisioning
- Check domain ownership verification

## Post-Deployment Configuration

### Enable Automatic Deployments

Amplify automatically deploys on git push to the connected branch. To configure:

1. Go to "App settings" → "Build settings"
2. Ensure "Automatically deploy all branches" is enabled (or configure specific branches)
3. Configure branch patterns if needed

### Set Up Branch Deployments

For preview environments:

1. Go to "App settings" → "Branch deployments"
2. Enable "Preview" for pull requests
3. Configure branch auto-detection or manual branch selection

### Configure Redirects and Rewrites

For React Router to work correctly:

1. Go to "App settings" → "Rewrites and redirects"
2. Add the following rule:
   - Source: `</^[^.]+$|\.(?!(css|gif|ico|jpg|js|png|txt|svg|woff|woff2|ttf|map|json)$)([^.]+$)/>`
   - Target: `/index.html`
   - Type: `200 (Rewrite)`

This ensures all routes are handled by React Router.

### Enable Access Logs

1. Go to "App settings" → "Monitoring"
2. Enable "Access logs"
3. Configure CloudWatch log group

## Security Best Practices

1. **Environment Variables**
   - Never commit sensitive values to git
   - Use Amplify environment variables for all configuration
   - Rotate credentials regularly

2. **Access Control**
   - Configure IAM roles with least privilege
   - Use branch-based access controls
   - Enable MFA for AWS account

3. **HTTPS**
   - Amplify automatically provides SSL/TLS
   - Enforce HTTPS redirects
   - Use custom domain with valid SSL certificate

## Cost Optimization

1. **Build Minutes**
   - Amplify provides 1000 build minutes/month in free tier
   - Optimize build time by caching dependencies
   - Use efficient build commands

2. **Data Transfer**
   - First 15 GB/month is free
   - Use CloudFront caching effectively
   - Optimize asset sizes

3. **Storage**
   - First 5 GB is free
   - Clean up old deployments
   - Use lifecycle policies

## Monitoring and Maintenance

1. **Build Notifications**
   - Configure SNS notifications for build status
   - Set up email alerts for failed builds

2. **Performance Monitoring**
   - Use Amplify's built-in analytics
   - Monitor page load times
   - Track user engagement

3. **Regular Updates**
   - Keep dependencies updated
   - Monitor security advisories
   - Test deployments in preview environments

## Next Steps

After completing Task 15.1, proceed to:
- Task 15.2: Configure Amplify CI/CD pipeline
- Task 15.3: Write deployment validation tests

## Additional Resources

- [AWS Amplify Documentation](https://docs.aws.amazon.com/amplify/)
- [Amplify Hosting Guide](https://docs.aws.amazon.com/amplify/latest/userguide/welcome.html)
- [Vite Deployment Guide](https://vitejs.dev/guide/static-deploy.html)
