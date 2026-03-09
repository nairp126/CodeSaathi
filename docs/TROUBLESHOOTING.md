# CodeSaathi Platform - Troubleshooting Guide

Common issues and solutions for setting up and running the CodeSaathi platform.

## Table of Contents

1. [Python Setup Issues](#python-setup-issues)
2. [Dependency Installation Issues](#dependency-installation-issues)
3. [AWS Configuration Issues](#aws-configuration-issues)
4. [Deployment Issues](#deployment-issues)
5. [Runtime Issues](#runtime-issues)

## Python Setup Issues

### Issue: Python 3.11 not found

**Symptoms:**
```
Error: Python 3.11 is not installed or not in PATH.
```

> [!IMPORTANT]
> CodeSaathi requires **Python 3.11** for AWS SAM CLI compatibility. Python 3.12+ may work but is not tested.

**Solutions:**

1. **Install Python 3.11:**
   - Windows: Download from [python.org](https://www.python.org/downloads/release/python-3119/)
   - macOS: `brew install python@3.11`
   - Linux: `sudo apt install python3.11 python3.11-venv`

2. **Verify installation:**
   ```bash
   python --version
   # or
   python3.11 --version
   ```

3. **Add to PATH (Windows):**
   - Search "Environment Variables" in Windows
   - Edit PATH variable
   - Add Python installation directory (e.g., `C:\Python311\`)
   - Add Scripts directory (e.g., `C:\Python311\Scripts\`)

### Issue: Multiple Python versions conflict

**Symptoms:**
```
Wrong Python version detected
```

**Solutions:**

1. **Use specific Python version:**
   ```bash
   # Windows
   py -3.11 -m venv venv
   
   # Unix/Linux/macOS
   python3.11 -m venv venv
   ```

2. **Update PATH to prioritize Python 3.11**

## Dependency Installation Issues

### Issue: pydantic-core requires Rust compiler

**Symptoms:**
```
error: metadata-generation-failed
× Encountered error while generating package metadata.
╰─> pydantic-core
Cargo, the Rust package manager, is not installed
```

**Solutions:**

**Option 1: Use updated requirements (Recommended)**

The `requirements.txt` has been updated to use newer versions with pre-built wheels:
```bash
# Delete old venv
rmdir /s /q venv  # Windows
rm -rf venv       # Unix/Linux/macOS

# Recreate environment
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Unix/Linux/macOS

# Install updated dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

**Option 2: Install Rust (if needed)**

If you still encounter issues:

1. **Install Rust:**
   - Windows: Download from [rustup.rs](https://rustup.rs/)
   - Unix/Linux/macOS: `curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh`

2. **Verify Rust installation:**
   ```bash
   rustc --version
   cargo --version
   ```

3. **Retry installation:**
   ```bash
   pip install -r requirements.txt
   ```

**Option 3: Use pre-built wheels**

```bash
pip install --only-binary :all: pydantic
```

### Issue: boto3 or botocore version conflicts

**Symptoms:**
```
ERROR: pip's dependency resolver does not currently take into account all the packages that are installed.
```

**Solutions:**

1. **Clear pip cache:**
   ```bash
   pip cache purge
   ```

2. **Reinstall with no cache:**
   ```bash
   pip install --no-cache-dir -r requirements.txt
   ```

3. **Use specific versions:**
   ```bash
   pip install boto3>=1.35.0 botocore>=1.35.0
   ```

### Issue: moto installation fails

**Symptoms:**
```
ERROR: Could not find a version that satisfies the requirement moto[all]
```

**Solutions:**

1. **Install moto without extras:**
   ```bash
   pip install moto>=5.0.0
   ```

2. **Install specific moto services:**
   ```bash
   pip install 'moto[dynamodb,s3,lambda]>=5.0.0'
   ```

## AWS Configuration Issues

### Issue: AWS credentials not configured

**Symptoms:**
```
Error: AWS credentials not configured
Unable to locate credentials
```

**Solutions:**

1. **Configure AWS CLI:**
   ```bash
   aws configure
   ```
   
   Enter:
   - AWS Access Key ID
   - AWS Secret Access Key
   - Default region (e.g., us-east-1)
   - Output format (json)

2. **Verify configuration:**
   ```bash
   aws sts get-caller-identity
   ```

3. **Alternative: Use environment variables:**
   ```bash
   # Windows (PowerShell)
   $env:AWS_ACCESS_KEY_ID="your-key"
   $env:AWS_SECRET_ACCESS_KEY="your-secret"
   $env:AWS_DEFAULT_REGION="us-east-1"
   
   # Unix/Linux/macOS
   export AWS_ACCESS_KEY_ID="your-key"
   export AWS_SECRET_ACCESS_KEY="your-secret"
   export AWS_DEFAULT_REGION="us-east-1"
   ```

### Issue: Insufficient IAM permissions

**Symptoms:**
```
User: arn:aws:iam::xxx:user/xxx is not authorized to perform: cloudformation:CreateStack
```

**Solutions:**

1. **Attach required policies to IAM user:**
   - `AdministratorAccess` (for initial setup)
   - Or specific policies for CloudFormation, Lambda, DynamoDB, S3, etc.

2. **Create custom policy:**
   ```json
   {
     "Version": "2012-10-17",
     "Statement": [
       {
         "Effect": "Allow",
         "Action": [
           "cloudformation:*",
           "lambda:*",
           "iam:*",
           "dynamodb:*",
           "s3:*",
           "elasticache:*",
           "cognito-idp:*",
           "ec2:*"
         ],
         "Resource": "*"
       }
     ]
   }
   ```

### Issue: AWS Bedrock not available

**Symptoms:**
```
AccessDeniedException: You don't have access to the model
```

**Solutions:**

1. **Request model access:**
   - Go to AWS Bedrock console
   - Navigate to "Model access"
   - Request access to Claude 3.5 Sonnet and Claude 3 Haiku
   - Wait for approval (usually instant)

2. **Check region availability:**
   - Bedrock is available in: us-east-1, us-west-2, eu-west-1, ap-southeast-1
   - Update region in configuration if needed

## Deployment Issues

### Issue: SAM CLI not found

**Symptoms:**
```
'sam' is not recognized as an internal or external command
```

**Solutions:**

1. **Install SAM CLI:**
   - Windows: Download MSI from [AWS SAM CLI](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html)
   - macOS: `brew install aws-sam-cli`
   - Linux: Follow [installation guide](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html)

2. **Verify installation:**
   ```bash
   sam --version
   ```

### Issue: CloudFormation stack creation failed

**Symptoms:**
```
CREATE_FAILED
Resource creation cancelled
```

**Solutions:**

1. **Check error details:**
   ```bash
   aws cloudformation describe-stack-events \
     --stack-name codesaathi-platform-dev \
     --max-items 50
   ```

2. **Common causes:**
   - VPC limit reached
   - ElastiCache subnet group issues
   - S3 bucket name already exists
   - IAM role creation failed

3. **Delete failed stack and retry:**
   ```bash
   aws cloudformation delete-stack --stack-name codesaathi-platform
   # Wait for deletion to complete
   # Retry deployment
   ```

### Issue: ElastiCache creation timeout

**Symptoms:**
```
Resource creation timed out
ElastiCache cluster not ready
```

**Solutions:**

1. **Wait longer:**
   - ElastiCache can take 10-15 minutes to create
   - Check AWS Console for progress

2. **Check VPC configuration:**
   - Verify subnets are in different availability zones
   - Check security group rules

### Issue: S3 bucket name already exists

**Symptoms:**
```
BucketAlreadyExists: The requested bucket name is not available
```

**Solutions:**

1. **Bucket names are globally unique:**
   - The template uses `{bucket-name}-{env}-{account-id}` format
   - This should be unique, but if not, modify template

2. **Delete existing bucket:**
   ```bash
   aws s3 rb s3://codesaathi-code-samples-dev-123456789012 --force
   ```

## Runtime Issues

### Issue: Lambda function timeout

**Symptoms:**
```
Task timed out after 30.00 seconds
```

**Solutions:**

1. **Increase timeout in template.yaml:**
   ```yaml
   Globals:
     Function:
       Timeout: 60  # Increase from 30
   ```

2. **Optimize function code:**
   - Reduce cold start time
   - Use connection pooling
   - Implement caching

### Issue: Lambda can't connect to Redis

**Symptoms:**
```
ConnectionError: Error connecting to Redis
```

**Solutions:**

1. **Verify Lambda is in VPC:**
   - Check Lambda configuration
   - Ensure it's in the same VPC as ElastiCache

2. **Check security group rules:**
   - Lambda SG must allow outbound to Redis port 6379
   - Redis SG must allow inbound from Lambda SG

3. **Verify Redis endpoint:**
   ```bash
   aws cloudformation describe-stacks \
     --stack-name codesaathi-platform-dev \
     --query 'Stacks[0].Outputs[?OutputKey==`CacheEndpoint`].OutputValue'
   ```

### Issue: DynamoDB throttling

**Symptoms:**
```
ProvisionedThroughputExceededException
```

**Solutions:**

1. **Check CloudWatch metrics:**
   - Monitor read/write capacity
   - Check for hot partitions

2. **Implement exponential backoff:**
   - Already implemented in code
   - Increase retry attempts if needed

3. **Switch to provisioned capacity:**
   - Modify table billing mode if needed
   - Set appropriate read/write capacity units

## General Tips

### Issue: Bedrock model access not yet approved

**Symptoms:**
```
AccessDeniedException: You don't have access to the model with the specified model ID
```

**Note:** This is expected for new AWS accounts. Bedrock model access can take minutes to a few business days.

**Solutions:**

1. Go to [AWS Bedrock Console](https://console.aws.amazon.com/bedrock/) → **Model access**
2. Click **Manage model access**
3. Request access to: `Claude 3 Haiku` and `Claude 3.5 Sonnet`
4. Submit the use case form and wait for the approval email
5. In the meantime, all other setup steps can proceed

---

### Enable Debug Logging

**Windows (PowerShell):**
```powershell
$env:LOG_LEVEL="DEBUG"
$env:AWS_SDK_LOAD_CONFIG="1"
```

**Unix/Linux/macOS:**
```bash
export LOG_LEVEL=DEBUG
export AWS_SDK_LOAD_CONFIG=1
```

### Check CloudWatch Logs

```bash
# List log groups
aws logs describe-log-groups --log-group-name-prefix /aws/lambda/codesaathi

# Tail logs
aws logs tail /aws/lambda/codesaathi-explainer-dev --follow
```

### Validate CloudFormation Template

```bash
cd infrastructure
sam validate --template-file template.yaml
```

### Clean Installation

If all else fails, start fresh:

```bash
# Windows
rmdir /s /q venv
del /f /q *.pyc
del /f /q __pycache__

# Unix/Linux/macOS
rm -rf venv
find . -type f -name "*.pyc" -delete
find . -type d -name "__pycache__" -delete

# Recreate environment
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Unix/Linux/macOS
pip install --upgrade pip
pip install -r requirements.txt
```

## Getting Help

If you're still experiencing issues:

1. Check [AWS Service Health Dashboard](https://status.aws.amazon.com/)
2. Review [AWS SAM Documentation](https://docs.aws.amazon.com/serverless-application-model/)
3. Check [GitHub Issues](https://github.com/your-repo/issues)
4. Review CloudWatch Logs for detailed error messages

## Common Error Codes

| Error Code | Meaning | Solution |
|------------|---------|----------|
| `AccessDeniedException` | Insufficient permissions | Check IAM policies |
| `ResourceNotFoundException` | Resource doesn't exist | Verify resource name/ARN |
| `ThrottlingException` | Rate limit exceeded | Implement backoff/retry |
| `ValidationException` | Invalid input | Check request parameters |
| `ServiceUnavailableException` | AWS service issue | Retry or check service health |

---

For more help, see:
- [COMPLETE_DEPLOYMENT_GUIDE.md](COMPLETE_DEPLOYMENT_GUIDE.md)
- [SETUP_GUIDE.md](SETUP_GUIDE.md)
- [Infrastructure README](../infrastructure/README.md)

---

**Last Updated:** March 9, 2026
