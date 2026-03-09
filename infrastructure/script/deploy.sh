#!/bin/bash

# CodeSaathi Platform Deployment Script
# This script deploys the AWS infrastructure using AWS SAM

set -e

ENVIRONMENT=${1:-dev}
REGION=${2:-us-east-1}

echo "=========================================="
echo "CodeSaathi Platform Deployment"
echo "Environment: $ENVIRONMENT"
echo "Region: $REGION"
echo "=========================================="

# Check if AWS CLI is installed
if ! command -v aws &> /dev/null; then
    echo "Error: AWS CLI is not installed. Please install it first."
    exit 1
fi

# Check if SAM CLI is installed
if ! command -v sam &> /dev/null; then
    echo "Error: AWS SAM CLI is not installed. Please install it first."
    exit 1
fi

# Check AWS credentials
echo "Checking AWS credentials..."
aws sts get-caller-identity > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "Error: AWS credentials not configured. Please run 'aws configure'."
    exit 1
fi

echo "AWS credentials verified."

# Build the SAM application
echo "Building SAM application..."
sam build --template-file ../template.yaml

# Deploy the SAM application
echo "Deploying to AWS..."
sam deploy \
    --config-env $ENVIRONMENT \
    --region $REGION \
    --no-fail-on-empty-changeset

echo "=========================================="
echo "Deployment completed successfully!"
echo "=========================================="

# Get stack outputs
echo "Stack Outputs:"
aws cloudformation describe-stacks \
    --stack-name codesaathi-platform-$ENVIRONMENT \
    --region $REGION \
    --query 'Stacks[0].Outputs' \
    --output table

echo ""
echo "Next steps:"
echo "1. Update Google OAuth credentials in Cognito Identity Provider"
echo "2. Configure environment variables for Lambda functions"
echo "3. Test the infrastructure components"
