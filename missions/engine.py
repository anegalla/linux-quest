from abc import ABC, abstractmethod
from dataclasses import dataclass

from simulator.filesystem import VirtualFileSystem


@dataclass(frozen=True)
class Mission(ABC):
    id: str
    title: str
    objective: str
    hint: str
    command: str
    xp: int

    @abstractmethod
    def validate(self, filesystem: VirtualFileSystem) -> bool:
        ...


class DirectoryMission(Mission):
    def validate(self, filesystem: VirtualFileSystem) -> bool:
        entry = filesystem.get_entry("/home/learner/practice")
        return (
            entry is not None
            and entry.is_dir
            and "notes.txt" in entry.children
            and not entry.children["notes.txt"].is_dir
        )


class CopyMission(Mission):
    def validate(self, filesystem: VirtualFileSystem) -> bool:
        source = filesystem.get_entry("/home/learner/welcome.txt")
        copied = filesystem.get_entry("/home/learner/projects/welcome-copy.txt")
        return (
            source is not None
            and copied is not None
            and not copied.is_dir
            and copied.content == source.content
        )


class ReportMission(Mission):
    def validate(self, filesystem: VirtualFileSystem) -> bool:
        report = filesystem.get_entry("/home/learner/projects/report.txt")
        return (
            report is not None
            and not report.is_dir
            and "Linux" in report.content
        )


MISSIONS: tuple[Mission, ...] = (
    DirectoryMission(
        "first-workspace",
        "Build your first workspace",
        "Create ~/practice and add an empty notes.txt file inside it.",
        "Try: mkdir practice, cd practice, then touch notes.txt.",
        "mkdir practice",
        20,
    ),
    CopyMission(
        "copy-a-file",
        "Copy a useful file",
        "Copy welcome.txt to projects/welcome-copy.txt.",
        "Try: cp welcome.txt projects/welcome-copy.txt.",
        "cp welcome.txt projects/welcome-copy.txt",
        20,
    ),
    ReportMission(
        "write-a-report",
        "Write a Linux report",
        "Create projects/report.txt containing the word Linux.",
        'Try: echo "Linux is useful" > projects/report.txt.',
        'echo "Linux is useful" > projects/report.txt',
        30,
    ),
)
