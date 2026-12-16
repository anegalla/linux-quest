from learning.curriculum import CURRICULUM, validate_lesson
from missions.engine import MISSIONS
from terminal.shell import Shell


def test_missions_require_the_requested_filesystem_state() -> None:
    shell = Shell()
    first, copy, report = MISSIONS
    assert not first.validate(shell.fs)
    shell.execute("mkdir practice")
    shell.execute("touch practice/notes.txt")
    assert first.validate(shell.fs)

    assert not copy.validate(shell.fs)
    shell.execute("cp welcome.txt projects/welcome-copy.txt")
    assert copy.validate(shell.fs)

    assert not report.validate(shell.fs)
    shell.execute('echo "Linux is useful" > projects/report.txt')
    assert report.validate(shell.fs)


def test_lesson_requires_successful_practice_before_completion() -> None:
    shell = Shell()
    lesson = CURRICULUM[0]["lessons"][0]
    assert not validate_lesson(lesson, shell)
    shell.execute("whoami")
    assert validate_lesson(lesson, shell)


def test_later_lessons_remain_in_order() -> None:
    first_path = CURRICULUM[0]["lessons"]
    assert len(first_path) == 3
    assert [lesson["id"] for lesson in first_path] == [
        "what-is-linux", "terminal-basics", "files-and-directories",
    ]
