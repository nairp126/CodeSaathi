#!/bin/bash
# Script to extract environment variables for AWS Amplify deployment
# Usage: ./get_amplify_env_vars.sh [stack-name] [environment]

STACK_NAME=${1:-codesaathi-platform-dev}
ENVIRONMENT=${2:-dev}

echo "========================================"
echo "AWS Amplify Environment Variables"
echo "========================================"
echo "Stack Name: $STACK_NAME"
echo "Environment: $ENVIRONMENT"
echo "========================================"
echo ""

echo "Fetching CloudFormation stack outputs..."
echo ""

# Get API Gateway URL
echo "[1/5] Fetching API Gateway URL..."
API_URL=$(aws cloudformation describe-stacks \
    --stack-name "$STACK_NAME" \
    --query "Stacks[0].Outputs[?OutputKey=='ApiGatewayUrl'].OutputValue" \
    --output text 2>/dev/null)

if [ -z "$API_URL" ]; then
    echo "ERROR: Could not retrieve API Gateway URL"
    API_URL="NOT_FOUND"
else
    echo "SUCCESS: $API_URL"
fi
echo ""

# Get Cognito User Pool ID
echo "[2/5] Fetching Cognito User Pool ID..."
USER_POOL_ID=$(aws cloudformation describe-stacks \
    --stack-name "$STACK_NAME" \
    --query "Stacks[0].Outputs[?OutputKey=='UserPoolId'].OutputValue" \
    --output text 2>/dev/null)

if [ -z "$USER_POOL_ID" ]; then
    echo "ERROR: Could not retrieve User Pool ID"
    USER_POOL_ID="NOT_FOUND"
else
    echo "SUCCESS: $USER_POOL_ID"
fi
echo ""

# Get Cognito Client ID
echo "[3/5] Fetching Cognito Client ID..."
CLIENT_ID=$(aws cloudformation describe-stacks \
    --stack-name "$STACK_NAME" \
    --query "Stacks[0].Outputs[?OutputKey=='UserPoolClientId'].OutputValue" \
    --output text 2>/dev/null)

if [ -z "$CLIENT_ID" ]; then
    echo "ERROR: Could not retrieve Client ID"
    CLIENT_ID="NOT_FOUND"
else
    echo "SUCCESS: $CLIENT_ID"
fi
echo ""

# Get AWS Region
echo "[4/5] Fetching AWS Region..."
AWS_REGION=$(aws configure get region 2>/dev/null)

if [ -z "$AWS_REGION" ]; then
    echo "WARNING: Could not retrieve region from AWS CLI config, using default"
    AWS_REGION="ap-south-1"
else
    echo "SUCCESS: $AWS_REGION"
fi
echo ""

# Get CloudFront URL (if available)
echo "[5/5] Fetching CloudFront URL..."
CLOUDFRONT_URL=$(aws cloudformation describe-stacks \
    --stack-name "$STACK_NAME" \
    --query "Stacks[0].Outputs[?OutputKey=='CloudFrontDistributionUrl'].OutputValue" \
    --output text 2>/dev/null)

if [ -z "$CLOUDFRONT_URL" ]; then
    echo "INFO: CloudFront not configured yet"
    CLOUDFRONT_URL="NOT_CONFIGURED"
else
    echo "SUCCESS: $CLOUDFRONT_URL"
fi
echo ""

echo "========================================"
echo "Environment Variables for Amplify"
echo "========================================"
echo ""
echo "Copy and paste these into AWS Amplify Console:"
echo "App Settings > Environment variables > Manage variables"
echo ""
echo "----------------------------------------"
echo "VITE_API_BASE_URL=$API_URL"
echo "VITE_API_GATEWAY_URL=$API_URL"
echo "VITE_COGNITO_USER_POOL_ID=$USER_POOL_ID"
echo "VITE_COGNITO_CLIENT_ID=$CLIENT_ID"
echo "VITE_COGNITO_REGION=$AWS_REGION"
echo "VITE_ENABLE_GOOGLE_AUTH=true"
echo "VITE_ENABLE_GUEST_MODE=true"
echo "----------------------------------------"
echo ""

# Save to file
OUTPUT_FILE="amplify_env_vars_${ENVIRONMENT}.txt"
cat > "$OUTPUT_FILE" << EOF
VITE_API_BASE_URL=$API_URL
VITE_API_GATEWAY_URL=$API_URL
VITE_COGNITO_USER_POOL_ID=$USER_POOL_ID
VITE_COGNITO_CLIENT_ID=$CLIENT_ID
VITE_COGNITO_REGION=$AWS_REGION
VITE_ENABLE_GOOGLE_AUTH=true
VITE_ENABLE_GUEST_MODE=true
EOF

echo "Environment variables saved to: $OUTPUT_FILE"
echo ""

# Create .env file for local testing
LOCAL_ENV_FILE="../frontend/.env.${ENVIRONMENT}"
cat > "$LOCAL_ENV_FILE" << EOF
# Auto-generated environment variables for $ENVIRONMENT
# Generated on $(date)
VITE_API_BASE_URL=$API_URL
VITE_API_GATEWAY_URL=$API_URL
VITE_COGNITO_USER_POOL_ID=$USER_POOL_ID
VITE_COGNITO_CLIENT_ID=$CLIENT_ID
VITE_COGNITO_REGION=$AWS_REGION
VITE_ENABLE_GOOGLE_AUTH=true
VITE_ENABLE_GUEST_MODE=true
EOF

echo "Local .env file created: $LOCAL_ENV_FILE"
echo ""

echo "========================================"
echo "Next Steps:"
echo "========================================"
echo "1. Go to AWS Amplify Console"
echo "2. Navigate to your app > App settings > Environment variables"
echo "3. Click 'Manage variables'"
echo "4. Add each variable listed above"
echo "5. Click 'Save'"
echo "6. Trigger a new deployment or wait for next git push"
echo "========================================"
echo ""
