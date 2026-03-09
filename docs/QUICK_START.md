# CodeSaathi Platform - Quick Start Guide

Get up and running in 5 minutes!

## Prerequisites Check

Before starting, ensure you have:
- [ ] Python 3.11 installed (required for AWS SAM CLI compatibility)
- [ ] AWS account created
- [ ] AWS CLI installed and configured
- [ ] AWS SAM CLI installed

## Step 1: Setup Python Environment (2 minutes)

### Windows
```cmd
script/setup.bat
```

### Unix/Linux/macOS
```bash
chmod +x script/setup.sh
./script/setup.sh
```

**If you encounter dependency errors**, see [TROUBLESHOOTING.md](TROUBLESHOOTING.md#dependency-installation-issues).

## Step 2: Configure AWS (1 minute)

```bash
aws configure
```

Enter your:
- AWS Access Key ID
- AWS Secret Access Key  
- Default region: `us-east-1`
- Output format: `json`

Verify:
```bash
aws sts get-caller-identity
```

## Step 3: Deploy Infrastructure (10-15 minutes)

### Windows
```cmd
cd infrastructure/script
deploy.bat dev us-east-1
```

### Unix/Linux/macOS
```bash
cd infrastructure
chmod +x deploy.sh
./deploy.sh dev us-east-1
```

**What gets deployed:**
- 10 Lambda functions (all core services)
- API Gateway (all endpoints live)
- 3 DynamoDB tables
- 2 S3 buckets
- Redis cache cluster (ElastiCache)
- Cognito User Pool
- VPC and networking
- IAM roles

## Step 4: Post-Deployment Configuration (5 minutes)

### 4.1 Request Bedrock Model Access

1. Go to [AWS Bedrock Console](https://console.aws.amazon.com/bedrock/)
2. Click "Model access" in left menu
3. Request access to:
   - Claude 3.5 Sonnet
   - Claude 3 Haiku
4. Wait for approval (usually instant)

### 4.2 Configure Google OAuth (Optional)

1. Create OAuth credentials in [Google Cloud Console](https://console.cloud.google.com)
2. Update Cognito:
   ```bash
   aws cognito-idp update-identity-provider \
     --user-pool-id <USER_POOL_ID> \
     --provider-name Google \
     --provider-details client_id=<YOUR_CLIENT_ID>,client_secret=<YOUR_CLIENT_SECRET>,authorize_scopes="profile email openid"
   ```

### 4.3 Create Test User

```bash
# Get User Pool ID from stack outputs
aws cloudformation describe-stacks \
  --stack-name codesaathi-platform \
  --query 'Stacks[0].Outputs[?OutputKey==`UserPoolId`].OutputValue' \
  --output text

# Create test user
aws cognito-idp admin-create-user \
  --user-pool-id <USER_POOL_ID> \
  --username testuser@example.com \
  --user-attributes Name=email,Value=testuser@example.com Name=name,Value="Test User" \
  --temporary-password "TempPass123!" \
  --message-action SUPPRESS
```

## Step 5: Verify Deployment

```bash
# Check stack status
aws cloudformation describe-stacks \
  --stack-name codesaathi-platform \
  --query 'Stacks[0].StackStatus'

# Should return: CREATE_COMPLETE

# View all resources
aws cloudformation list-stack-resources \
  --stack-name codesaathi-platform
```

## Next Steps

✅ Infrastructure is ready and all core services are implemented!

Now you can:

1. **Run the full test suite**
   ```bash
   pytest tests/ -v
   ```

2. **Test the frontend locally**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

3. **Use the Chrome extension**
   - Load `chrome-extension/` as an unpacked extension in Chrome
   - Configure your API Gateway URL in extension settings

4. **View full deployment guide**
   - See [COMPLETE_DEPLOYMENT_GUIDE.md](COMPLETE_DEPLOYMENT_GUIDE.md)

## Common Issues

### Python dependency errors
See [TROUBLESHOOTING.md](TROUBLESHOOTING.md#dependency-installation-issues)

### AWS credentials not working
```bash
aws configure
aws sts get-caller-identity
```

### Deployment fails
```bash
# Check error details
aws cloudformation describe-stack-events \
  --stack-name codesaathi-platform \
  --max-items 20

# Delete and retry
aws cloudformation delete-stack --stack-name codesaathi-platform
```

### Bedrock access denied
1. Go to Bedrock console
2. Request model access
3. Wait for approval

## Useful Commands

### Activate virtual environment
```bash
# Windows
venv\Scripts\activate

# Unix/Linux/macOS
source venv/bin/activate
```

### View CloudWatch logs
```bash
aws logs tail /aws/lambda/CodeExplainerFunction --follow
```

### Check DynamoDB tables
```bash
aws dynamodb list-tables | grep codesaathi
```

### Check S3 buckets
```bash
aws s3 ls | grep codesaathi
```

### Delete everything (cleanup)
```bash
# Empty S3 buckets first
aws s3 rm s3://codesaathi-code-samples-dev-<account-id> --recursive
aws s3 rm s3://codesaathi-translations-dev-<account-id> --recursive

# Delete stack
aws cloudformation delete-stack --stack-name codesaathi-platform
```

## Cost Monitoring

Expected costs for dev environment: **~$25-50/month**

Set up billing alert:
1. Go to [AWS Billing Console](https://console.aws.amazon.com/billing/)
2. Create budget
3. Set threshold: $50/month
4. Add email notification

## Documentation

- [README.md](README.md) - Full project documentation
- [SETUP_GUIDE.md](SETUP_GUIDE.md) - Detailed setup instructions
- [COMPLETE_DEPLOYMENT_GUIDE.md](COMPLETE_DEPLOYMENT_GUIDE.md) - Day-0-to-live deployment guide
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md) - Common issues and solutions
- [Infrastructure README](../infrastructure/README.md) - Infrastructure details

## Support

Need help?
1. Check [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
2. Review CloudWatch logs
3. Check AWS service health
4. Review error messages carefully

---

**Last Updated:** March 9, 2026

**You're all set!** The platform is fully implemented — deploy and start using it! 🚀
