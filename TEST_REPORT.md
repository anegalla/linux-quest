# Linux Quest Test Report

Version: 0.1.0

Tested: 2026-12-16
Environment: Windows 11, Python 3.12.10, project virtual environment

## Results

| Area | Result | Evidence |
|---|---|---|
| Python/dependencies | Passed | Python 3.12.10; PySide6 6.12.1; PyInstaller 6.22.3; pytest 8.4.2 installed; `setup.bat` completed |
| Source imports/syntax | Passed | Project import analysis found no unresolved imports; changed Python modules pass syntax compilation |
| SQLite schema/migrations | Passed | Fresh temporary database creates tables; repeated migration succeeds |
| XP/progress persistence | Passed | Tests close/reopen a separate test database and verify XP, lesson, and mission state |
| Terminal commands | Passed | Automated command tests cover navigation, create/read/write, redirection, chaining, copying, errors, and history |
| Filesystem isolation | Passed | Traversal resolves only within virtual root; Windows-looking paths are treated as simulator paths |
| Filesystem persistence | Passed | JSON snapshot restore preserves file contents and current directory |
| Permissions | Passed | `chmod` mode changes and unreadable-file behavior verified |
| Lessons/navigation | Passed | Offscreen Qt tests navigate pages and gate lesson rewards; packaged UI displays lessons |
| Missions/progression | Passed | Three filesystem validators, one-time XP, achievement unlock, and persistence tests pass |
| WSL | Not available to test with a distribution | `wsl.exe -l -v` returned Windows' “not installed” response; app does not install or configure WSL |
| Source application startup | Passed | Offscreen Qt app instantiated all seven pages and navigated successfully |
| Packaged executable UI | Passed on prior build | `release-verified\\LinuxQuest\\LinuxQuest.exe` launched; Dashboard/Learn rendered, mouse-driven sidebar navigation returned to Dashboard, and the window closed normally |
| Penguin icon build | Built; launch not repeated | User-provided image converted to a multi-size ICO (16–256 px); PyInstaller embedded it in `release-icon\\LinuxQuest\\LinuxQuest.exe`. The rebuilt icon binary was not relaunched for a visual icon check. |
| `run.bat` launcher | Passed | Launched the source application; dashboard loaded and window closed normally |
| Installer | Not provided | Build is portable one-folder output, not an installer |

## Automated test summary

The expanded suite reports **18 passed, 0 failed, 0 skipped**. `compileall` also completed successfully. Run the tests with:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Tests use temporary databases and do not clear or overwrite the user's application database. The packaged-build UI check covered startup, Dashboard/Learn navigation, and normal close on the prior build; the terminal and mission behavior is covered by the automated source tests, not by that packaged UI check.

## Known limitations

- The terminal is a safe simulator, not Bash. Pipes, `||`, package managers, users/groups, and real process execution are not implemented.
- Filesystem modes model basic owner read/write checks, not complete Unix ownership, groups, or execute behavior.
- There are three practical missions and five lessons, not the full curriculum in the original product specification.
- WSL is detection-only and could not be verified against an installed distribution on this machine.
- Windows 10 and clean-machine compatibility were not separately tested.
- The packaged app is a folder-based PyInstaller build; it needs the `_internal` directory beside the executable.

## Outstanding release work

Expand the curriculum and simulator, implement fuller Unix permission semantics, add real WSL sessions only with explicit user setup, and test the packaged app on clean Windows 10/11 machines before calling it a production release.
