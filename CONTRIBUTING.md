# Contributing

Thank you for helping improve Linux Quest. The project is an early Windows learning app; small, focused contributions are especially useful.

## Before you start

- Search existing issues and pull requests before starting substantial work.
- For behavior changes, open an issue first so the intended learning behavior can be discussed.
- Do not include passwords, tokens, private user databases, personal progress, or generated executables in issues or pull requests.
- The project is distributed under the MIT License. Contributions are understood to be offered under the same license unless otherwise agreed.

## Development setup

1. Install Python 3.10 or newer.
2. Run `setup.bat`, then install development tools:

   ```powershell
   .\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
   ```

3. Run the application with `run.bat` or `.\.venv\Scripts\python.exe main.py`.
4. Run checks with `.\.venv\Scripts\python.exe -m pytest -q`.

Tests use temporary databases; do not point tests at a personal Linux Quest profile.

## Pull requests

- Keep changes focused and preserve existing behavior unless the issue explicitly changes it.
- Add a regression test for new or corrected behavior.
- Run the relevant tests and Python compilation checks before submitting.
- Update README or development documentation when user-facing behavior or setup changes.
- Do not commit `.venv`, caches, logs, local databases, secrets, or PyInstaller output.
- Explain any untested Windows or WSL behavior in the pull request.

Use the pull request template and include steps to reproduce or verify the change. Maintainers may request revisions before merging.
