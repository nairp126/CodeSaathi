#!/bin/bash
# CodeSaathi Platform - Frontend Environment Variables Auto-Populator (Unix/Linux/macOS)
# This script updates frontend/.env with CloudFormation stack outputs

set -e

# Default values
STACK_NAME="codesaathi-platform"
REGION="ap-south-1"
ENV_FILE="frontend/.env"

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --stack-name)
            STACK_NAME="$2"
            shift 2
            ;;
        --region)
            REGION="$2"
            shift 2
            ;;
        --env-file)
            ENV_FILE="$2"
            shift 2
            ;;
        --help)
            echo "Usage: update_frontend_env.sh [OPTIONS]"
            echo ""
            echo "Update frontend/.env file with CloudFormation stack outputs"
            echo ""
            echo "Options:"
            echo "  --stack-name NAME    CloudFormation stack name (default: codesaathi-platform)"
            echo "  --region REGION      AWS region (default: ap-south-1)"
            echo "  --env-file PATH      Path to frontend .env file (default: frontend/.env)"
            echo "  --help               Show this help message"
            echo ""
            echo "Examples:"
            echo "  ./update_frontend_env.sh"
            echo "  ./update_frontend_env.sh --stack-name codesaathi-platform --region ap-south-1"
            echo "  ./update_frontend_env.sh --env-file frontend/.env.production"
            exit 0
            ;;
        *)
            echo "Unknown option: $1"
            echo "Use --help for usage information"
            exit 1
            ;;
    esac
done

echo "============================================================"
echo "CodeSaathi - Frontend Environment Auto-Populator"
echo "============================================================"
echo ""
echo "Stack Name: $STACK_NAME"
echo "Region: $REGION"
echo "Env File: $ENV_FILE"
echo ""

# Run the Python script
python3 script/update_frontend_env.py --stack-name "$STACK_NAME" --region "$REGION" --env-file "$ENV_FILE"

if [ $? -ne 0 ]; then
    echo ""
    echo "ERROR: Failed to update frontend environment file"
    exit 1
fi

echo ""
echo "============================================================"
echo "Frontend environment file updated successfully!"
echo "============================================================"
