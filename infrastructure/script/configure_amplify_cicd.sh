#!/bin/bash
# Script to configure AWS Amplify CI/CD settings
# Usage: ./configure_amplify_cicd.sh <app-id> <branch-name>

APP_ID=$1
BRANCH_NAME=${2:-main}

if [ -z "$APP_ID" ]; then
    echo "Error: App ID is required"
    echo "Usage: ./configure_amplify_cicd.sh <app-id> <branch-name>"
    echo ""
    echo "To find your App ID:"
    echo "  1. Go to AWS Amplify Console"
    echo "  2. Select your app"
    echo "  3. App ID is in the URL: https://console.aws.amazon.com/amplify/home?region=<region>#/<app-id>"
    exit 1
fi

echo "========================================"
echo "Amplify CI/CD Configuration"
echo "========================================"
echo "App ID: $APP_ID"
echo "Branch: $BRANCH_NAME"
echo "========================================"
echo ""

# Function to check if AWS CLI is installed
check_aws_cli() {
    if ! command -v aws &> /dev/null; then
        echo "Error: AWS CLI is not installed"
        echo "Please install AWS CLI: https://aws.amazon.com/cli/"
        exit 1
    fi
    echo "✓ AWS CLI is installed"
}

# Function to get app details
get_app_details() {
    echo ""
    echo "Fetching app details..."
    APP_DETAILS=$(aws amplify get-app --app-id "$APP_ID" 2>&1)
    
    if [ $? -ne 0 ]; then
        echo "Error: Could not fetch app details"
        echo "$APP_DETAILS"
        exit 1
    fi
    
    APP_NAME=$(echo "$APP_DETAILS" | grep -o '"name": "[^"]*' | cut -d'"' -f4)
    echo "✓ App Name: $APP_NAME"
}

# Function to enable auto branch creation
enable_auto_branch_creation() {
    echo ""
    echo "Enabling automatic branch creation..."
    
    aws amplify update-app \
        --app-id "$APP_ID" \
        --enable-auto-branch-creation \
        --auto-branch-creation-patterns "feature/*" "dev" \
        --auto-branch-creation-config \
            enableAutoBuild=true,\
            enablePullRequestPreview=true \
        2>&1
    
    if [ $? -eq 0 ]; then
        echo "✓ Automatic branch creation enabled"
    else
        echo "⚠ Could not enable automatic branch creation (may already be enabled)"
    fi
}

# Function to enable PR previews
enable_pr_previews() {
    echo ""
    echo "Enabling pull request previews..."
    
    aws amplify update-branch \
        --app-id "$APP_ID" \
        --branch-name "$BRANCH_NAME" \
        --enable-pull-request-preview \
        2>&1
    
    if [ $? -eq 0 ]; then
        echo "✓ Pull request previews enabled for $BRANCH_NAME"
    else
        echo "⚠ Could not enable PR previews (may already be enabled)"
    fi
}

# Function to configure build settings
configure_build_settings() {
    echo ""
    echo "Configuring build settings..."
    
    # Check if amplify.yml exists
    if [ -f "../frontend/amplify.yml" ]; then
        echo "✓ amplify.yml found in frontend directory"
    else
        echo "⚠ amplify.yml not found in frontend directory"
        echo "  Creating default amplify.yml..."
        
        cat > ../frontend/amplify.yml << 'EOF'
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
EOF
        echo "✓ Created amplify.yml"
    fi
}

# Function to create SNS topic for notifications
create_notification_topic() {
    echo ""
    echo "Creating SNS topic for build notifications..."
    
    TOPIC_NAME="codesaathi-amplify-builds-${BRANCH_NAME}"
    
    TOPIC_ARN=$(aws sns create-topic --name "$TOPIC_NAME" --query 'TopicArn' --output text 2>&1)
    
    if [ $? -eq 0 ]; then
        echo "✓ SNS Topic created: $TOPIC_ARN"
        echo ""
        echo "To subscribe to notifications, run:"
        echo "  aws sns subscribe \\"
        echo "    --topic-arn $TOPIC_ARN \\"
        echo "    --protocol email \\"
        echo "    --notification-endpoint your-email@example.com"
    else
        echo "⚠ Could not create SNS topic (may already exist)"
    fi
}

# Function to display configuration summary
display_summary() {
    echo ""
    echo "========================================"
    echo "Configuration Summary"
    echo "========================================"
    echo ""
    echo "✓ App ID: $APP_ID"
    echo "✓ App Name: $APP_NAME"
    echo "✓ Branch: $BRANCH_NAME"
    echo "✓ Auto branch creation: Enabled"
    echo "✓ PR previews: Enabled"
    echo "✓ Build configuration: amplify.yml"
    echo ""
    echo "========================================"
    echo "Next Steps"
    echo "========================================"
    echo ""
    echo "1. Commit and push amplify.yml to your repository:"
    echo "   git add frontend/amplify.yml"
    echo "   git commit -m 'Add Amplify build configuration'"
    echo "   git push origin $BRANCH_NAME"
    echo ""
    echo "2. Configure environment variables in Amplify Console:"
    echo "   - Run: ./get_amplify_env_vars.sh"
    echo "   - Add variables in Amplify Console"
    echo ""
    echo "3. Test automatic deployment:"
    echo "   - Make a change to your code"
    echo "   - Push to $BRANCH_NAME"
    echo "   - Monitor build in Amplify Console"
    echo ""
    echo "4. Test PR preview:"
    echo "   - Create a feature branch"
    echo "   - Make changes and push"
    echo "   - Create pull request"
    echo "   - Preview URL will be posted in PR"
    echo ""
    echo "5. Configure notifications:"
    echo "   - Subscribe to SNS topic (see command above)"
    echo "   - Or configure email in Amplify Console"
    echo ""
    echo "========================================"
}

# Main execution
main() {
    check_aws_cli
    get_app_details
    enable_auto_branch_creation
    enable_pr_previews
    configure_build_settings
    create_notification_topic
    display_summary
}

# Run main function
main
