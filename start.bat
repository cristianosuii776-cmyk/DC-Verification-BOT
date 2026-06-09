@echo off
title Discord Verification Bot - Startup
echo.
echo ========================================
echo Discord Verification Bot - Startup
echo ========================================
echo.

REM Check if .env file exists
if not exist ".env" (
    echo ERROR: .env file not found!
    echo Please copy .env.example to .env and fill in your credentials.
    echo.
    pause
    exit /b 1
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Check if venv exists
if errorlevel 1 (
    echo Virtual environment not found. Running setup...
    call setup.bat
    call venv\Scripts\activate.bat
)

echo.
echo Starting Discord Verification Bot...
echo.
echo ========================================
echo 1. Starting Discord Bot (bot.py)
echo 2. Starting Web Dashboard (dashboard/app.py)
echo ========================================
echo.

REM Start the bot in a new window
start "Discord Bot" python bot.py

REM Wait a moment for the bot to start
timeout /t 2 /nobreak

REM Start the dashboard in a new window
start "Web Dashboard" cmd /k "cd dashboard && python app.py"

echo.
echo ========================================
echo ✓ Bot and Dashboard started!
echo ========================================
echo.
echo Bot: Running in separate window
echo Dashboard: http://localhost:5000
echo.
echo Press Ctrl+C in either window to stop.
echo.
pause
