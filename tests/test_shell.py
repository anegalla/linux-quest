from pathlib import Path

from simulator.filesystem import VirtualFileSystem
from database.repository import Database
from terminal.shell import Shell


def test_shell_pwd_ls_and_cd() -> None:
    shell = Shell()
    assert shell.execute("pwd") == "/home/learner"
    assert "welcome.txt" in shell.execute("ls")
    assert shell.execute("cd projects") == ""
    assert shell.execute("pwd") == "/home/learner/projects"


def test_shell_creates_and_reads_file() -> None:
    shell = Shell()
    assert shell.execute("mkdir practice") == ""
    assert shell.execute("touch notes.txt") == ""
    assert "notes.txt" in shell.execute("ls")


def test_shell_unknown_command() -> None:
    shell = Shell()
    assert shell.execute("notacommand") == "bash: notacommand: command not found"


def test_shell_redirection_chaining_and_filesystem_isolation() -> None:
    shell = Shell()
    result = shell.execute(
        'mkdir test_project && cd test_project && touch hello.txt && '
        'echo "Hello Linux" > hello.txt && cat hello.txt'
    )
    assert result == "Hello Linux\n"
    assert shell.execute("pwd") == "/home/learner/test_project"
    file_entry = shell.fs.get_entry("/home/learner/test_project/hello.txt")
    assert file_entry is not None
    assert file_entry.content == "Hello Linux\n"
    assert shell.execute("cat C:\\Windows\\win.ini").startswith("cat:")


def test_shell_snapshot_restores_directories_files_and_working_directory() -> None:
    shell = Shell()
    shell.execute("mkdir saved")
    shell.execute("cd saved")
    shell.execute('echo "persist me" > note.txt')

    restored = Shell(VirtualFileSystem.from_json(shell.fs.to_json()))
    assert restored.execute("pwd") == "/home/learner/saved"
    assert restored.execute("cat note.txt") == "persist me\n"


def test_terminal_state_round_trips_through_database(tmp_path: Path) -> None:
    database_path = tmp_path / "terminal.sqlite3"
    database = Database(database_path)
    database.migrate()
    shell = Shell(on_change=lambda fs: database.set_setting("terminal", fs.to_json()))
    shell.execute("mkdir persistent")
    shell.execute("touch persistent/file.txt")

    reopened = Database(database_path)
    snapshot = reopened.get_setting("terminal")
    assert snapshot is not None
    restored = Shell(VirtualFileSystem.from_json(snapshot))
    assert restored.fs.get_entry("/home/learner/persistent/file.txt") is not None


def test_shell_permissions_are_enforced() -> None:
    shell = Shell()
    shell.execute("touch private.txt")
    assert shell.execute("chmod 000 private.txt") == ""
    assert shell.execute("cat private.txt") == "cat: private.txt: Permission denied"
    assert shell.execute("chmod 644 private.txt") == ""
    assert shell.execute("cat private.txt") == ""


def test_shell_rejects_unsupported_pipe_without_partial_execution() -> None:
    shell = Shell()
    result = shell.execute("mkdir should_not_exist | wc")
    assert "not supported" in result
    assert shell.fs.get_entry("/home/learner/should_not_exist") is None


def test_shell_invalid_chaining_and_missing_paths_return_errors() -> None:
    shell = Shell()
    assert shell.execute("mkdir missing/child").startswith("mkdir:")
    assert shell.execute("no_such_command") == "bash: no_such_command: command not found"
    assert shell.execute("false && whoami").startswith("bash: false:")
