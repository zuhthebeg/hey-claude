@echo off
echo ====================================
echo  Hey Claude - Starting All
echo ====================================
echo.

start "Hey Claude Server" cmd /k "%~dp0hey-server.bat"

timeout /t 3 /nobreak > nul

start "Hey Claude Voice" cmd /k "%~dp0hey-voice.bat"

echo.
echo [OK] Server and Voice Assistant started in separate windows.
echo      Press Ctrl+C in each window to stop.
echo.
