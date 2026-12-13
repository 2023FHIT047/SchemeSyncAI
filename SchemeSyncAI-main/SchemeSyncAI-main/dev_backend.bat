@echo off
title GovScheme Backend - keep this window open
cd /d "%~dp0backend"
set PYTHON_CMD=python
if exist "%~dp0backend\venv\Scripts\python.exe" set PYTHON_CMD="%~dp0backend\venv\Scripts\python.exe"
if "%PORT%"=="" set PORT=8000

:loop
echo [%time%] Starting Django backend on port %PORT%... (details: dev_backend.log)
echo ================ [%date% %time%] starting runserver ================ >> "%~dp0dev_backend.log"
%PYTHON_CMD% manage.py runserver 127.0.0.1:%PORT% >> "%~dp0dev_backend.log" 2>&1
echo [%time%] Backend stopped - auto-restarting in 3 seconds... (close this window to stop)
echo ================ [%date% %time%] runserver exited, restarting ================ >> "%~dp0dev_backend.log"
ping -n 4 127.0.0.1 >nul
goto loop
