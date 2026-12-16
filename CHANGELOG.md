# Changelog

Notable project changes are recorded here. Versions follow Semantic Versioning; while the app is pre-1.0, behavior and APIs may change.

## [0.1.0] - 2026-12-16

### Added

- PySide6 desktop interface with dashboard, lessons, simulated terminal, command reference, Practice Lab, progress, and settings.
- Five ordered lessons and three filesystem-validated practical missions.
- Isolated virtual filesystem and command simulator with persistent state.
- SQLite persistence for lessons, missions, XP, achievements, settings, and terminal state.
- Windows setup and launch scripts, automated tests, and PyInstaller packaging.
- User-supplied penguin icon for the Windows executable.

### Notes

- WSL support detects availability only; it does not start a WSL terminal.
- This is an early development version, not a stable 1.0 release.
