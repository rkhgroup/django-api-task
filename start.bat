@echo off
setlocal enabledelayedexpansion

REM Go to project folder (where this .bat lives)
cd /d "%~dp0"

REM Log file
set LOG=start.log
echo ==== START %date% %time% ====>>"%LOG%"

REM Find Python
where python >nul 2>&1
if errorlevel 1 (
    where py >nul 2>&1
    if errorlevel 1 (
        echo [FATAL] Python not found. Install Python 3.11+ and retry.>>"%LOG%"
        echo Python not found. Install Python 3.11+ and retry.
        pause
        exit /b 1
    )
    set "PY=py -3"
) else (
    set "PY=python"
)

REM Create venv if missing
if not exist ".venv\Scripts\python.exe" (
    echo [INFO] Creating venv...
    %PY% -m venv .venv >>"%LOG%" 2>&1
    if errorlevel 1 (
        echo [ERR] Failed to create venv. See %LOG%.
        pause
        exit /b 1
    )
)

REM Activate venv in this shell
call .venv\Scripts\activate.bat
if errorlevel 1 (
    echo [ERR] Failed to activate venv. See %LOG%.
    pause
    exit /b 1
)

REM Install requirements (also requests for GUI)
echo [INFO] Installing requirements... (see %LOG%)
python -m pip install --upgrade pip >>"%LOG%" 2>&1
pip install -r requirements.txt >>"%LOG%" 2>&1
pip install requests >>"%LOG%" 2>&1
if errorlevel 1 (
    echo [ERR] pip install failed. See %LOG%.
    pause
    exit /b 1
)

REM Make and apply migrations
echo [INFO] Making app migrations...
python manage.py makemigrations tasks >>"%LOG%" 2>&1

echo [INFO] Applying migrations...
python manage.py migrate >>"%LOG%" 2>&1
if errorlevel 1 (
    echo [ERR] migrate failed. See %LOG%.
    pause
    exit /b 1
)

REM Start GUI without console (pythonw) if exists
if exist "task_api_gui.py" (
    echo [INFO] Starting GUI...
    if exist ".venv\Scripts\pythonw.exe" (
        start "Tasks GUI" ".venv\Scripts\pythonw.exe" task_api_gui.py
    ) else (
        start "Tasks GUI" ".venv\Scripts\python.exe" task_api_gui.py
    )
)

REM Start Django server in new window with console visible
echo [INFO] Starting Django server at http://127.0.0.1:8000/  (log in %LOG%)
start "Django Server" cmd /k call ".venv\Scripts\activate.bat" ^& python manage.py runserver

echo [OK] Launched. Logs: %LOG%
pause
