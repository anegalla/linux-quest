@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Linux Quest is not set up yet. Run setup.bat first.
    pause
    exit /b 1
)

call ".venv\Scripts\activate.bat"
if errorlevel 1 (
    echo Could not activate the Linux Quest virtual environment.
    pause
    exit /b 1
)

python -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)"
if errorlevel 1 (
    echo Python 3.10 or newer is required. Install Python and run setup.bat.
    pause
    exit /b 1
)

python -c "import PySide6"
if errorlevel 1 (
    echo Required packages are missing. Run setup.bat to install them.
    pause
    exit /b 1
)

python main.py
if errorlevel 1 (
    echo Linux Quest exited with an error. Check the message above or startup-error.log.
    pause
)
endlocal
