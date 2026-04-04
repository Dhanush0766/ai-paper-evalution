@echo off
echo ===================================================
echo     Starting FAT Exam AI Grading System...
echo ===================================================

:: Navigate to the script's directory (Project Root)
cd /d "%~dp0"

:: 1. Start the Frontend Server in a new window
echo Starting Frontend Server on port 8000...
start cmd /k "cd frontend && python -m http.server 8000"

:: 2. Start the Backend Flask Server
echo Activating Virtual Environment and starting Backend...
cd backend
if exist "..\venv\Scripts\activate.bat" (
    call "..\venv\Scripts\activate.bat"
) else (
    echo [Warning] Virtual environment not found at ..\venv. Attempting to run globally...
)
python app.py

pause
