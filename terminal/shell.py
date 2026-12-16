import shlex
from typing import Callable, Optional

from simulator.filesystem import VirtualEntry, VirtualFileSystem


class Shell:
    def __init__(
        self,
        filesystem: Optional[VirtualFileSystem] = None,
        on_change: Optional[Callable[[VirtualFileSystem], None]] = None,
    ) -> None:
        self.fs: VirtualFileSystem = filesystem or VirtualFileSystem()
        self.on_change = on_change
        self.history: list[str] = []
        self.last_command: str = ""
        self.last_output: str = ""

    def execute(self, line: str) -> str:
        line = line.strip()
        if not line:
            return ""
        self.history.append(line)

        try:
            lexer = shlex.shlex(line, posix=True, punctuation_chars=";&|>")
            lexer.whitespace_split = True
            tokens: list[str] = list(lexer)
        except ValueError as exc:
            return f"bash: {exc}"
        if not tokens:
            return ""
        if "|" in tokens or "||" in tokens:
            self.last_output = "bash: pipelines and '||' are not supported in the simulator"
            return self.last_output

        output: list[str] = []
        command_tokens: list[str] = []
        next_operator = ";"
        previous_failed = False
        for token in tokens + [";"]:
            if token not in (";", "&&", "||", "|"):
                command_tokens.append(token)
                continue
            if command_tokens and not (next_operator == "&&" and previous_failed):
                result, failed = self._execute_tokens(command_tokens)
                if result:
                    output.append(result)
                previous_failed = failed
            elif command_tokens:
                previous_failed = True
            command_tokens = []
            next_operator = token

        if self.on_change is not None:
            self.on_change(self.fs)
        self.last_output = "\n".join(output)
        return self.last_output

    def _execute_tokens(self, tokens: list[str]) -> tuple[str, bool]:
        self.last_command = " ".join(tokens)
        redirection = None
        if ">" in tokens or ">>" in tokens:
            operators = [(index, token) for index, token in enumerate(tokens)
                         if token in (">", ">>")]
            if len(operators) != 1:
                return "bash: invalid redirection", True
            index, redirection = operators[0]
            if index != len(tokens) - 2:
                return "bash: redirection requires one file name", True
            target = tokens[-1]
            tokens = tokens[:index]
        else:
            target = ""
        if not tokens:
            return "bash: missing command", True

        command, *args = tokens
        handlers: dict[str, Callable[[list[str]], str]] = {
            "pwd": self._pwd,
            "ls": self._ls,
            "cd": self._cd,
            "mkdir": self._mkdir,
            "touch": self._touch,
            "cat": self._cat,
            "rm": self._rm,
            "cp": self._cp,
            "mv": self._mv,
            "chmod": self._chmod,
            "echo": self._echo,
            "grep": self._grep,
            "wc": self._wc,
            "whoami": lambda _arguments: "learner",
            "history": lambda _arguments: "\n".join(
                f"{index}  {item}" for index, item in enumerate(self.history, 1)
            ),
            "clear": lambda _arguments: "__CLEAR__",
            "help": lambda _arguments: self.help_text(),
        }
        handler = handlers.get(command)
        if handler is None:
            return f"bash: {command}: command not found", True
        result = handler(args)
        if result.startswith(("bash:", "cd:", "ls:", "mkdir:", "touch:", "cat:",
                              "rm:", "cp:", "mv:", "chmod:", "grep:", "wc:")):
            return result, True
        if redirection:
            result = self._write_file(target, result, append=redirection == ">>")
            return result, result.startswith("bash:")
        return result, False

    def help_text(self) -> str:
        return (
            "Available commands:\n"
            "pwd  ls  cd  mkdir  touch  cat  rm  cp  mv\n"
            "chmod  echo  grep  wc  whoami  history  clear  help\n"
            "Use > or >> to write command output to a virtual file."
        )

    def prompt(self) -> str:
        return f"learner@linuxquest:{self.fs.cwd}$ "

    def _pwd(self, _args: list[str]) -> str:
        return self.fs.cwd

    def _ls(self, args: list[str]) -> str:
        show_hidden = "-a" in args
        long_format = "-l" in args
        paths = [arg for arg in args if not arg.startswith("-")]
        path = paths[0] if paths else self.fs.cwd
        entry = self.fs.get_entry(path)
        if entry is None:
            return f"ls: cannot access '{path}': No such file or directory"
        if not entry.is_dir:
            return entry.name
        names = list(entry.children.keys())
        if show_hidden:
            names = [".", ".."] + names
        if long_format:
            lines: list[str] = []
            for name in names:
                if name in (".", ".."):
                    lines.append(f"drwxr-xr-x 1 learner learner 4096 ./{name}")
                    continue
                child = entry.children[name]
                kind = "d" if child.is_dir else "-"
                lines.append(f"{kind}{self._mode_string(child.mode)} 1 learner learner "
                             f"{len(child.content):4} {name}")
            return "\n".join(lines)
        return "  ".join(names)

    def _cd(self, args: list[str]) -> str:
        if len(args) > 1:
            return "cd: too many arguments"
        path = args[0] if args else "/home/learner"
        entry = self.fs.get_entry(path)
        if entry is None:
            return f"cd: {path}: No such file or directory"
        if not entry.is_dir:
            return f"cd: {path}: Not a directory"
        resolved = self.fs.resolve(path)
        self.fs.cwd = str(resolved)
        return ""

    def _mkdir(self, args: list[str]) -> str:
        if not args or all(arg.startswith("-") for arg in args):
            return "mkdir: missing operand"
        output: list[str] = []
        for path in [arg for arg in args if not arg.startswith("-")]:
            parent, name = self.fs.parent_and_name(path)
            if name in ("", ".", ".."):
                output.append(f"mkdir: cannot create directory '{path}': Invalid argument")
            elif parent is None or not parent.is_dir:
                output.append(f"mkdir: cannot create directory '{path}': No such file or directory")
            elif name in parent.children:
                output.append(f"mkdir: cannot create directory '{path}': File exists")
            else:
                parent.children[name] = VirtualEntry(name, True)
        return "\n".join(output)

    def _touch(self, args: list[str]) -> str:
        if not args:
            return "touch: missing operand"
        output: list[str] = []
        for path in args:
            entry = self.fs.get_entry(path)
            if entry:
                continue
            parent, name = self.fs.parent_and_name(path)
            if name in ("", ".", ".."):
                output.append(f"touch: cannot touch '{path}': Invalid argument")
            elif parent is None or not parent.is_dir:
                output.append(f"touch: cannot touch '{path}': No such file or directory")
            else:
                parent.children[name] = VirtualEntry(name, False)
        return "\n".join(output)

    def _cat(self, args: list[str]) -> str:
        if not args:
            return "cat: missing operand"
        output: list[str] = []
        for path in args:
            entry = self.fs.get_entry(path)
            if entry is None:
                output.append(f"cat: {path}: No such file or directory")
            elif entry.is_dir:
                output.append(f"cat: {path}: Is a directory")
            elif not entry.mode & 0o400:
                output.append(f"cat: {path}: Permission denied")
            else:
                output.append(entry.content)
        return "\n".join(output)

    def _rm(self, args: list[str]) -> str:
        if not args:
            return "rm: missing operand"
        recursive = "-r" in args or "-rf" in args
        output: list[str] = []
        for path in [arg for arg in args if not arg.startswith("-")]:
            resolved = str(self.fs.resolve(path))
            if resolved == "/" or self.fs.cwd == resolved or self.fs.cwd.startswith(resolved + "/"):
                output.append(f"rm: refusing to remove '{path}': directory is in use")
                continue
            entry = self.fs.get_entry(path)
            if entry is None:
                output.append(f"rm: cannot remove '{path}': No such file or directory")
            elif entry.is_dir and not recursive:
                output.append(f"rm: cannot remove '{path}': Is a directory")
            else:
                parent, name = self.fs.parent_and_name(path)
                if parent:
                    parent.children.pop(name, None)
        return "\n".join(output)

    def _cp(self, args: list[str]) -> str:
        if len(args) < 2:
            return "cp: missing file operand"
        source = self.fs.get_entry(args[0])
        if source is None:
            return f"cp: cannot stat '{args[0]}': No such file or directory"
        target_entry = self.fs.get_entry(args[1])
        if target_entry is not None and target_entry.is_dir:
            parent, name = target_entry, source.name
        else:
            parent, name = self.fs.parent_and_name(args[1])
        if parent is None or not parent.is_dir:
            return f"cp: cannot create '{args[1]}': No such file or directory"
        if name in ("", ".", ".."):
            return f"cp: cannot create '{args[1]}': Invalid argument"
        source_path = str(self.fs.resolve(args[0]))
        target_path = str(self.fs.resolve(args[1]))
        if target_entry is not None and target_entry.is_dir:
            target_path = str(self.fs.resolve(args[1] + "/" + source.name))
        if source.is_dir and target_path.startswith(source_path + "/"):
            return f"cp: cannot copy '{args[0]}' into itself"
        parent.children[name] = self._clone_entry(source, name)
        return ""

    def _mv(self, args: list[str]) -> str:
        if len(args) < 2:
            return "mv: missing file operand"
        source = self.fs.get_entry(args[0])
        if source is None:
            return f"mv: cannot stat '{args[0]}': No such file or directory"
        source_parent, source_name = self.fs.parent_and_name(args[0])
        target_parent, target_name = self.fs.parent_and_name(args[1])
        target_entry = self.fs.get_entry(args[1])
        if target_entry is not None and target_entry.is_dir:
            target_parent = target_entry
            target_name = source.name
        if target_parent is None or not target_parent.is_dir:
            return f"mv: cannot move to '{args[1]}': No such file or directory"
        if target_name in ("", ".", ".."):
            return f"mv: cannot move to '{args[1]}': Invalid argument"
        source_path = str(self.fs.resolve(args[0]))
        target_path = str(self.fs.resolve(args[1]))
        if self.fs.cwd == source_path or self.fs.cwd.startswith(source_path + "/"):
            return f"mv: cannot move '{args[0]}': directory is in use"
        if target_entry is not None and target_entry.is_dir:
            target_path = str(self.fs.resolve(args[1] + "/" + source.name))
        if source_path == "/" or target_path.startswith(source_path + "/"):
            return f"mv: cannot move '{args[0]}' into itself"
        if source_path == target_path:
            return ""
        if source_parent:
            source_parent.children.pop(source_name, None)
        target_parent.children[target_name] = source
        return ""

    def _chmod(self, args: list[str]) -> str:
        if len(args) != 2:
            return "chmod: expected a numeric mode and one path"
        mode, path = args
        if len(mode) not in (3, 4) or any(digit not in "01234567" for digit in mode):
            return f"chmod: invalid mode: '{mode}'"
        entry = self.fs.get_entry(path)
        if entry is None:
            return f"chmod: cannot access '{path}': No such file or directory"
        entry.mode = int(mode, 8)
        return ""

    def _write_file(self, path: str, content: str, append: bool = False) -> str:
        entry = self.fs.get_entry(path)
        if entry is not None and entry.is_dir:
            return f"bash: {path}: Is a directory"
        if entry is not None and not entry.mode & 0o200:
            return f"bash: {path}: Permission denied"
        if entry is None:
            parent, name = self.fs.parent_and_name(path)
            if parent is None or not parent.is_dir or name in ("", ".", ".."):
                return f"bash: {path}: No such file or directory"
            entry = VirtualEntry(name, False)
            parent.children[name] = entry
        entry.content = (entry.content if append else "") + content + "\n"
        return ""

    @staticmethod
    def _clone_entry(source: VirtualEntry, name: str) -> VirtualEntry:
        return VirtualEntry(
            name=name,
            is_dir=source.is_dir,
            content=source.content,
            mode=source.mode,
            children={
                child_name: Shell._clone_entry(child, child_name)
                for child_name, child in source.children.items()
            },
        )

    def _echo(self, args: list[str]) -> str:
        return " ".join(args)

    def _grep(self, args: list[str]) -> str:
        if len(args) < 2:
            return "grep: missing operand"
        pattern, path = args[0], args[1]
        entry = self.fs.get_entry(path)
        if entry is None:
            return f"grep: {path}: No such file or directory"
        if entry.is_dir:
            return f"grep: {path}: Is a directory"
        if not entry.mode & 0o400:
            return f"grep: {path}: Permission denied"
        return "\n".join(
            line for line in entry.content.splitlines()
            if pattern in line
        )

    def _wc(self, args: list[str]) -> str:
        path = args[0] if args else ""
        entry = self.fs.get_entry(path)
        if entry is None:
            return f"wc: {path}: No such file or directory"
        if entry.is_dir:
            return f"wc: {path}: Is a directory"
        if not entry.mode & 0o400:
            return f"wc: {path}: Permission denied"
        text = entry.content
        return f"{len(text.splitlines())} {len(text.split())} {len(text)} {path}"

    @staticmethod
    def _mode_string(mode: int) -> str:
        return "".join(
            permission if mode & bit else "-"
            for bit, permission in (
                (0o400, "r"), (0o200, "w"), (0o100, "x"),
                (0o040, "r"), (0o020, "w"), (0o010, "x"),
                (0o004, "r"), (0o002, "w"), (0o001, "x"),
            )
        )
