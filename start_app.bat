@echo off
cd /d "%~dp0"
if not exist "venv\Scripts\python.exe" (
    echo Virtual environment not found. Please run setup first.
    pause
    exit /b 1
)
echo Starting Intelligent Resume Builder...
"venv\Scripts\python.exe" launcher.py
