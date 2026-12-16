# Development guide

## Requirements

- Windows 10/11 development environment
- Python 3.10 or later
- Git
- Internet access for the first dependency installation

Real WSL access is not required. Current WSL support is detection-only.

## Set up

```powershell
.\setup.bat
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

`setup.bat` creates/reuses `.venv`, installs runtime requirements, migrates the user database under `%USERPROFILE%\LinuxQuest\`, and checks imports. It does not remove existing user data.

## Run and test

```powershell
.\run.bat
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m compileall -q main.py config database learning missions simulator terminal ui tests
```

Tests use temporary SQLite databases. Do not copy a personal database into the repository.

## Build the Windows executable

```powershell
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --distpath release-icon --workpath build-icon packaging\LinuxQuest.spec
```

The one-folder build is written to `release-icon\LinuxQuest\`; keep the adjacent `_internal` directory. Build output is intentionally ignored by Git and should be attached to a GitHub Release rather than committed to the source repository.

## Application data and safety

The app's profile database is stored at `%USERPROFILE%\LinuxQuest\linuxquest.sqlite3`. The terminal works against its virtual filesystem and must never pass simulated commands to a Windows shell or a real Linux shell. Tests must use temporary profiles/filesystems.

## Continuous integration

The GitHub Actions workflow uses `windows-latest`, installs `requirements-dev.txt`, compiles the source, and runs pytest. WSL-specific behavior is not covered because the app does not currently implement a real WSL session.
