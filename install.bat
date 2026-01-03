@echo off
echo ====================================
echo Hey Claude Voice Assistant Setup
echo ====================================
echo.

REM Check Python version
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed.
    echo Please install Python 3.8 or higher: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/6] Checking Python version...
python --version

REM Create virtual environment
echo.
echo [2/6] Creating virtual environment...
if not exist "venv" (
    python -m venv venv
    echo Virtual environment created
) else (
    echo Virtual environment already exists
)

REM Activate virtual environment
echo.
echo [3/6] Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo.
echo [4/6] Upgrading pip...
python -m pip install --upgrade pip

REM Install dependencies
echo.
echo [5/6] Installing packages...
echo (This may take 5-10 minutes on first run)
echo.

pip install -r requirements.txt

if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Package installation failed.
    echo Please check requirements.txt and try again.
    pause
    exit /b 1
)

REM Create directories
echo.
echo [6/6] Creating directories...
if not exist "models" mkdir models
if not exist "temp" mkdir temp
if not exist "assets" mkdir assets
if not exist "logs" mkdir logs

echo Directories created

echo.
echo ====================================
echo Installation Complete!
echo ====================================
echo.
echo Next steps:
echo   1. Check Claude CLI: claude --version
echo   2. Login to Claude: claude auth status
echo.
echo To run:
echo   Double-click run.bat or use:
echo     venv\Scripts\activate.bat
echo     python main.py
echo.
echo [Note]
echo - Add assets\activation.wav for custom wake sound
echo - Adjust WAKE_WORD_THRESHOLD in main.py if needed
echo.

pause
