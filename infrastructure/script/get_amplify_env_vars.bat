@echo off
REM Script to extract environment variables for AWS Amplify deployment
REM Usage: get_amplify_env_vars.bat [stack-name] [environment]

setlocal enabledelayedexpansion

set STACK_NAME=%1
set ENVIRONMENT=%2

if "%STACK_NAME%"=="" set STACK_NAME=codesaathi-platform-dev
if "%ENVIRONMENT%"=="" set ENVIRONMENT=dev

echo ========================================
echo AWS Amplify Environment Variables
echo ========================================
echo Stack Name: %STACK_NAME%
echo Environment: %ENVIRONMENT%
echo ========================================
echo.

echo Fetching CloudFormation stack outputs...
echo.

REM Get API Gateway URL
echo [1/5] Fetching API Gateway URL...
for /f "delims=" %%i in ('aws cloudformation describe-stacks --stack-name %STACK_NAME% --query "Stacks[0].Outputs[?OutputKey=='ApiGatewayUrl'].OutputValue" --output text 2^>nul') do set API_URL=%%i
if "%API_URL%"=="" (
    echo ERROR: Could not retrieve API Gateway URL
    set API_URL=NOT_FOUND
) else (
    echo SUCCESS: %API_URL%
)
echo.

REM Get Cognito User Pool ID
echo [2/5] Fetching Cognito User Pool ID...
for /f "delims=" %%i in ('aws cloudformation describe-stacks --stack-name %STACK_NAME% --query "Stacks[0].Outputs[?OutputKey=='UserPoolId'].OutputValue" --output text 2^>nul') do set USER_POOL_ID=%%i
if "%USER_POOL_ID%"=="" (
    echo ERROR: Could not retrieve User Pool ID
    set USER_POOL_ID=NOT_FOUND
) else (
    echo SUCCESS: %USER_POOL_ID%
)
echo.

REM Get Cognito Client ID
echo [3/5] Fetching Cognito Client ID...
for /f "delims=" %%i in ('aws cloudformation describe-stacks --stack-name %STACK_NAME% --query "Stacks[0].Outputs[?OutputKey=='UserPoolClientId'].OutputValue" --output text 2^>nul') do set CLIENT_ID=%%i
if "%CLIENT_ID%"=="" (
    echo ERROR: Could not retrieve Client ID
    set CLIENT_ID=NOT_FOUND
) else (
    echo SUCCESS: %CLIENT_ID%
)
echo.

REM Get AWS Region
echo [4/5] Fetching AWS Region...
for /f "delims=" %%i in ('aws configure get region 2^>nul') do set AWS_REGION=%%i
if "%AWS_REGION%"=="" (
    echo WARNING: Could not retrieve region from AWS CLI config, using default
    set AWS_REGION=ap-south-1
) else (
    echo SUCCESS: %AWS_REGION%
)
echo.

REM Get CloudFront URL (if available)
echo [5/5] Fetching CloudFront URL...
for /f "delims=" %%i in ('aws cloudformation describe-stacks --stack-name %STACK_NAME% --query "Stacks[0].Outputs[?OutputKey=='CloudFrontDistributionUrl'].OutputValue" --output text 2^>nul') do set CLOUDFRONT_URL=%%i
if "%CLOUDFRONT_URL%"=="" (
    echo INFO: CloudFront not configured yet
    set CLOUDFRONT_URL=NOT_CONFIGURED
) else (
    echo SUCCESS: %CLOUDFRONT_URL%
)
echo.

echo ========================================
echo Environment Variables for Amplify
echo ========================================
echo.
echo Copy and paste these into AWS Amplify Console:
echo App Settings ^> Environment variables ^> Manage variables
echo.
echo ----------------------------------------
echo VITE_API_BASE_URL=%API_URL%
echo VITE_API_GATEWAY_URL=%API_URL%
echo VITE_COGNITO_USER_POOL_ID=%USER_POOL_ID%
echo VITE_COGNITO_CLIENT_ID=%CLIENT_ID%
echo VITE_COGNITO_REGION=%AWS_REGION%
echo VITE_ENABLE_GOOGLE_AUTH=true
echo VITE_ENABLE_GUEST_MODE=true
echo ----------------------------------------
echo.

REM Save to file
set OUTPUT_FILE=amplify_env_vars_%ENVIRONMENT%.txt
echo VITE_API_BASE_URL=%API_URL% > %OUTPUT_FILE%
echo VITE_API_GATEWAY_URL=%API_URL% >> %OUTPUT_FILE%
echo VITE_COGNITO_USER_POOL_ID=%USER_POOL_ID% >> %OUTPUT_FILE%
echo VITE_COGNITO_CLIENT_ID=%CLIENT_ID% >> %OUTPUT_FILE%
echo VITE_COGNITO_REGION=%AWS_REGION% >> %OUTPUT_FILE%
echo VITE_ENABLE_GOOGLE_AUTH=true >> %OUTPUT_FILE%
echo VITE_ENABLE_GUEST_MODE=true >> %OUTPUT_FILE%

echo Environment variables saved to: %OUTPUT_FILE%
echo.

REM Create .env file for local testing
set LOCAL_ENV_FILE=..\frontend\.env.%ENVIRONMENT%
echo # Auto-generated environment variables for %ENVIRONMENT% > %LOCAL_ENV_FILE%
echo # Generated on %date% at %time% >> %LOCAL_ENV_FILE%
echo VITE_API_BASE_URL=%API_URL% >> %LOCAL_ENV_FILE%
echo VITE_API_GATEWAY_URL=%API_URL% >> %LOCAL_ENV_FILE%
echo VITE_COGNITO_USER_POOL_ID=%USER_POOL_ID% >> %LOCAL_ENV_FILE%
echo VITE_COGNITO_CLIENT_ID=%CLIENT_ID% >> %LOCAL_ENV_FILE%
echo VITE_COGNITO_REGION=%AWS_REGION% >> %LOCAL_ENV_FILE%
echo VITE_ENABLE_GOOGLE_AUTH=true >> %LOCAL_ENV_FILE%
echo VITE_ENABLE_GUEST_MODE=true >> %LOCAL_ENV_FILE%

echo Local .env file created: %LOCAL_ENV_FILE%
echo.

echo ========================================
echo Next Steps:
echo ========================================
echo 1. Go to AWS Amplify Console
echo 2. Navigate to your app ^> App settings ^> Environment variables
echo 3. Click "Manage variables"
echo 4. Add each variable listed above
echo 5. Click "Save"
echo 6. Trigger a new deployment or wait for next git push
echo ========================================
echo.

endlocal
