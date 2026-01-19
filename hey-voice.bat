@echo off
cd /d "%~dp0"
call venv\Scripts\activate.bat
echo.
echo ====================================
echo  Hey Claude - Voice Assistant
echo  Wake word: "jarvis"
echo  Stop: Ctrl+C
echo ====================================
echo.
python main.py
