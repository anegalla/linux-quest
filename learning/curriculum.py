from typing import Literal, TypedDict

from terminal.shell import Shell


class Lesson(TypedDict):
    id: str
    title: str
    sections: list[tuple[str, str]]
    practice_command: str
    validation: Literal[
        "whoami", "pwd", "ls", "cd-projects", "practice-directory",
    ]
    explanation: str


class LearningPath(TypedDict):
    id: str
    level: str
    title: str
    description: str
    xp: int
    lessons: list[Lesson]


CURRICULUM: list[LearningPath] = [
    {
        "id": "level-0-linux",
        "level": "Level 0",
        "title": "Linux Fundamentals",
        "description": "Understand Linux, the shell, directories, and your first commands.",
        "xp": 40,
        "lessons": [
            {
                "id": "what-is-linux",
                "title": "What is Linux?",
                "sections": [
                    ("The big idea", "Linux is an operating system. It manages your computer's hardware and runs programs."),
                    ("Why it matters", "Linux appears on servers, phones, embedded devices, cloud systems, and desktops."),
                    ("Kernel vs distribution", "The kernel manages hardware. A distribution packages the kernel with tools and applications."),
                ],
                "practice_command": "whoami",
                "validation": "whoami",
                "explanation": "Try typing `whoami`. It prints the name of the current simulated user.",
            },
            {
                "id": "terminal-basics",
                "title": "The Terminal and Shell",
                "sections": [
                    ("Terminal", "A terminal is a window that lets you type text commands."),
                    ("Shell", "A shell reads commands and asks the system to perform them."),
                    ("Prompt", "The text before `$` shows who you are and where you are."),
                ],
                "practice_command": "pwd",
                "validation": "pwd",
                "explanation": "`pwd` means print working directory. It tells you the directory you are currently in.",
            },
            {
                "id": "files-and-directories",
                "title": "Files and Directories",
                "sections": [
                    ("Directory", "A directory is a folder that can contain files and other directories."),
                    ("Filesystem", "Linux treats files and directories as one connected hierarchy starting at `/`."),
                    ("Listing", "The `ls` command displays the contents of a directory."),
                ],
                "practice_command": "ls",
                "validation": "ls",
                "explanation": "Type `ls` to see files and directories in your current location.",
            },
        ],
    },
    {
        "id": "level-1-navigation",
        "level": "Level 1",
        "title": "Navigation",
        "description": "Move around directories and create, copy, move, and remove items.",
        "xp": 60,
        "lessons": [
            {
                "id": "change-directory",
                "title": "Changing directories",
                "sections": [
                    ("cd", "`cd` changes your current directory."),
                    ("Absolute path", "An absolute path starts at `/`, such as `/home/learner`."),
                    ("Relative path", "A relative path starts from your current directory."),
                ],
                "practice_command": "cd projects",
                "validation": "cd-projects",
                "explanation": "Type `cd projects` to enter the projects directory.",
            },
            {
                "id": "create-and-remove",
                "title": "Creating and removing",
                "sections": [
                    ("mkdir", "`mkdir name` creates a directory."),
                    ("touch", "`touch name` creates an empty file."),
                    ("rm", "`rm name` removes a file; use care."),
                ],
                "practice_command": "mkdir practice",
                "validation": "practice-directory",
                "explanation": "Create a directory named practice with `mkdir practice`.",
            },
        ],
    },
]


def validate_lesson(lesson: Lesson, shell: Shell) -> bool:
    validation = lesson["validation"]
    if validation == "whoami":
        return shell.last_command == "whoami" and shell.last_output == "learner"
    if validation == "pwd":
        return shell.last_command == "pwd" and shell.last_output == "/home/learner"
    if validation == "ls":
        return (
            shell.last_command == "ls"
            and "welcome.txt" in shell.last_output.split()
        )
    if validation == "cd-projects":
        return (
            shell.last_command == "cd projects"
            and shell.fs.cwd == "/home/learner/projects"
        )
    if validation == "practice-directory":
        entry = shell.fs.get_entry("/home/learner/practice")
        return entry is not None and entry.is_dir
    raise ValueError(f"Unknown lesson validation: {validation}")
