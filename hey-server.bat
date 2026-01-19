@echo off
cd /d "%~dp0"
call venv\Scripts\activate.bat
echo.
echo ====================================
echo  Hey Claude - Server Start
echo  Stop: Ctrl+C
echo ====================================
echo.
python server.py
