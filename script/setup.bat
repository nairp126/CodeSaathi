@echo off
REM CodeSaathi Platform Setup Script for Windows
REM Sets up Python 3.14 development environment

echo ==========================================
echo CodeSaathi Platform Setup
echo ==========================================

REM Check Python version
echo Checking Python version...
python --version 2>nul | findstr /C:"3.14" >nul
if errorlevel 1 (
    echo Error: Python 3.14 is not installed or not in PATH.
    echo Please install Python 3.14 from python.org
    exit /b 1
)

for /f "tokens=*" %%i in ('python --version') do set PYTHON_VERSION=%%i
echo Found: %PYTHON_VERSION%

REM Create virtual environment
echo Creating virtual environment...
if exist venv (
    echo Virtual environment already exists. Removing...
    rmdir /s /q venv
)

python -m venv venv
echo Virtual environment created.

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install dependencies
echo Installing dependencies...
pip install -r ../requirements.txt

echo.
echo ==========================================
echo Setup completed successfully!
echo ==========================================
echo.
echo To activate the virtual environment:
echo   venv\Scripts\activate
echo.
echo To deactivate:
echo   deactivate
echo.
echo Next steps:
echo 1. Configure AWS credentials: aws configure
echo 2. Deploy infrastructure: cd infrastructure ^&^& deploy.bat dev
echo 3. Start implementing Lambda functions (Task 2)
