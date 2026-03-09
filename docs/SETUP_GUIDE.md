# CodeSaathi Platform - Setup Guide

This guide walks you through setting up the CodeSaathi platform from scratch.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [AWS Account Setup](#aws-account-setup)
3. [Local Development Setup](#local-development-setup)
4. [Infrastructure Deployment](#infrastructure-deployment)
5. [Post-Deployment Configuration](#post-deployment-configuration)
6. [Verification](#verification)
7. [Troubleshooting](#troubleshooting)

## Prerequisites

### Required Software

1. **Python 3.11**
   - Windows: Download from [python.org](https://www.python.org/downloads/release/python-3119/)
   - macOS: `brew install python@3.11`
   - Linux: `sudo apt install python3.11 python3.11-venv`

2. **AWS CLI**
   - Download from [aws.amazon.com/cli](https://aws.amazon.com/cli/)
   - Verify: `aws --version`

3. **AWS SAM CLI**
   - Install: [docs.aws.amazon.com/serverless-application-model](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html)
   - Verify: `sam --version`

4. **Git**
   - Download from [git-scm.com](https://git-scm.com/)
   - Verify: `git --version`

### AWS Account Requirements

- Active AWS account
- IAM user with administrator access (or specific permissions)
- Programmatic access (Access Key ID and Secret Access Key)

## AWS Account Setup

### Step 1: Create AWS Account

If you don't have an AWS account:
1. Go to [aws.amazon.com](https://aws.amazon.com)
2. Click "Create an AWS Account"
3. Follow the registration process
4. Add payment method (free tier available)

### Step 2: Create IAM User

1. Sign in to AWS Console
2. Navigate to IAM service
3. Click "Users" → "Add users"
4. User name: `codesaathi-admin`
5. Select "Programmatic access"
6. Attach policies:
   - `AdministratorAccess` (for initial setup)
   - Or create custom policy with specific permissions
7. Download credentials (Access Key ID and Secret Access Key)

### Step 3: Configure IAM Roles

The infrastructure template creates these roles automatically:
- Lambda execution role
- Bedrock access role
- DynamoDB access role
- S3 access role

### Step 4: Enable AWS Services

Ensure these services are available in your region:
- ✅ AWS Lambda
- ✅ AWS Bedrock (check model availability)
- ✅ Amazon Translate
- ✅ DynamoDB
- ✅ S3
- ✅ ElastiCache
- ✅ Amazon Cognito
- ✅ API Gateway
- ✅ CloudWatch
- ✅ X-Ray

**Note**: AWS Bedrock may require requesting access to Claude models.

## Local Development Setup

### Step 1: Clone Repository

```bash
git clone <repository-url>
cd codesaathi-platform
```

### Step 2: Run Setup Script

**Windows:**
```cmd
script/setup.bat
```

**Unix/Linux/macOS:**
```bash
chmod +x script/setup.sh
./script/setup.sh
```

This script:
- Creates Python 3.11 virtual environment
- Installs all dependencies
- Prepares development environment

### Step 3: Activate Virtual Environment

**Windows:**
```cmd
venv\Scripts\activate
```

**Unix/Linux/macOS:**
```bash
source venv/bin/activate
```

### Step 4: Configure AWS Credentials

```bash
aws configure
```

Enter:
- **AWS Access Key ID**: Your IAM user access key
- **AWS Secret Access Key**: Your IAM user secret key
- **Default region**: `us-east-1` (or your preferred region)
- **Default output format**: `json`

Verify configuration:
```bash
aws sts get-caller-identity
```

## Infrastructure Deployment

### Step 1: Review Configuration

Edit `infrastructure/samconfig.toml` if needed:
- Stack name
- Region
- Environment (dev/staging/prod)

### Step 2: Validate Template

```bash
cd infrastructure
sam validate --template-file template.yaml
```

### Step 3: Deploy Infrastructure

**Option A: Using deployment script (Windows)**
```cmd
cd infrastructure/script
deploy.bat dev us-east-1
```

**Option B: Using deployment script (Unix/Linux/macOS)**
```bash
cd infrastructure
chmod +x deploy.sh
./deploy.sh dev us-east-1
```

**Option C: Manual deployment**
```bash
sam build --template-file template.yaml
sam deploy --config-env dev --region us-east-1
```

**Option C: Guided deployment (first time)**
```bash
sam deploy --guided
```

### Step 4: Monitor Deployment

Watch CloudFormation stack creation:
```bash
aws cloudformation describe-stack-events \
  --stack-name codesaathi-platform \
  --max-items 20
```

Deployment takes approximately 10-15 minutes.

### Step 5: Get Stack Outputs

```bash
aws cloudformation describe-stacks \
  --stack-name codesaathi-platform-dev \
  --query 'Stacks[0].Outputs' \
  --output table
```

Save these outputs - you'll need them for configuration.

## Post-Deployment Configuration

### Step 1: Configure Google OAuth

1. **Create Google OAuth Credentials**
   - Go to [Google Cloud Console](https://console.cloud.google.com)
   - Create new project or select existing
   - Enable Google+ API
   - Create OAuth 2.0 credentials
   - Add authorized redirect URIs:
     ```
     https://codesaathi-dev-<account-id>.auth.us-east-1.amazoncognito.com/oauth2/idpresponse
     ```

2. **Update Cognito Identity Provider**
   ```bash
   aws cognito-idp update-identity-provider \
     --user-pool-id <USER_POOL_ID> \
     --provider-name Google \
     --provider-details \
       client_id=<GOOGLE_CLIENT_ID>,\
       client_secret=<GOOGLE_CLIENT_SECRET>,\
       authorize_scopes="profile email openid"
   ```

### Step 2: Request Bedrock Model Access

1. Go to AWS Bedrock console
2. Navigate to "Model access"
3. Request access to:
   - Claude 3.5 Sonnet
   - Claude 3 Haiku
   - Titan Embeddings (optional)
4. Wait for approval (usually instant)

### Step 3: Test DynamoDB Tables

```bash
# List tables
aws dynamodb list-tables

# Describe users table
aws dynamodb describe-table \
  --table-name codesaathi-users-dev
```

### Step 4: Test S3 Buckets

```bash
# List buckets
aws s3 ls | grep codesaathi

# Upload test file
echo "test" > test.txt
aws s3 cp test.txt s3://codesaathi-code-samples-dev-<account-id>/test.txt
```

### Step 5: Test Redis Connection

```bash
# Get Redis endpoint from stack outputs
REDIS_ENDPOINT=$(aws cloudformation describe-stacks \
  --stack-name codesaathi-platform-dev \
  --query 'Stacks[0].Outputs[?OutputKey==`CacheEndpoint`].OutputValue' \
  --output text)

echo "Redis endpoint: $REDIS_ENDPOINT"
```

**Note**: Redis is in a private VPC, so you can't connect directly. Test via Lambda function.

### Step 6: Create Test User in Cognito

```bash
# Get User Pool ID
USER_POOL_ID=$(aws cloudformation describe-stacks \
  --stack-name codesaathi-platform-dev \
  --query 'Stacks[0].Outputs[?OutputKey==`UserPoolId`].OutputValue' \
  --output text)

# Create test user
aws cognito-idp admin-create-user \
  --user-pool-id $USER_POOL_ID \
  --username testuser@example.com \
  --user-attributes Name=email,Value=testuser@example.com Name=name,Value="Test User" \
  --temporary-password "TempPass123!" \
  --message-action SUPPRESS
```

## Verification

### Checklist

- [ ] CloudFormation stack created successfully
- [ ] All DynamoDB tables exist
- [ ] S3 buckets created
- [ ] ElastiCache cluster running
- [ ] Cognito User Pool configured
- [ ] IAM roles created
- [ ] VPC and subnets created
- [ ] Security groups configured
- [ ] Google OAuth configured (optional)
- [ ] Bedrock model access granted
- [ ] Test user created

### Verification Commands

```bash
# Check stack status
aws cloudformation describe-stacks \
  --stack-name codesaathi-platform-dev \
  --query 'Stacks[0].StackStatus'

# List all resources
aws cloudformation list-stack-resources \
  --stack-name codesaathi-platform-dev

# Check DynamoDB tables
aws dynamodb list-tables | grep codesaathi

# Check S3 buckets
aws s3 ls | grep codesaathi

# Check Cognito User Pool
aws cognito-idp list-user-pools --max-results 10
```

## Troubleshooting

### Issue: Python 3.14 not found

**Solution:**
- Ensure Python 3.14 is installed
- Check PATH environment variable
- Try `python3.14 --version`

### Issue: AWS credentials not configured

**Solution:**
```bash
aws configure
# Or set environment variables
export AWS_ACCESS_KEY_ID=your_key
export AWS_SECRET_ACCESS_KEY=your_secret
export AWS_DEFAULT_REGION=us-east-1
```

### Issue: SAM CLI not found

**Solution:**
- Install SAM CLI: https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html
- Verify: `sam --version`

### Issue: CloudFormation stack creation failed

**Solution:**
```bash
# Check error details
aws cloudformation describe-stack-events \
  --stack-name codesaathi-platform-dev \
  --max-items 50

# Delete failed stack
aws cloudformation delete-stack \
  --stack-name codesaathi-platform-dev

# Retry deployment
```

### Issue: Bedrock models not available

**Solution:**
- Check region supports Bedrock
- Request model access in Bedrock console
- Wait for approval (usually instant)

### Issue: ElastiCache creation timeout

**Solution:**
- ElastiCache takes 10-15 minutes to create
- Check VPC and subnet configuration
- Verify security group rules

### Issue: Insufficient permissions

**Solution:**
- Ensure IAM user has required permissions
- Check IAM role trust relationships
- Review CloudFormation error messages

## Next Steps

After successful setup:

1. ✅ **Verify infrastructure** - All resources created
2. ✅ **Configure services** - Google OAuth, Bedrock access
3. ⏳ **Implement Lambda functions** - Task 2 in tasks.md
4. ⏳ **Set up API Gateway** - Task 10 in tasks.md
5. ⏳ **Deploy frontend** - Task 12 in tasks.md
6. ⏳ **Configure monitoring** - Task 13 in tasks.md
7. ⏳ **Run tests** - Task 18 in tasks.md

## Cost Management

### Monitor Costs

```bash
# Get cost and usage
aws ce get-cost-and-usage \
  --time-period Start=2024-01-01,End=2024-01-31 \
  --granularity MONTHLY \
  --metrics BlendedCost \
  --group-by Type=SERVICE
```

### Set Up Billing Alerts

1. Go to AWS Billing Console
2. Create budget alert
3. Set threshold (e.g., $50/month)
4. Add email notification

### Cost Optimization Tips

- Use free tier when possible
- Delete unused resources
- Use on-demand pricing for dev
- Enable auto-scaling
- Monitor Bedrock token usage

## Support

For issues or questions:
- Check [README.md](README.md)
- Review [Infrastructure README](../infrastructure/README.md)
- Check [Design Document](../.kiro/specs/codesaathi-platform/design.md)

---

**Setup complete!** You're ready to start implementing Lambda functions (Task 2).
