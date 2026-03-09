# AWS Amplify CI/CD Pipeline Configuration Guide

This guide covers the configuration of continuous integration and continuous deployment (CI/CD) for the CodeSaathi platform using AWS Amplify.

## Overview

AWS Amplify provides built-in CI/CD capabilities that automatically build and deploy your application when code is pushed to your repository. This guide will help you configure:

1. Automatic deployments on git push
2. Build and test stages
3. Preview environments for pull requests
4. Branch-based deployments
5. Build notifications

## Prerequisites

- AWS Amplify app created and connected to GitHub repository
- Backend API deployed and accessible
- Environment variables configured in Amplify

## Automatic Deployments Configuration

### Enable Automatic Deployments

1. **Navigate to Build Settings**
   - Open AWS Amplify Console
   - Select your app
   - Go to "App settings" → "Build settings"

2. **Configure Automatic Deployments**
   - Ensure "Automatically deploy all branches" is enabled
   - Or configure specific branches to deploy

3. **Branch Configuration**
   - Main branch: Production deployment
   - Dev branch: Development deployment
   - Feature branches: Optional preview deployments

### Build Configuration

The `amplify.yml` file in the `frontend` directory defines the build process:

```yaml
version: 1
frontend:
  phases:
    preBuild:
      commands:
        - npm ci
    build:
      commands:
        - npm run build
  artifacts:
    baseDirectory: dist
    files:
      - '**/*'
  cache:
    paths:
      - node_modules/**/*
```

### Customizing Build Commands

To add additional build steps, modify `amplify.yml`:

```yaml
version: 1
frontend:
  phases:
    preBuild:
      commands:
        - npm ci
        - echo "Installing dependencies..."
    build:
      commands:
        - echo "Running tests..."
        - npm run test
        - echo "Building application..."
        - npm run build
        - echo "Build complete!"
  artifacts:
    baseDirectory: dist
    files:
      - '**/*'
  cache:
    paths:
      - node_modules/**/*
```

## Build and Test Stages

### Adding Test Stage

To run tests before deployment:

1. **Update amplify.yml**
   ```yaml
   version: 1
   frontend:
     phases:
       preBuild:
         commands:
           - npm ci
       build:
         commands:
           - npm run test
           - npm run build
     artifacts:
       baseDirectory: dist
       files:
         - '**/*'
     cache:
       paths:
         - node_modules/**/*
   ```

2. **Configure Test Command**
   - Ensure `package.json` has test script
   - Use `npm run test` for unit tests
   - Tests must exit with code 0 for success

3. **Test Failure Handling**
   - If tests fail, build stops
   - Deployment is prevented
   - Notification is sent (if configured)

### Build Stages

Amplify build process has four stages:

1. **Provision**: Sets up build environment
2. **Build**: Runs commands from amplify.yml
3. **Deploy**: Uploads artifacts to hosting
4. **Verify**: Checks deployment health

### Monitoring Build Progress

- View real-time logs in Amplify Console
- Each stage shows detailed output
- Failed stages are highlighted
- Build duration is tracked

## Preview Environments for Pull Requests

### Enable PR Previews

1. **Navigate to Preview Settings**
   - Go to "App settings" → "Previews"
   - Click "Enable previews"

2. **Configure Preview Behavior**
   - Select "Automatically create previews for all pull requests"
   - Or manually select which PRs to preview

3. **Preview URL Format**
   ```
   https://pr-<number>.<app-id>.amplifyapp.com
   ```

### Preview Environment Features

- **Isolated Environment**: Each PR gets its own URL
- **Automatic Updates**: Rebuilds on new commits to PR
- **Easy Testing**: Share preview URL with team
- **Automatic Cleanup**: Deleted when PR is closed

### GitHub Integration

Amplify automatically:
- Comments on PRs with preview URL
- Updates status checks
- Shows build status in PR
- Provides direct link to preview

### Preview Environment Variables

Preview environments inherit environment variables from the main branch. To customize:

1. Go to "App settings" → "Environment variables"
2. Add preview-specific variables
3. Use branch-specific overrides if needed

## Branch-Based Deployments

### Configure Multiple Branches

1. **Add New Branch**
   - Go to "App settings" → "Branch deployments"
   - Click "Connect branch"
   - Select branch from dropdown
   - Configure branch-specific settings

2. **Branch Configuration**
   - **Main Branch**: Production environment
     - URL: `https://main.<app-id>.amplifyapp.com`
     - Environment: `prod`
   
   - **Dev Branch**: Development environment
     - URL: `https://dev.<app-id>.amplifyapp.com`
     - Environment: `dev`
   
   - **Feature Branches**: Optional preview
     - URL: `https://<branch>.<app-id>.amplifyapp.com`
     - Environment: `dev` or `staging`

### Branch-Specific Environment Variables

Configure different variables per branch:

1. **Navigate to Environment Variables**
   - Go to "App settings" → "Environment variables"
   - Click "Manage variables"

2. **Add Branch Overrides**
   - Click on variable name
   - Add branch-specific value
   - Example:
     ```
     VITE_API_BASE_URL
     - main: https://api.codesaathi.com
     - dev: https://api-dev.codesaathi.com
     ```

### Branch Deployment Strategy

**Recommended Strategy:**

```
main (production)
  ↑
  merge from dev
  ↑
dev (development)
  ↑
  merge from feature branches
  ↑
feature/* (preview environments)
```

**Workflow:**
1. Create feature branch from dev
2. Push commits → Amplify builds preview
3. Create PR to dev → Preview environment created
4. Merge to dev → Dev environment updated
5. Test in dev environment
6. Create PR to main → Production preview
7. Merge to main → Production deployment

## Build Notifications

### Configure Email Notifications

1. **Navigate to Notifications**
   - Go to "App settings" → "Notifications"
   - Click "Add notification"

2. **Email Notifications**
   - Select "Email"
   - Enter email addresses
   - Choose events:
     - Build started
     - Build succeeded
     - Build failed

### Configure SNS Notifications

1. **Create SNS Topic**
   ```bash
   aws sns create-topic --name codesaathi-amplify-builds
   ```

2. **Subscribe to Topic**
   ```bash
   aws sns subscribe \
     --topic-arn arn:aws:sns:region:account-id:codesaathi-amplify-builds \
     --protocol email \
     --notification-endpoint your-email@example.com
   ```

3. **Configure in Amplify**
   - Go to "App settings" → "Notifications"
   - Select "SNS"
   - Enter SNS topic ARN
   - Choose events to notify

### Slack Integration

1. **Create Slack Webhook**
   - Go to Slack App settings
   - Create incoming webhook
   - Copy webhook URL

2. **Configure Lambda for Notifications**
   - Create Lambda function to forward SNS to Slack
   - Subscribe Lambda to SNS topic
   - Lambda sends formatted message to Slack

### Notification Events

Available notification events:
- `BRANCH_DEPLOYMENT_STARTED`
- `BRANCH_DEPLOYMENT_SUCCEEDED`
- `BRANCH_DEPLOYMENT_FAILED`
- `PULL_REQUEST_CREATED`
- `PULL_REQUEST_UPDATED`
- `PULL_REQUEST_CLOSED`

## Build Performance Optimization

### Enable Caching

Caching is configured in `amplify.yml`:

```yaml
cache:
  paths:
    - node_modules/**/*
    - .npm/**/*
```

Benefits:
- Faster builds (skip dependency installation)
- Reduced build time by 50-70%
- Lower costs

### Optimize Dependencies

1. **Use npm ci Instead of npm install**
   ```yaml
   preBuild:
     commands:
       - npm ci  # Faster, more reliable
   ```

2. **Remove Unused Dependencies**
   ```bash
   npm prune --production
   ```

3. **Use Exact Versions**
   - Lock dependency versions in package-lock.json
   - Ensures consistent builds

### Parallel Builds

Amplify automatically parallelizes:
- Dependency installation
- Asset compilation
- File uploads

### Build Time Monitoring

Monitor build times:
1. Go to app → Deployments
2. View build duration for each deployment
3. Identify slow stages
4. Optimize accordingly

Target build times:
- Small apps: < 2 minutes
- Medium apps: 2-5 minutes
- Large apps: 5-10 minutes

## Advanced CI/CD Configuration

### Custom Build Image

To use a specific Node.js version:

```yaml
version: 1
frontend:
  phases:
    preBuild:
      commands:
        - nvm install 18
        - nvm use 18
        - npm ci
    build:
      commands:
        - npm run build
```

### Environment-Specific Builds

```yaml
version: 1
frontend:
  phases:
    preBuild:
      commands:
        - |
          if [ "$AWS_BRANCH" = "main" ]; then
            echo "Production build"
            export NODE_ENV=production
          else
            echo "Development build"
            export NODE_ENV=development
          fi
        - npm ci
    build:
      commands:
        - npm run build
```

### Post-Build Actions

```yaml
version: 1
frontend:
  phases:
    preBuild:
      commands:
        - npm ci
    build:
      commands:
        - npm run build
    postBuild:
      commands:
        - echo "Build completed successfully"
        - echo "Artifacts in dist/"
        - ls -la dist/
```

### Build Artifacts

Configure what gets deployed:

```yaml
artifacts:
  baseDirectory: dist
  files:
    - '**/*'
  exclude:
    - '**/*.map'  # Exclude source maps
    - '**/test/**'  # Exclude test files
```

## Deployment Strategies

### Blue-Green Deployment

Amplify uses blue-green deployment by default:
1. New version is built
2. New version is deployed to staging
3. Health check is performed
4. Traffic is switched to new version
5. Old version is kept for rollback

### Rollback Strategy

To rollback a deployment:

1. **Via Console**
   - Go to app → Deployments
   - Find previous successful deployment
   - Click "Redeploy this version"

2. **Via Git**
   ```bash
   git revert HEAD
   git push origin main
   ```

3. **Via AWS CLI**
   ```bash
   aws amplify start-deployment \
     --app-id <app-id> \
     --branch-name main \
     --job-id <previous-job-id>
   ```

### Deployment Approval

For production deployments, consider:
1. Manual approval step
2. Automated tests must pass
3. Code review required
4. Staging deployment first

## Monitoring and Logging

### Build Logs

Access build logs:
1. Go to app → Deployments
2. Click on deployment
3. View logs for each stage
4. Download logs if needed

### CloudWatch Integration

Amplify sends logs to CloudWatch:
- Log group: `/aws/amplify/<app-id>`
- Retention: 30 days (configurable)
- Query logs using CloudWatch Insights

### Metrics

Monitor these metrics:
- Build success rate
- Build duration
- Deployment frequency
- Time to deploy
- Rollback frequency

## Troubleshooting

### Build Fails

**Common Issues:**
1. **Dependency Installation Fails**
   - Check package.json syntax
   - Verify all dependencies are available
   - Clear cache and retry

2. **Tests Fail**
   - Review test logs
   - Fix failing tests
   - Ensure tests work locally

3. **Build Command Fails**
   - Check build logs
   - Verify build command in package.json
   - Test build locally

### Deployment Fails

**Common Issues:**
1. **Artifacts Not Found**
   - Verify baseDirectory in amplify.yml
   - Check build output location
   - Ensure files are generated

2. **Environment Variables Missing**
   - Verify all required variables are set
   - Check variable names (must start with VITE_)
   - Redeploy after adding variables

### Performance Issues

**Slow Builds:**
1. Enable caching
2. Optimize dependencies
3. Use npm ci instead of npm install
4. Remove unnecessary build steps

## Best Practices

1. **Version Control**
   - Keep amplify.yml in version control
   - Document all configuration changes
   - Use meaningful commit messages

2. **Testing**
   - Run tests before deployment
   - Use preview environments for testing
   - Automate testing where possible

3. **Monitoring**
   - Set up build notifications
   - Monitor build times
   - Track deployment frequency

4. **Security**
   - Never commit secrets to git
   - Use environment variables for configuration
   - Rotate credentials regularly

5. **Documentation**
   - Document deployment process
   - Keep runbooks updated
   - Share knowledge with team

## Next Steps

After configuring CI/CD:
1. Test automatic deployment with a commit
2. Create a PR to test preview environments
3. Configure notifications
4. Set up monitoring
5. Document the process for team

## Resources

- [AWS Amplify CI/CD Documentation](https://docs.aws.amazon.com/amplify/latest/userguide/build-settings.html)
- [Amplify Build Specification](https://docs.aws.amazon.com/amplify/latest/userguide/build-settings.html)
- [GitHub Integration](https://docs.aws.amazon.com/amplify/latest/userguide/setting-up-GitHub-access.html)
