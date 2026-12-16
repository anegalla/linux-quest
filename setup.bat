@echo off
setlocal
cd /d "%~dp0"

where py >nul 2>nul
if not errorlevel 1 (
    set "PYTHON=py -3"
    goto CHECK_PYTHON
)

where python >nul 2>nul
if errorlevel 1 (
    echo Python was not found. Install Python 3.10 or newer, then rerun setup.bat.
    pause
    exit /b 1
)
set "PYTHON=python"

:CHECK_PYTHON
%PYTHON% -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)"
if errorlevel 1 (
    echo Python 3.10 or newer is required.
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo Creating the project virtual environment...
    %PYTHON% -m venv .venv
    if errorlevel 1 (
        echo Could not create the virtual environment.
        pause
        exit /b 1
    )
)

call ".venv\Scripts\activate.bat"
if errorlevel 1 (
    echo Could not activate the virtual environment.
    pause
    exit /b 1
)

echo Installing Linux Quest dependencies...
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo Dependency installation failed. Check your internet connection and try again.
    pause
    exit /b 1
)

if not exist "main.py" (
    echo main.py is missing from this project directory.
    pause
    exit /b 1
)

echo Preparing the local Linux Quest database...
python -c "from config.settings import AppSettings; from database.repository import Database; s=AppSettings(); Database(s.database_path).migrate(); print('Database ready:', s.database_path)"
if errorlevel 1 (
    echo Database preparation failed. No existing database was deleted.
    pause
    exit /b 1
)

python -c "import main; import ui.main_window; import terminal.shell"
if errorlevel 1 (
    echo Application import check failed.
    pause
    exit /b 1
)

echo Setup complete. Double-click run.bat to start Linux Quest.
pause
endlocal
