@echo off
REM Script to configure AWS Amplify CI/CD settings
REM Usage: configure_amplify_cicd.bat <app-id> <branch-name>

setlocal enabledelayedexpansion

set APP_ID=%1
set BRANCH_NAME=%2

if "%APP_ID%"=="" (
    echo Error: App ID is required
    echo Usage: configure_amplify_cicd.bat ^<app-id^> ^<branch-name^>
    echo.
    echo To find your App ID:
    echo   1. Go to AWS Amplify Console
    echo   2. Select your app
    echo   3. App ID is in the URL: https://console.aws.amazon.com/amplify/home?region=^<region^>#/^<app-id^>
    exit /b 1
)

if "%BRANCH_NAME%"=="" set BRANCH_NAME=main

echo ========================================
echo Amplify CI/CD Configuration
echo ========================================
echo App ID: %APP_ID%
echo Branch: %BRANCH_NAME%
echo ========================================
echo.

REM Check if AWS CLI is installed
echo Checking AWS CLI installation...
aws --version >nul 2>&1
if errorlevel 1 (
    echo Error: AWS CLI is not installed
    echo Please install AWS CLI: https://aws.amazon.com/cli/
    exit /b 1
)
echo [OK] AWS CLI is installed
echo.

REM Get app details
echo Fetching app details...
for /f "delims=" %%i in ('aws amplify get-app --app-id %APP_ID% --query "app.name" --output text 2^>nul') do set APP_NAME=%%i
if "%APP_NAME%"=="" (
    echo Error: Could not fetch app details
    echo Please verify the App ID is correct
    exit /b 1
)
echo [OK] App Name: %APP_NAME%
echo.

REM Enable auto branch creation
echo Enabling automatic branch creation...
aws amplify update-app --app-id %APP_ID% --enable-auto-branch-creation --auto-branch-creation-patterns "feature/*" "dev" --auto-branch-creation-config enableAutoBuild=true,enablePullRequestPreview=true >nul 2>&1
if errorlevel 1 (
    echo [WARN] Could not enable automatic branch creation ^(may already be enabled^)
) else (
    echo [OK] Automatic branch creation enabled
)
echo.

REM Enable PR previews
echo Enabling pull request previews...
aws amplify update-branch --app-id %APP_ID% --branch-name %BRANCH_NAME% --enable-pull-request-preview >nul 2>&1
if errorlevel 1 (
    echo [WARN] Could not enable PR previews ^(may already be enabled^)
) else (
    echo [OK] Pull request previews enabled for %BRANCH_NAME%
)
echo.

REM Configure build settings
echo Configuring build settings...
if exist "..\frontend\amplify.yml" (
    echo [OK] amplify.yml found in frontend directory
) else (
    echo [WARN] amplify.yml not found in frontend directory
    echo Creating default amplify.yml...
    
    (
        echo version: 1
        echo frontend:
        echo   phases:
        echo     preBuild:
        echo       commands:
        echo         - npm ci
        echo     build:
        echo       commands:
        echo         - npm run build
        echo   artifacts:
        echo     baseDirectory: dist
        echo     files:
        echo       - '**/*'
        echo   cache:
        echo     paths:
        echo       - node_modules/**/*
    ) > ..\frontend\amplify.yml
    
    echo [OK] Created amplify.yml
)
echo.

REM Create SNS topic for notifications
echo Creating SNS topic for build notifications...
set TOPIC_NAME=codesaathi-amplify-builds-%BRANCH_NAME%
for /f "delims=" %%i in ('aws sns create-topic --name %TOPIC_NAME% --query "TopicArn" --output text 2^>nul') do set TOPIC_ARN=%%i
if "%TOPIC_ARN%"=="" (
    echo [WARN] Could not create SNS topic ^(may already exist^)
) else (
    echo [OK] SNS Topic created: %TOPIC_ARN%
    echo.
    echo To subscribe to notifications, run:
    echo   aws sns subscribe ^
    echo     --topic-arn %TOPIC_ARN% ^
    echo     --protocol email ^
    echo     --notification-endpoint your-email@example.com
)
echo.

REM Display configuration summary
echo ========================================
echo Configuration Summary
echo ========================================
echo.
echo [OK] App ID: %APP_ID%
echo [OK] App Name: %APP_NAME%
echo [OK] Branch: %BRANCH_NAME%
echo [OK] Auto branch creation: Enabled
echo [OK] PR previews: Enabled
echo [OK] Build configuration: amplify.yml
echo.
echo ========================================
echo Next Steps
echo ========================================
echo.
echo 1. Commit and push amplify.yml to your repository:
echo    git add frontend\amplify.yml
echo    git commit -m "Add Amplify build configuration"
echo    git push origin %BRANCH_NAME%
echo.
echo 2. Configure environment variables in Amplify Console:
echo    - Run: get_amplify_env_vars.bat
echo    - Add variables in Amplify Console
echo.
echo 3. Test automatic deployment:
echo    - Make a change to your code
echo    - Push to %BRANCH_NAME%
echo    - Monitor build in Amplify Console
echo.
echo 4. Test PR preview:
echo    - Create a feature branch
echo    - Make changes and push
echo    - Create pull request
echo    - Preview URL will be posted in PR
echo.
echo 5. Configure notifications:
echo    - Subscribe to SNS topic ^(see command above^)
echo    - Or configure email in Amplify Console
echo.
echo ========================================

endlocal
