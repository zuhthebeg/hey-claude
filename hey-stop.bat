@echo off
echo ====================================
echo  Hey Claude - Stop All
echo ====================================
echo.

taskkill /f /fi "WINDOWTITLE eq Hey Claude*" 2>nul

echo.
echo [OK] Hey Claude processes stopped.
echo.
pause
