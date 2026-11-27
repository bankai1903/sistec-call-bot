@echo off
title SISTec AI Voice Call Bot - Launcher
echo ===================================================================
echo     Launching SISTec AI Voice Receptionist (Port 8000)
echo ===================================================================
echo.
cd /d "%~dp0"

echo [1/2] Activating Python Virtual Environment...
call .venv\Scripts\activate

echo [2/2] Opening Call Screen in your browser...
start http://localhost:8000

echo.
echo ===================================================================
echo  Call Bot is LIVE!
echo  - Call Screen: http://localhost:8000
echo  - API Health:  http://localhost:8000/api/health
echo ===================================================================
echo.
uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
pause
