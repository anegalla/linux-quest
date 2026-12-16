# Linux Quest

Linux Quest is a Windows desktop learning app for people starting with Linux. It combines short, ordered lessons with an isolated simulated terminal and practical filesystem missions, so learners can practise without running commands on their Windows machine.

> **Development status:** version 0.1.0. This is an early development release, not a 1.0 stable product.

## Features

- **Interactive lessons and learning paths:** five beginner lessons across two levels. Lessons require the related simulator practice before completion credit is awarded.
- **Simulated Linux terminal:** an isolated virtual filesystem supporting `pwd`, `ls`, `cd`, `mkdir`, `touch`, `cat`, `rm`, `cp`, `mv`, `chmod`, `echo`, `grep`, `wc`, `whoami`, `history`, and `help`; supports `>`/`>>` redirection and `;`/`&&` chaining. It does not execute Windows or Linux processes.
- **Practice Lab:** three missions with objectives, hints, filesystem-based verification, and one-time rewards.
- **Progression:** SQLite-backed lesson and mission progress, XP, levels, achievements, settings, and simulated filesystem state.
- **Command reference:** in-app command help and shortcuts to practise.
- **WSL availability detection:** Settings can report whether WSL and a distribution are available. **The app does not open a real WSL terminal or execute commands in WSL.**
- **Windows packaging:** a PyInstaller one-folder build can be created with the included penguin icon.

## Technology

- Python 3.10+
- PySide6 (Qt) desktop UI
- SQLite for persistent profile and progression data
- Pytest for automated tests
- PyInstaller for the optional Windows executable
- Optional WSL detection through Windows' `wsl.exe`

## Installation and launch

### Windows source setup

1. Install Git and Python 3.10 or later. Make sure the Python launcher (`py`) or `python` is available on `PATH`.
2. In PowerShell, clone the repository and change into the new project folder:

   ```powershell
   git clone https://github.com/anegalla/linux-quest.git
   Set-Location .\linux-quest
   ```

3. Run `setup.bat` once. It creates `.venv`, installs the runtime requirements, prepares the user database, and checks imports.
4. Run `run.bat` to start Linux Quest.

The persistent database and user data live under `%USERPROFILE%\LinuxQuest\`; they are not stored in the repository. Setup does not delete existing progress.

### Run from PowerShell

Run these commands from the repository root—the `linux-quest` folder created by `git clone`:

```powershell
.\.venv\Scripts\python.exe main.py
```

### Windows executable

The repository does not include a prebuilt executable. If you have created a local one-folder build, run `release-icon\LinuxQuest\LinuxQuest.exe` and keep its adjacent `_internal` directory. Generated executables are excluded from Git. A verified distributable can be published separately as a GitHub Release asset.

To rebuild it, first run PowerShell from the repository root, then install the development dependencies and build:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --distpath release-icon --workpath build-icon packaging\LinuxQuest.spec
```

## Using the simulated terminal

Choose **Terminal** from the sidebar and enter commands. For example:

```text
pwd
ls
mkdir test_project
cd test_project
touch hello.txt
echo "Hello Linux" > hello.txt
cat hello.txt
```

The simulator stores its files in the Linux Quest profile and restores them on the next launch. Paths are confined to the virtual filesystem. Unsupported features such as pipes, package managers, and real process execution are not implemented.

## WSL

WSL is optional and is not required for lessons or simulator use. The current app only detects WSL availability; it does not connect to a distribution or run real Linux commands. If you want to install WSL independently, follow Microsoft's [official WSL installation guide](https://learn.microsoft.com/windows/wsl/install). Installing WSL changes Windows configuration; Linux Quest will not do that for you.

## Project structure

```text
assets/                  Application icons and source artwork
config/                  Application settings and user-data path
database/                SQLite repository and schema migrations
learning/                Lesson content and completion validation
missions/                Mission objectives and result validation
packaging/               PyInstaller build specification
simulator/               Isolated virtual filesystem
terminal/                Simulated command interpreter
tests/                   Database, filesystem, terminal, mission, and UI tests
ui/                      PySide6 pages and application navigation
.github/workflows/       Continuous integration
main.py                  Application entry point
requirements.txt         Runtime dependencies
requirements-dev.txt     Test and packaging dependencies
setup.bat, run.bat       Windows setup and launch scripts
```

## Development and testing

See [DEVELOPMENT.md](DEVELOPMENT.md) for environment setup, tests, and packaging.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
```

The current verified suite has 18 passing tests. WSL is not available in all development environments; WSL integration is not implemented and is not claimed as tested. See [TEST_REPORT.md](TEST_REPORT.md) for verification details and known limitations.

## Roadmap

### Implemented in 0.1.0

- Desktop shell, dashboard, learning pages, terminal simulator, command reference, Practice Lab, progress, and settings
- Five lessons and three filesystem-validated missions
- Persistent XP, achievements, settings, and simulator files
- Basic owner permission model and Windows launch scripts

### Planned

- Expand the Linux curriculum and simulated command coverage
- Extend Unix ownership, groups, and permission semantics
- Add optional, clearly separated real WSL sessions
- Add backup/restore and broader cross-version Windows validation
- Consider installer packaging after stability testing

## Contributing

Contributions and issue reports are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request. Linux Quest is distributed under the MIT License; see the License section below.

## License

Linux Quest is distributed under the [MIT License](LICENSE). It permits use, modification, and redistribution, including commercial use, provided the copyright and license notice are preserved. The software is provided without warranty.
