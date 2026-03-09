# CodeSaathi Platform - Complete Deployment Guide (Day 0 to Live)

**Last Updated:** March 9, 2026

This guide will take you from a fresh machine to a fully deployed, working CodeSaathi platform. Follow every step in order.

---

## 📋 Table of Contents

1. [Prerequisites Setup](#1-prerequisites-setup)
2. [AWS Account Setup](#2-aws-account-setup)
3. [Local Development Setup](#3-local-development-setup)
4. [AWS Services Configuration](#4-aws-services-configuration)
5. [Backend Infrastructure Deployment](#5-backend-infrastructure-deployment)
6. [Frontend Deployment (AWS Amplify)](#6-frontend-deployment-aws-amplify)
7. [Chrome Extension Setup](#7-chrome-extension-setup)
8. [Testing & Validation](#8-testing--validation)
9. [Post-Deployment Configuration](#9-post-deployment-configuration)
10. [Troubleshooting](#10-troubleshooting)

---

## 1. Prerequisites Setup

### 1.1 Install Python 3.11

**IMPORTANT:** Use Python 3.11 for AWS SAM CLI compatibility. Python 3.14 is not yet supported by SAM CLI dependencies.

**Windows:**
```cmd
# Download Python 3.11 from https://www.python.org/downloads/
# During installation, CHECK "Add Python to PATH"
# Verify installation
python --version
# Should show: Python 3.11.x
```

**Linux/macOS:**
```bash
# macOS (using Homebrew)
brew install python@3.11

# Ubuntu/Debian
sudo apt update
sudo apt install python3.11 python3.11-venv python3-pip

# Verify installation
python3.11 --version
```

### 1.2 Install Node.js 18+

**Windows:**
```cmd
# Download from https://nodejs.org/
# Install LTS version
# Verify installation
node --version
npm --version
```

**Linux/macOS:**
```bash
# Using nvm (recommended)
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash
source ~/.bashrc  # or ~/.zshrc
nvm install 18
nvm use 18

# Verify installation
node --version
npm --version
```

### 1.3 Install Git

**Windows:**
```cmd
# Download from https://git-scm.com/download/win
# Install with default options
git --version
```

**Linux/macOS:**
```bash
# macOS
brew install git

# Ubuntu/Debian
sudo apt install git

# Verify
git --version
```

### 1.4 Install AWS CLI

**Windows:**
```cmd
# Download from https://awscli.amazonaws.com/AWSCLIV2.msi
# Run installer
# Verify
aws --version
```

**Linux/macOS:**
```bash
# macOS
brew install awscli

# Linux
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip awscliv2.zip
sudo ./aws/install

# Verify
aws --version
```

### 1.5 Install AWS SAM CLI

**Windows:**
```cmd
# Download from https://github.com/aws/aws-sam-cli/releases/latest/download/AWS_SAM_CLI_64_PY3.msi
# Run installer
# Verify
sam --version
```

**Linux/macOS:**
```bash
# macOS
brew install aws-sam-cli

# Linux
wget https://github.com/aws/aws-sam-cli/releases/latest/download/aws-sam-cli-linux-x86_64.zip
unzip aws-sam-cli-linux-x86_64.zip -d sam-installation
sudo ./sam-installation/install

# Verify
sam --version
```

---

## 2. AWS Account Setup

### 2.1 Create AWS Account

1. Go to https://aws.amazon.com/
2. Click "Create an AWS Account"
3. Follow the registration process
4. Add payment method (required, but we'll stay in free tier where possible)
5. Verify your identity

### 2.2 Enable Required AWS Services

1. Log into AWS Console: https://console.aws.amazon.com/
2. Enable the following services (search in the top search bar):
   - **AWS Bedrock** (us-east-1 region for model access)
   - **Amazon Translate**
   - **AWS Lambda**
   - **Amazon DynamoDB**
   - **Amazon S3**
   - **Amazon ElastiCache**
   - **Amazon Cognito**

**Note:** AWS Amplify, CloudFront, and WAF are optional and not required for initial deployment.

### 2.3 Request Bedrock Model Access

**CRITICAL: This can take 1-2 business days!**

1. Go to AWS Bedrock Console: https://console.aws.amazon.com/bedrock/
2. Select **us-east-1** region (top right)
3. Click "Model access" in left sidebar
4. Click "Manage model access"
5. Request access to:
   - **Anthropic Claude 3 Haiku**
   - **Anthropic Claude 3.5 Sonnet**
6. Fill out the use case form
7. Submit and wait for approval email

**⏰ While waiting for approval, continue with other steps**

### 2.4 Create IAM User for Deployment

1. Go to IAM Console: https://console.aws.amazon.com/iam/
2. Click "Users" → "Create user"
3. Username: `codesaathi-deployer`
4. Click "Next"
5. Select "Attach policies directly"
6. Add these policies:
   - `AdministratorAccess` (for initial setup; we'll restrict later)
7. Click "Next" → "Create user"

### 2.5 Create Access Keys

1. Click on the user you just created
2. Go to "Security credentials" tab
3. Scroll to "Access keys"
4. Click "Create access key"
5. Select "Command Line Interface (CLI)"
6. Check the confirmation box
7. Click "Next" → "Create access key"
8. **IMPORTANT:** Download the CSV or copy both:
   - Access Key ID
   - Secret Access Key
9. Store these securely (you'll need them next)

### 2.6 Configure AWS CLI

```bash
aws configure

# Enter when prompted:
AWS Access Key ID: [paste your access key]
AWS Secret Access Key: [paste your secret key]
Default region name: ap-south-1  # Mumbai region (or your preferred region)
Default output format: json
```

**Verify configuration:**
```bash
aws sts get-caller-identity
```

You should see your account ID and user ARN.

**Note:** This guide uses `ap-south-1` (Mumbai) as the deployment region. You can use any region, but ensure consistency throughout deployment.

---

## 3. Local Development Setup

### 3.1 Clone the Repository

```bash
# Navigate to your projects directory
cd ~/projects  # or C:\projects on Windows

# Clone the repository
git clone https://github.com/yourusername/codesaathi-platform.git
cd codesaathi-platform
```

### 3.2 Run Setup Script

**Windows:**
```cmd
script/setup.bat
```

**Linux/macOS:**
```bash
chmod +x script/setup.sh
./script/setup.sh
```

This script will:
- Create Python virtual environment
- Install Python dependencies
- Set up project structure

### 3.3 Configure Environment Variables

```bash
# Copy the example file
cp .env.example .env

# Edit the .env file
# Windows: notepad .env
# Linux/macOS: nano .env
```

**Add these values to `.env`:**
```bash
# AWS Configuration
AWS_REGION=ap-south-1  # Or your chosen region
AWS_ACCOUNT_ID=your-account-id  # Get from: aws sts get-caller-identity

# Other values will be auto-populated after deployment
# See section 5.6 for automatic environment variable population
```

**Note:** Most environment variables are automatically populated after deployment using the `update_env.py` script.

### 3.4 Verify Local Setup

**Activate virtual environment:**
```bash
# Windows
venv\Scripts\activate

# Linux/macOS
source venv/bin/activate
```

**Run tests:**
```bash
pytest tests/test_service_clients.py -v
```

All tests should pass (or skip if AWS resources aren't deployed yet).

---

## 4. AWS Services Configuration

### 4.1 Create S3 Buckets for SAM

```bash
# Create a bucket for SAM deployment artifacts
aws s3 mb s3://codesaathi-sam-artifacts-$(aws sts get-caller-identity --query Account --output text) --region ap-south-1
```

**Note:** SAM CLI can also auto-create this bucket during guided deployment with `--resolve-s3` flag.

### 4.2 Verify Bedrock Access

**Check if your Bedrock model access was approved:**
```bash
aws bedrock list-foundation-models --region us-east-1 --query "modelSummaries[?contains(modelId, 'claude')].modelId"
```

You should see:
- `anthropic.claude-3-haiku-20240307-v1:0`
- `anthropic.claude-3-5-sonnet-20240620-v1:0`

**If not approved yet, WAIT before proceeding to deployment.**

---

## 5. Backend Infrastructure Deployment

### 5.1 Review Infrastructure Template

```bash
# Review what will be deployed
cat infrastructure/template.yaml
```

This creates:
- 3 DynamoDB tables
- 2 S3 buckets
- ElastiCache Redis cluster
- VPC with subnets
- Lambda functions
- API Gateway
- Cognito User Pool

### 5.2 Build SAM Application

```bash
cd infrastructure
sam build --template-file template.yaml
```

**Expected output:**
```
Build Succeeded

Built Artifacts  : .aws-sam/build
Built Template   : .aws-sam/build/template.yaml
```

### 5.3 Deploy Infrastructure

**First deployment (guided):**
```bash
sam deploy --guided
```

**Answer the prompts:**
```
Stack Name: codesaathi-platform
AWS Region: ap-south-1
Parameter Environment: dev
Confirm changes before deploy: Y
Allow SAM CLI IAM role creation: Y
Disable rollback: N
Save arguments to configuration file: Y
SAM configuration file: samconfig.toml
SAM configuration environment: dev
```

**Deployment will take 15-20 minutes.** ☕

**Note:** Stack name is `codesaathi-platform` (not `codesaathi-platform-dev`). The environment is specified via the `Environment` parameter.

### 5.4 Monitor Deployment

Open another terminal and watch CloudFormation:
```bash
aws cloudformation describe-stack-events \
  --stack-name codesaathi-platform \
  --region ap-south-1 \
  --query 'StackEvents[0:10].[Timestamp,ResourceStatus,ResourceType,LogicalResourceId]' \
  --output table
```

### 5.5 Get Stack Outputs

After deployment completes:
```bash
aws cloudformation describe-stacks \
  --stack-name codesaathi-platform \
  --region ap-south-1 \
  --query 'Stacks[0].Outputs' \
  --output table
```

**Key outputs to note:**
- `ApiGatewayUrl` - API endpoint URL
- `UserPoolId` - Cognito User Pool ID
- `UserPoolClientId` - Cognito Client ID
- `CodeSamplesBucketName` - S3 bucket for code samples
- `TranslationsBucketName` - S3 bucket for translations
- `CacheEndpoint` - Redis cache endpoint

### 5.6 Auto-Update Environment Files

**Backend environment variables (.env):**
```bash
# Automatically populate .env with CloudFormation outputs
python script/update_env.py --stack-name codesaathi-platform --region ap-south-1
```

This script automatically updates 46+ environment variables including:
- AWS account ID and region
- DynamoDB table names
- S3 bucket names
- ElastiCache endpoint
- Cognito configuration
- API Gateway URL
- Bedrock configuration

**Frontend environment variables (frontend/.env):**
```bash
# Automatically create frontend/.env with CloudFormation outputs
python script/update_frontend_env.py --stack-name codesaathi-platform --region ap-south-1
```

This creates `frontend/.env` with:
- `VITE_API_GATEWAY_URL`
- `VITE_COGNITO_USER_POOL_ID`
- `VITE_COGNITO_CLIENT_ID`
- `VITE_AWS_REGION`
- Feature flags and configuration

**Note:** The deployment script automatically runs `update_env.py` after successful deployment.

### 5.7 Validate Deployment

```bash
# Run validation script with required arguments
python infrastructure/checkpoint_17_validation.py \
  --stack-name codesaathi-platform \
  --environment dev \
  --region ap-south-1
```

**Expected output:**
```
[OK] DynamoDB encryption: codesaathi-users-dev
[OK] DynamoDB encryption: codesaathi-context-dev
[OK] DynamoDB encryption: codesaathi-queries-dev
[OK] S3 encryption: codesaathi-code-samples-dev-120569617989
[OK] S3 encryption: codesaathi-translations-dev-120569617989
[OK] API Gateway HTTPS
[OK] Authentication configuration
[WARN] WAF not configured (optional)
[WARN] CloudFront not configured (optional)
[WARN] Amplify not configured (optional)
[WARN] CI/CD not configured (optional)

Total Checks: 11
Passed: 7
Failed: 0
Warnings: 4
```

**Note:** Warnings for WAF, CloudFront, Amplify, and CI/CD are expected - these are optional features not included in initial deployment.

---

## 6. Frontend Deployment (AWS Amplify)

The CodeSaathi frontend is a React Single Page Application (SPA) built with Vite. The easiest way to deploy it is via the AWS Amplify Console. 

### 6.1 Configure Frontend Environment

Create or update your `frontend/.env` file with your specific API Gateway and Cognito values.

```bash
cd frontend

# Example .env configuration
VITE_API_GATEWAY_URL=https://your-api-gateway-url.execute-api.ap-south-1.amazonaws.com/dev
VITE_COGNITO_USER_POOL_ID=ap-south-1_xxxxxxxxx
VITE_COGNITO_CLIENT_ID=xxxxxxxxxxxxxxxxxxxxxxxxxx
VITE_AWS_REGION=ap-south-1
VITE_SUPPORTED_LANGUAGES=hi,ta,te,bn,mr,gu,en
VITE_DEFAULT_LANGUAGE=hi
VITE_CACHE_ENABLED=true
VITE_CACHE_TTL=3600
VITE_THEME=light
```

### 6.2 Build the Frontend

```bash
# Install dependencies
npm ci

# Build the project
npm run build
```

This will generate a `dist/` directory containing all your optimized static assets.

### 6.3 Create a Deployment Zip File

AWS Amplify requires the *contents* of the `dist/` folder to be zipped, not the `dist/` folder itself. Furthermore, the zip file must use Linux-style forward slashes for paths.

**Important (Windows Users):**
Do not use `Compress-Archive` in PowerShell as it uses backslashes, which will cause a blank screen on Amplify. Instead, use the `tar` command from within the `dist` directory:

```powershell
# From the frontend/ directory
tar -a -c -f deploy_fixed.zip -C dist *
```

This will securely create `deploy_fixed.zip` with the correct forward-slash structure.

### 6.4 Deploy to AWS Amplify

1. Go to the [AWS Amplify Console](https://console.aws.amazon.com/amplify/home) in your `ap-south-1` region.
2. Click **Create new app**.
3. Select **Deploy without Git provider** (Manual Deploy) and click **Next**.
4. Set the **App name** to `codesaathi-frontend` and **Environment name** to `prod`.
5. Under **Method**, choose **Drag and drop**.
6. Upload the `deploy_fixed.zip` file you created in Step 6.3 (or drag and drop the actual `dist/` folder if using Chrome/Edge).
7. Click **Save and deploy**.

### 6.5 Configure Single Page App (SPA) Rewrites

Because Vite and React Router manage routing client-side, you must tell AWS Amplify to route all non-asset HTTP requests to `index.html`. 

1. Once the app is deployed, in the left navigation pane select **Hosting** → **Rewrites and redirects**.
2. Click **Edit**.
3. Click **Add rule** with the following exact settings:
   - **Source address:** `</^[^.]+$|\.(?!(css|gif|ico|jpg|js|png|txt|svg|woff|woff2|ttf|map|json|webp)$)([^.]+$)/>`
   - **Target address:** `/index.html`
   - **Type:** `200 (Rewrite)`
4. Click **Save**.

Wait 30 seconds and perform a hard refresh on your new Amplify URL. The application should now load immediately without any 404 asset errors or blank screens.

---

## 7. Chrome Extension Setup

### 7.1 Build Extension

```bash
cd chrome-extension

# No build step needed - it's vanilla JavaScript
# Just verify files exist
ls -la
```

### 7.2 Load Extension in Chrome

1. Open Chrome
2. Go to `chrome://extensions/`
3. Enable "Developer mode" (top right toggle)
4. Click "Load unpacked"
5. Select the `chrome-extension` folder
6. Extension should appear in your extensions list

### 7.3 Configure Extension

1. Click the extension icon
2. Click "Settings"
3. Enter your API Gateway URL
4. Save settings

### 7.4 Test Extension

1. Go to https://developer.mozilla.org/en-US/docs/Web/JavaScript
2. Click the extension icon
3. Select "Hindi" as target language
4. Click "Translate Page"
5. Verify translation works

---

## 8. Testing & Validation

### 8.1 Test Backend APIs

```bash
cd ..
# Activate virtual environment if not already active
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Run API tests
pytest tests/test_e2e_integration.py -v
```

### 8.2 Test Authentication

```bash
# Get values from .env file or CloudFormation outputs
# Windows: set COGNITO_CLIENT_ID=<value>
# Linux/macOS: export COGNITO_CLIENT_ID=<value>

# Create a test user
aws cognito-idp sign-up \
  --client-id $COGNITO_CLIENT_ID \
  --username testuser@example.com \
  --password TestPassword123! \
  --user-attributes Name=email,Value=testuser@example.com \
  --region ap-south-1

# Confirm user (admin command)
aws cognito-idp admin-confirm-sign-up \
  --user-pool-id $COGNITO_USER_POOL_ID \
  --username testuser@example.com \
  --region ap-south-1
```

### 8.3 Test Code Explanation API

```bash
# Get authentication token first
TOKEN=$(aws cognito-idp initiate-auth \
  --client-id $COGNITO_CLIENT_ID \
  --auth-flow USER_PASSWORD_AUTH \
  --auth-parameters USERNAME=testuser@example.com,PASSWORD=TestPassword123! \
  --region ap-south-1 \
  --query 'AuthenticationResult.IdToken' \
  --output text)

# Test code explanation endpoint
curl -X POST $API_GATEWAY_URL/explain \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "code": "def hello():\n    print(\"Hello World\")",
    "language": "python",
    "target_language": "hi"
  }'
```

**Expected response:**
```json
{
  "explanation": "यह एक सरल Python फ़ंक्शन है...",
  "complexity": "O(1)",
  "cached": false
}
```

**Note:** Ensure Bedrock model access is approved before testing. API calls will fail with `AccessDeniedException` if model access is pending.

### 8.4 Test Debug Assistant API

```bash
curl -X POST $API_GATEWAY_URL/debug \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "error_message": "TypeError: cannot concatenate str and int",
    "code": "x = \"5\" + 5",
    "language": "python",
    "target_language": "hi"
  }'
```

### 8.5 Run Full Test Suite

```bash
# Run all tests
pytest tests/ -v --cov=lambda --cov-report=html

# View coverage report
# Windows: start htmlcov/index.html
# macOS: open htmlcov/index.html
# Linux: xdg-open htmlcov/index.html
```

---

## 9. Post-Deployment Configuration

### 9.1 Upload Demo Data

```bash
cd demo_data

# Upload code samples to S3
# Get bucket name from .env file or CloudFormation outputs
python upload_to_s3.py --bucket $CODE_SAMPLES_BUCKET

# Create demo users
python user_accounts/create_demo_users.py
```

**Note:** Ensure your `.env` file is populated with correct bucket names before running these scripts.

### 9.2 Configure CloudWatch Alarms

```bash
# Create alarm for Lambda errors
aws cloudwatch put-metric-alarm \
  --alarm-name codesaathi-lambda-errors \
  --alarm-description "Alert on Lambda errors" \
  --metric-name Errors \
  --namespace AWS/Lambda \
  --statistic Sum \
  --period 300 \
  --evaluation-periods 1 \
  --threshold 10 \
  --comparison-operator GreaterThanThreshold \
  --region ap-south-1

# Create alarm for API Gateway 5xx errors
aws cloudwatch put-metric-alarm \
  --alarm-name codesaathi-api-5xx-errors \
  --alarm-description "Alert on API 5xx errors" \
  --metric-name 5XXError \
  --namespace AWS/ApiGateway \
  --statistic Sum \
  --period 300 \
  --evaluation-periods 1 \
  --threshold 5 \
  --comparison-operator GreaterThanThreshold \
  --region ap-south-1
```

**Note:** The CloudFormation template already creates 7 CloudWatch alarms. These commands are for additional custom alarms if needed.

### 9.3 Enable CloudWatch Logs Insights

1. Go to CloudWatch Console (https://console.aws.amazon.com/cloudwatch/)
2. Select your region (ap-south-1)
3. Click "Logs Insights"
4. Save these queries:

**Query 1: API Errors**
```
fields @timestamp, @message
| filter @message like /ERROR/
| sort @timestamp desc
| limit 20
```

**Query 2: Slow Requests**
```
fields @timestamp, @message, @duration
| filter @duration > 3000
| sort @duration desc
| limit 20
```

**Note:** API Gateway detailed logging is disabled by default. To enable, set up CloudWatch Logs role in API Gateway account settings.

### 9.4 Set Up Cost Alerts

```bash
# Create budget alert
aws budgets create-budget \
  --account-id $(aws sts get-caller-identity --query Account --output text) \
  --budget file://budget.json

# Create budget.json file:
cat > budget.json << EOF
{
  "BudgetName": "codesaathi-monthly-budget",
  "BudgetLimit": {
    "Amount": "50",
    "Unit": "USD"
  },
  "TimeUnit": "MONTHLY",
  "BudgetType": "COST"
}
EOF
```

### 9.5 Configure WAF Rules (Optional)

**Note:** WAF is not included in the initial deployment. To add WAF protection:

```bash
# Create IP rate limit rule
aws wafv2 create-web-acl \
  --name codesaathi-waf \
  --scope REGIONAL \
  --region ap-south-1 \
  --default-action Allow={} \
  --rules file://waf-rules.json
```

WAF setup requires additional configuration and is recommended for production environments.

---

## 10. Troubleshooting

### 10.1 Common Issues

#### Issue: SAM deployment fails with "Access Denied"

**Solution:**
```bash
# Verify AWS credentials
aws sts get-caller-identity

# Check IAM permissions
aws iam get-user --user-name codesaathi-deployer
```

#### Issue: Bedrock returns "AccessDeniedException"

**Solution:**
- Verify model access was approved in Bedrock console
- Check region is us-east-1
- Wait 5-10 minutes after approval

#### Issue: Lambda can't connect to Redis

**Solution:**
```bash
# Verify Lambda is in VPC
aws lambda get-function-configuration \
  --function-name codesaathi-code-explainer-dev \
  --region ap-south-1 \
  --query 'VpcConfig'

# Check security group rules
aws ec2 describe-security-groups \
  --group-ids <security-group-id> \
  --region ap-south-1
```

**Note:** Lambda function names include the environment suffix (e.g., `-dev`).

#### Issue: Frontend can't reach API

**Solution:**
- Verify CORS is enabled on API Gateway
- Check API Gateway URL in frontend .env
- Verify Cognito configuration

#### Issue: High costs

**Solution:**
```bash
# Check Bedrock usage
aws ce get-cost-and-usage \
  --time-period Start=2026-03-01,End=2026-03-08 \
  --granularity DAILY \
  --metrics BlendedCost \
  --group-by Type=SERVICE

# Review CloudWatch logs for excessive calls
```

**Cost Optimization Tips:**
- Use ElastiCache to reduce Bedrock API calls
- Monitor DynamoDB read/write capacity
- Set up budget alerts (see section 9.4)
- Use Bedrock's cheaper models (Haiku) for simple queries

### 10.2 Validation Checklist

**Core Infrastructure (Required):**
- [ ] AWS CLI configured and working
- [ ] Python 3.11 virtual environment created
- [ ] Bedrock model access approved
- [ ] SAM deployment successful (stack: `codesaathi-platform`)
- [ ] All CloudFormation outputs retrieved
- [ ] Backend .env file auto-populated (`script/update_env.py`)
- [ ] Frontend .env file created (`script/update_frontend_env.py`)
- [ ] DynamoDB tables created (3 tables)
- [ ] S3 buckets accessible (2 buckets)
- [ ] ElastiCache cluster running
- [ ] Lambda functions deployed (10 functions)
- [ ] API Gateway responding
- [ ] Cognito user pool created
- [ ] Validation script passed (`checkpoint_17_validation.py`)

**Optional Components:**
- [ ] Frontend deployed to Amplify (or alternative hosting)
- [ ] Chrome extension loaded
- [ ] Chrome extension loaded and tested
- [ ] Test user created
- [ ] API endpoints tested
- [ ] Demo data uploaded
- [ ] CloudWatch alarms configured
- [ ] Cost alerts set up
- [ ] WAF configured (production only)
- [ ] CloudFront configured (production only)

### 10.3 Getting Help

If you encounter issues:

1. Check [TROUBLESHOOTING.md](TROUBLESHOOTING.md) for known issues and solutions
2. Review CloudWatch logs for Lambda functions
3. Check CloudFormation events in AWS Console
4. Run validation script with verbose output
5. Review [ARCHITECTURE.md](ARCHITECTURE.md) for system design
6. Check [script/README.md](../script/README.md) for automation tools
7. Open an issue on GitHub with error details

---

## 🎉 Congratulations!

Your CodeSaathi platform is now live and working!

### Next Steps:

1. **Test thoroughly** - Try all features
2. **Monitor costs** - Check AWS Cost Explorer daily
3. **Set up CI/CD** - Automate deployments
4. **Add monitoring** - Set up dashboards
5. **Optimize performance** - Review CloudWatch metrics
6. **Scale as needed** - Adjust Lambda memory, DynamoDB capacity

### Access Your Platform:

- **Frontend:** https://your-amplify-url.amplifyapp.com (or localhost:4173 for local dev)
- **API:** https://your-api-gateway-url.execute-api.ap-south-1.amazonaws.com/dev
- **Chrome Extension:** Loaded in Chrome browser (`chrome://extensions/`)

### Useful Commands:

```bash
# View Lambda logs
aws logs tail /aws/lambda/codesaathi-code-explainer-dev --follow --region ap-south-1

# Check API Gateway
aws apigateway get-rest-apis --region ap-south-1

# Monitor costs
aws ce get-cost-and-usage \
  --time-period Start=2026-03-01,End=2026-03-08 \
  --granularity DAILY \
  --metrics BlendedCost

# Update backend environment variables
python script/update_env.py --stack-name codesaathi-platform --region ap-south-1

# Update frontend environment variables
python script/update_frontend_env.py --stack-name codesaathi-platform --region ap-south-1

# Redeploy infrastructure
cd infrastructure
sam build && sam deploy

# Update frontend
cd frontend
npm run build
# Then redeploy to Amplify or hosting service
```

---

**Last Updated:** March 9, 2026  
**Estimated Total Time:** 2-3 hours (excluding Bedrock approval wait time)  
**Estimated Monthly Cost:** $25-50 for dev environment (without encryption, t3.micro instances)

**Important Notes:**
- This guide uses Python 3.11 (not 3.14) for SAM CLI compatibility
- Default region is ap-south-1 (Mumbai) - adjust commands if using different region
- Stack name is `codesaathi-platform` (environment specified via parameter)
- CloudFormation output keys use suffixes like `Name` (e.g., `CodeSamplesBucketName`)
- WAF, CloudFront, and Amplify are optional and not included in initial deployment
- ElastiCache encryption is disabled for dev environment (t3.micro limitation)
