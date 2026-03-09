@echo off
REM CodeSaathi Platform Deployment Script for Windows
REM This script deploys the AWS infrastructure using AWS SAM

setlocal enabledelayedexpansion

REM Get parameters or use defaults
set ENVIRONMENT=%1
set REGION=%2

if "%ENVIRONMENT%"=="" set ENVIRONMENT=dev
if "%REGION%"=="" set REGION=us-east-1

echo ==========================================
echo CodeSaathi Platform Deployment
echo Environment: %ENVIRONMENT%
echo Region: %REGION%
echo ==========================================

REM Check if AWS CLI is installed
where aws >nul 2>nul
if errorlevel 1 (
    echo Error: AWS CLI is not installed. Please install it first.
    echo Download from: https://aws.amazon.com/cli/
    exit /b 1
)

REM Check if SAM CLI is installed
where sam >nul 2>nul
if errorlevel 1 (
    echo Error: AWS SAM CLI is not installed. Please install it first.
    echo Download from: https://docs.aws.amazon.com/serverless-application-model/
    exit /b 1
)

REM Check AWS credentials
echo Checking AWS credentials...
aws sts get-caller-identity >nul 2>nul
if errorlevel 1 (
    echo Error: AWS credentials not configured. Please run 'aws configure'.
    exit /b 1
)

echo AWS credentials verified.

REM Build the SAM application
echo Building SAM application...
sam build --template-file ../template.yaml
if errorlevel 1 (
    echo Error: SAM build failed.
    exit /b 1
)

REM Deploy the SAM application
echo Deploying to AWS...
sam deploy --config-env %ENVIRONMENT% --region %REGION% --no-fail-on-empty-changeset
if errorlevel 1 (
    echo Error: SAM deployment failed.
    exit /b 1
)

echo ==========================================
echo Deployment completed successfully!
echo ==========================================

REM Get stack outputs
echo Stack Outputs:
aws cloudformation describe-stacks --stack-name codesaathi-platform-%ENVIRONMENT% --region %REGION% --query "Stacks[0].Outputs" --output table

REM Update .env file with stack outputs
echo.
echo Updating .env file with stack outputs...
python ..\script\update_env.py --stack-name codesaathi-platform-%ENVIRONMENT% --region %REGION% --env-file ..\.env
if errorlevel 1 (
    echo Warning: Failed to update .env file. You may need to update it manually.
) else (
    echo .env file updated successfully!
)

echo.
echo Next steps:
echo 1. Update Google OAuth credentials in Cognito Identity Provider
echo 2. Review updated .env file
echo 3. Test the infrastructure components
echo.
echo To view detailed stack information:
echo   aws cloudformation describe-stacks --stack-name codesaathi-platform-%ENVIRONMENT% --region %REGION%
echo.
echo To view stack resources:
echo   aws cloudformation list-stack-resources --stack-name codesaathi-platform-%ENVIRONMENT% --region %REGION%

endlocal
