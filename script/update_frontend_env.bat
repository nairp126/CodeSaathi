@echo off
REM CodeSaathi Platform - Frontend Environment Variables Auto-Populator (Windows)
REM This script updates frontend/.env with CloudFormation stack outputs

setlocal enabledelayedexpansion

REM Default values
set STACK_NAME=codesaathi-platform
set REGION=ap-south-1
set ENV_FILE=frontend/.env

REM Parse command line arguments
:parse_args
if "%~1"=="" goto run_script
if /i "%~1"=="--stack-name" (
    set STACK_NAME=%~2
    shift
    shift
    goto parse_args
)
if /i "%~1"=="--region" (
    set REGION=%~2
    shift
    shift
    goto parse_args
)
if /i "%~1"=="--env-file" (
    set ENV_FILE=%~2
    shift
    shift
    goto parse_args
)
if /i "%~1"=="--help" (
    goto show_help
)
shift
goto parse_args

:show_help
echo Usage: update_frontend_env.bat [OPTIONS]
echo.
echo Update frontend/.env file with CloudFormation stack outputs
echo.
echo Options:
echo   --stack-name NAME    CloudFormation stack name (default: codesaathi-platform)
echo   --region REGION      AWS region (default: ap-south-1)
echo   --env-file PATH      Path to frontend .env file (default: frontend/.env)
echo   --help               Show this help message
echo.
echo Examples:
echo   update_frontend_env.bat
echo   update_frontend_env.bat --stack-name codesaathi-platform --region ap-south-1
echo   update_frontend_env.bat --env-file frontend/.env.production
goto :eof

:run_script
echo ============================================================
echo CodeSaathi - Frontend Environment Auto-Populator
echo ============================================================
echo.
echo Stack Name: %STACK_NAME%
echo Region: %REGION%
echo Env File: %ENV_FILE%
echo.

REM Run the Python script
python script\update_frontend_env.py --stack-name %STACK_NAME% --region %REGION% --env-file %ENV_FILE%

if %ERRORLEVEL% neq 0 (
    echo.
    echo ERROR: Failed to update frontend environment file
    exit /b 1
)

echo.
echo ============================================================
echo Frontend environment file updated successfully!
echo ============================================================

endlocal
