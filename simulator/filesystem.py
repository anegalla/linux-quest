from __future__ import annotations

from dataclasses import dataclass, field
import json
from pathlib import PurePosixPath
from typing import Optional, TypeAlias, TypeGuard, cast


JsonObject: TypeAlias = dict[str, object]


def _is_json_object(value: object) -> TypeGuard[JsonObject]:
    if not isinstance(value, dict):
        return False
    raw_mapping = cast(dict[object, object], value)
    return all(isinstance(key, str) for key in raw_mapping)


def _new_children() -> dict[str, VirtualEntry]:
    return {}


@dataclass
class VirtualEntry:
    name: str
    is_dir: bool = False
    content: str = ""
    mode: int = -1
    children: dict[str, VirtualEntry] = field(default_factory=_new_children)

    def __post_init__(self) -> None:
        if self.mode == -1:
            self.mode = 0o755 if self.is_dir else 0o644

    def to_dict(self) -> JsonObject:
        return {
            "name": self.name,
            "is_dir": self.is_dir,
            "content": self.content,
            "mode": self.mode,
            "children": {
                name: child.to_dict() for name, child in self.children.items()
            },
        }

    @classmethod
    def from_dict(cls, data: object) -> "VirtualEntry":
        if not _is_json_object(data):
            raise ValueError("Invalid virtual filesystem snapshot")
        name = data.get("name")
        is_dir = data.get("is_dir")
        content = data.get("content")
        mode = data.get("mode")
        children = data.get("children")
        if (
            not isinstance(name, str)
            or not isinstance(is_dir, bool)
            or not isinstance(content, str)
            or not isinstance(mode, int)
            or isinstance(mode, bool)
            or mode < 0
            or mode > 0o777
            or not _is_json_object(children)
            or (not is_dir and children)
        ):
            raise ValueError("Invalid virtual filesystem snapshot")
        entry = cls(name, is_dir, content, mode)
        for child_name, child_data in children.items():
            if (
                child_name in ("", ".", "..")
                or "/" in child_name
            ):
                raise ValueError("Invalid virtual filesystem snapshot")
            child = cls.from_dict(child_data)
            if child.name != child_name:
                raise ValueError("Invalid virtual filesystem snapshot")
            entry.children[child_name] = child
        return entry


class VirtualFileSystem:
    def __init__(self) -> None:
        self.root = VirtualEntry("/", True)
        for name in ("home", "etc", "var", "tmp"):
            self.root.children[name] = VirtualEntry(name, True)
        home = self.root.children["home"]
        home.children["learner"] = VirtualEntry("learner", True)
        learner = home.children["learner"]
        learner.children["welcome.txt"] = VirtualEntry(
            "welcome.txt", False,
            "Welcome to Linux Quest!\nYour first Linux lesson starts here.",
        )
        learner.children["projects"] = VirtualEntry("projects", True)
        self.cwd = "/home/learner"

    @classmethod
    def from_json(cls, snapshot: str) -> "VirtualFileSystem":
        try:
            data: object = json.loads(snapshot)
        except json.JSONDecodeError as exc:
            raise ValueError("Invalid virtual filesystem snapshot") from exc
        if not _is_json_object(data):
            raise ValueError("Invalid virtual filesystem snapshot")
        root = VirtualEntry.from_dict(data.get("root"))
        cwd = data.get("cwd")
        if root.name != "/" or not root.is_dir or not isinstance(cwd, str):
            raise ValueError("Invalid virtual filesystem snapshot")
        filesystem = cls.__new__(cls)
        filesystem.root = root
        filesystem.cwd = "/"
        resolved_cwd = filesystem.resolve(cwd)
        cwd_entry = filesystem.get_entry(str(resolved_cwd))
        if cwd_entry is None or not cwd_entry.is_dir:
            raise ValueError("Snapshot current directory does not exist")
        filesystem.cwd = str(resolved_cwd)
        return filesystem

    def to_json(self) -> str:
        return json.dumps({"root": self.root.to_dict(), "cwd": self.cwd})

    def resolve(self, path: str, base: Optional[str] = None) -> PurePosixPath:
        if not path:
            path = base or self.cwd
        if path.startswith("/"):
            combined = PurePosixPath(path)
        else:
            combined = PurePosixPath(base or self.cwd) / path
        normalized = PurePosixPath("/" + "/".join(
            part for part in combined.parts
            if part not in ("", "/")
        ))
        parts: list[str] = []
        for part in normalized.parts:
            if part == "/":
                continue
            if part == "..":
                if parts:
                    parts.pop()
            elif part != ".":
                parts.append(part)
        return PurePosixPath("/") / PurePosixPath(*parts) if parts else PurePosixPath("/")

    def get_entry(self, path: str) -> Optional[VirtualEntry]:
        resolved = self.resolve(path)
        if resolved == PurePosixPath("/"):
            return self.root
        entry = self.root
        for part in resolved.parts:
            if part == "/":
                continue
            if not entry.is_dir:
                return None
            entry = entry.children.get(part)
            if entry is None:
                return None
        return entry

    def parent_and_name(self, path: str) -> tuple[Optional[VirtualEntry], str]:
        resolved = self.resolve(path)
        name = resolved.name
        parent_path = str(resolved.parent)
        return self.get_entry(parent_path), name
