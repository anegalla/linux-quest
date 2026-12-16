from pathlib import Path


class AppSettings:
    def __init__(self) -> None:
        self.app_dir = Path.home() / "LinuxQuest"
        self.app_dir.mkdir(parents=True, exist_ok=True)
        self.database_path = self.app_dir / "linuxquest.sqlite3"
        self.theme = "dark"
        self.font_scale = 100
