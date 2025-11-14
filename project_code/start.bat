@echo off
echo ============================================
echo    Smart Study Scheduler - Quick Start
echo ============================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

echo Python found. Checking dependencies...

REM Install dependencies if needed
echo Installing required Python packages...
pip install Flask==2.2.5 Flask-SQLAlchemy==3.0.5 Flask-Cors==4.0.1 Flask-APScheduler==1.13.1 python-dotenv==1.0.0 pywebpush==1.13.0 cryptography==40.0.2 mysql-connector-python==8.1.0 torch numpy scikit-learn

if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    echo Try running: pip install --upgrade pip
    pause
    exit /b 1
)

REM Check if .env file exists
if not exist ".env" (
    echo.
    echo Setting up environment file...
    copy .env.example .env
    echo.
    echo IMPORTANT: Please edit .env file and set your MySQL password
    echo File location: %CD%\.env
    echo.
    pause
)

REM Train ML model
echo.
echo Training machine learning model...
python backend\model\train_model.py

if errorlevel 1 (
    echo WARNING: ML model training failed. App will still work.
    echo You can train it later with: python backend\model\train_model.py
)

echo.
echo ============================================
echo Starting Smart Study Scheduler...
echo ============================================
echo.
echo Application will be available at: http://127.0.0.1:5000
echo Press Ctrl+C to stop the server
echo.

REM Start the application
python backend\app.py

pause