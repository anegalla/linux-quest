# Development Status

Version: 0.1.0

## Completed

- PySide6 desktop shell and navigation
- Dark dashboard, learning, terminal, reference, lab, progress, and settings views
- SQLite schema setup and persistent XP, lesson, mission, achievement, settings, and terminal filesystem state
- Isolated virtual filesystem, command parser, redirection, chaining, and basic owner permission handling
- Five ordered beginner lessons and validated lesson completion
- Three practical missions with one-time XP and achievements
- Command reference, adjustable app font, and optional WSL detection
- Windows `setup.bat` and `run.bat`
- Automated tests and TEST_REPORT.md
- Windows executable with supplied penguin icon: `release-icon/LinuxQuest/LinuxQuest.exe`

## Test results

- Unit tests: 18 passed, 0 failed, 0 skipped
- Source/offscreen GUI checks: passed
- `setup.bat`: passed
- `run.bat`: launched the application successfully
- Packaged executable launch, Dashboard/Learn navigation, and normal close: passed on the prior build
- New penguin-icon executable build: succeeded; not relaunched after the icon change
- WSL distribution: unavailable on this machine; no WSL settings were changed

## Outstanding

- Full multi-level curriculum
- Broader Unix permissions and additional simulated commands
- Real WSL terminal sessions
- Backup and restore
- Installer and signed release packaging
- Clean-machine and Windows 10 validation

## Known limitations

- The terminal is simulated and does not execute real Linux processes.
- WSL is detection-only; this release does not open a real WSL shell.
- The curriculum currently has five lessons and three missions.
- The portable executable is a folder-based build; it is not an installer.

## Next tasks

1. Expand command and curriculum coverage.
2. Extend Unix permission semantics.
3. Add database backup and restore.
4. Implement optional WSL sessions with explicit user setup.
5. Test on clean Windows 10/11 environments and package an installer.
