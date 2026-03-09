# AWS Amplify Deployment - Quick Reference

This directory contains scripts and configuration for deploying the CodeSaathi frontend to AWS Amplify.

## Files

- `amplify.yml` - Build configuration for Amplify (located in `frontend/` directory)
- `AMPLIFY_DEPLOYMENT_GUIDE.md` - Comprehensive deployment guide
- `get_amplify_env_vars.bat` - Windows script to extract environment variables
- `get_amplify_env_vars.sh` - Linux/Mac script to extract environment variables

## Quick Start

### 1. Extract Environment Variables

**Windows:**
```cmd
cd infrastructure
get_amplify_env_vars.bat codesaathi-platform-dev dev
```

**Linux/Mac:**
```bash
cd infrastructure
chmod +x get_amplify_env_vars.sh
./get_amplify_env_vars.sh codesaathi-platform-dev dev
```

This will:
- Fetch all required values from CloudFormation
- Display them in the console
- Save them to `amplify_env_vars_dev.txt`
- Create a local `.env.dev` file in the frontend directory

### 2. Set Up Amplify Hosting

1. Go to [AWS Amplify Console](https://console.aws.amazon.com/amplify/)
2. Click "New app" → "Host web app"
3. Connect your GitHub repository
4. Configure build settings:
   - Root directory: `frontend`
   - Build command: `npm run build`
   - Output directory: `dist`
5. Add environment variables from the generated file
6. Deploy!

### 3. Configure Redirects

After deployment, add this redirect rule in Amplify Console:
- Source: `</^[^.]+$|\.(?!(css|gif|ico|jpg|js|png|txt|svg|woff|woff2|ttf|map|json)$)([^.]+$)/>`
- Target: `/index.html`
- Type: `200 (Rewrite)`

## Environment Variables Required

```
VITE_API_BASE_URL=<API Gateway URL>
VITE_API_GATEWAY_URL=<API Gateway URL>
VITE_COGNITO_USER_POOL_ID=<Cognito User Pool ID>
VITE_COGNITO_CLIENT_ID=<Cognito Client ID>
VITE_COGNITO_REGION=ap-south-1
VITE_ENABLE_GOOGLE_AUTH=true
VITE_ENABLE_GUEST_MODE=true
```

## Deployment URL

After deployment, your app will be available at:
```
https://<branch>.<app-id>.amplifyapp.com
```

Example: `https://main.d1a2b3c4d5e6f7.amplifyapp.com`

## Automatic Deployments

Amplify automatically deploys when you push to the connected branch:
- Push to `main` → Deploys to production
- Create PR → Creates preview environment
- Push to `dev` → Deploys to dev environment (if configured)

## Troubleshooting

### Build Fails
- Check build logs in Amplify console
- Verify `amplify.yml` is in the `frontend` directory
- Ensure all environment variables are set

### API Connection Issues
- Verify API Gateway URL is correct
- Check CORS configuration on API Gateway
- Ensure Cognito IDs match backend deployment

### Blank Page After Deployment
- Check browser console for errors
- Verify redirect rules are configured
- Ensure environment variables are set correctly

## Manual Deployment Test

To test the build locally before deploying:

```bash
cd frontend

# Set environment variables
export VITE_API_BASE_URL=<your-api-url>
export VITE_COGNITO_USER_POOL_ID=<your-pool-id>
export VITE_COGNITO_CLIENT_ID=<your-client-id>
export VITE_COGNITO_REGION=ap-south-1

# Build
npm run build

# Preview
npm run preview
```

## Cost Estimate

AWS Amplify Free Tier:
- 1000 build minutes/month
- 15 GB data transfer/month
- 5 GB storage

Typical usage for CodeSaathi:
- ~5 minutes per build
- ~200 builds/month = 1000 minutes (within free tier)
- ~2 GB data transfer/month (within free tier)

## Support

For detailed instructions, see `AMPLIFY_DEPLOYMENT_GUIDE.md`

For issues, check:
1. Build logs in Amplify console
2. CloudWatch logs for Lambda functions
3. Browser console for frontend errors
