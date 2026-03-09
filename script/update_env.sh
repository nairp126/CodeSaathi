#!/bin/bash
# CodeSaathi Platform - Update .env from CloudFormation
# Unix/Linux/macOS wrapper for update_env.py

set -e

# Default values
STACK_NAME="codesaathi-platform"
REGION="ap-south-1"
ENV_FILE=".env"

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
            echo "Usage: update_env.sh [options]"
            echo ""
            echo "Options:"
            echo "  --stack-name NAME    CloudFormation stack name (default: codesaathi-platform)"
            echo "  --region REGION      AWS region (default: ap-south-1)"
            echo "  --env-file PATH      Path to .env file (default: .env)"
            echo "  --help               Show this help message"
            exit 0
            ;;
        *)
            echo "Unknown option: $1"
            echo "Use --help for usage information"
            exit 1
            ;;
    esac
done

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed or not in PATH"
    exit 1
fi

# Get script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Run the Python script
python3 "$SCRIPT_DIR/update_env.py" --stack-name "$STACK_NAME" --region "$REGION" --env-file "$ENV_FILE"
