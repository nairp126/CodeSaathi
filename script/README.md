# CodeSaathi Scripts

This directory contains utility scripts for the CodeSaathi platform.

## Environment Variables Auto-Populator

The `update_env.py` script automatically updates your `.env` file with values from CloudFormation stack outputs.

### Usage

**Windows:**
```cmd
script\update_env.bat
```

**Linux/macOS:**
```bash
./script/update_env.sh
```

**Python directly:**
```bash
python script/update_env.py
```

### Options

- `--stack-name NAME` - CloudFormation stack name (default: `codesaathi-platform`)
- `--region REGION` - AWS region (default: `ap-south-1`)
- `--env-file PATH` - Path to .env file (default: `.env`)
- `--help` - Show help message

### Examples

Update .env for a specific stack:
```bash
python script/update_env.py --stack-name codesaathi-platform-dev --region ap-south-1
```

Update a different env file:
```bash
python script/update_env.py --env-file .env.production
```

### What Gets Updated

The script automatically populates these variables from CloudFormation outputs:

- `AWS_ACCOUNT_ID` - Your AWS account ID
- `AWS_REGION` - Deployment region
- `USERS_TABLE` - DynamoDB users table name
- `CONTEXT_TABLE` - DynamoDB context table name
- `QUERIES_TABLE` - DynamoDB queries table name
- `CODE_SAMPLES_BUCKET` - S3 bucket for code samples
- `TRANSLATIONS_BUCKET` - S3 bucket for translations
- `CACHE_ENDPOINT` - ElastiCache Redis endpoint
- `USER_POOL_ID` - Cognito User Pool ID
- `USER_POOL_CLIENT_ID` - Cognito User Pool Client ID
- `COGNITO_DOMAIN` - Cognito domain
- `API_GATEWAY_URL` - API Gateway endpoint URL
- `BEDROCK_REGION` - Bedrock service region

### Automatic Updates

The deployment script (`infrastructure/script/deploy.bat`) automatically runs this script after successful deployment, so your `.env` file stays in sync with your infrastructure.

### Manual Updates

If you need to manually update your `.env` file after deployment:

```bash
cd D:\CodeSaathi
python script/update_env.py
```

## Frontend Environment Variables Auto-Populator

The `update_frontend_env.py` script automatically updates your `frontend/.env` file with values from CloudFormation stack outputs.

### Usage

**Windows:**
```cmd
script\update_frontend_env.bat
```

**Linux/macOS:**
```bash
./script/update_frontend_env.sh
```

**Python directly:**
```bash
python script/update_frontend_env.py
```

### Options

- `--stack-name NAME` - CloudFormation stack name (default: `codesaathi-platform`)
- `--region REGION` - AWS region (default: `ap-south-1`)
- `--env-file PATH` - Path to frontend .env file (default: `frontend/.env`)
- `--help` - Show help message

### Examples

Update frontend/.env for a specific stack:
```bash
python script/update_frontend_env.py --stack-name codesaathi-platform --region ap-south-1
```

Update a different env file:
```bash
python script/update_frontend_env.py --env-file frontend/.env.production
```

### What Gets Created

The script creates `frontend/.env` with these variables:

- `VITE_API_GATEWAY_URL` - API Gateway endpoint URL
- `VITE_COGNITO_USER_POOL_ID` - Cognito User Pool ID
- `VITE_COGNITO_CLIENT_ID` - Cognito User Pool Client ID
- `VITE_AWS_REGION` - AWS region
- `VITE_ENABLE_ANALYTICS` - Analytics feature flag
- `VITE_ENABLE_DEBUG` - Debug mode flag
- `VITE_SUPPORTED_LANGUAGES` - Comma-separated language codes
- `VITE_CACHE_ENABLED` - Cache feature flag
- `VITE_CACHE_TTL` - Cache time-to-live in seconds
- `VITE_DEFAULT_LANGUAGE` - Default UI language
- `VITE_THEME` - UI theme

### Manual Updates

If you need to manually update your `frontend/.env` file after deployment:

```bash
cd D:\CodeSaathi
python script/update_frontend_env.py
```

## Setup Scripts

### setup.bat / setup.sh

Sets up the Python development environment:
- Creates virtual environment
- Installs dependencies
- Configures development tools

**Windows:**
```cmd
script\setup.bat
```

**Linux/macOS:**
```bash
./script/setup.sh
```

## Requirements

- Python 3.11 or higher
- AWS CLI configured with credentials
- boto3 Python package (installed automatically)
