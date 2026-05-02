@echo off
REM Security Threat Detection System - Quick Start Batch Script
REM This script helps set up and run the demo on Windows

setlocal enabledelayedexpansion

echo.
echo ============================================================
echo   Security Threat Detection System - Quick Start
echo ============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.7+ from python.org
    pause
    exit /b 1
)

echo. Python is installed
python --version
echo.

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment
        pause
        exit /b 1
    )
    echo Virtual environment created successfully
    echo.
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)
echo.

REM Install dependencies
echo Installing dependencies...
pip install --upgrade pip >nul 2>&1
pip install flask flask-login werkzeug >nul 2>&1

REM Try to install TensorFlow (optional but recommended)
echo Checking for TensorFlow...
python -c "import tensorflow" >nul 2>&1
if errorlevel 1 (
    echo Installing TensorFlow (this may take a few minutes)...
    pip install tensorflow >nul 2>&1
)

pip install scikit-learn numpy pandas >nul 2>&1

echo.
echo ============================================================
echo   Dependencies installed successfully!
echo ============================================================
echo.

REM Display startup information
echo Starting the application...
echo.
echo Application will run at: http://localhost:5000
echo.
echo Login Credentials:
echo   Username: demo
echo   Password: demo
echo.
echo Press Ctrl+C to stop the server
echo.
echo ============================================================
echo.

REM Run the Flask app
python demo_app.py

pause
