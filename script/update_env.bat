@echo off
REM CodeSaathi Platform - Update .env from CloudFormation
REM Windows wrapper for update_env.py

setlocal

set STACK_NAME=codesaathi-platform
set REGION=ap-south-1
set ENV_FILE=.env

REM Parse command line arguments
:parse_args
if "%~1"=="" goto run_script
if "%~1"=="--stack-name" (
    set STACK_NAME=%~2
    shift
    shift
    goto parse_args
)
if "%~1"=="--region" (
    set REGION=%~2
    shift
    shift
    goto parse_args
)
if "%~1"=="--env-file" (
    set ENV_FILE=%~2
    shift
    shift
    goto parse_args
)
if "%~1"=="--help" (
    echo Usage: update_env.bat [options]
    echo.
    echo Options:
    echo   --stack-name NAME    CloudFormation stack name (default: codesaathi-platform)
    echo   --region REGION      AWS region (default: ap-south-1)
    echo   --env-file PATH      Path to .env file (default: .env)
    echo   --help               Show this help message
    exit /b 0
)
shift
goto parse_args

:run_script
REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    exit /b 1
)

REM Run the Python script
python "%~dp0update_env.py" --stack-name %STACK_NAME% --region %REGION% --env-file %ENV_FILE%

endlocal
