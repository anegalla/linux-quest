import sys
import traceback

from PySide6.QtWidgets import QApplication, QMessageBox

from config.settings import AppSettings
from database.repository import Database
from simulator.filesystem import VirtualFileSystem
from terminal.shell import Shell
from ui.main_window import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("Linux Quest")
    app.setOrganizationName("Linux Quest")

    settings = AppSettings()
    database = Database(settings.database_path)
    database.migrate()

    snapshot = database.get_setting("terminal_filesystem")
    filesystem = (
        VirtualFileSystem.from_json(snapshot)
        if snapshot is not None
        else VirtualFileSystem()
    )
    shell = Shell(
        filesystem,
        lambda current: database.set_setting(
            "terminal_filesystem", current.to_json()
        ),
    )
    window = MainWindow(database, shell)
    window.show()
    return app.exec()


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        details = traceback.format_exc()
        log_path = None
        try:
            log_path = AppSettings().app_dir / "startup-error.log"
            log_path.write_text(details, encoding="utf-8")
        except OSError as log_error:
            log_path = None
            details += f"\nCould not write startup log: {log_error}"
        app = QApplication.instance() or QApplication(sys.argv)
        log_message = f"\n\nDetails saved to: {log_path}" if log_path else ""
        QMessageBox.critical(
            None,
            "Linux Quest could not start",
            f"{exc}{log_message}\n\n{details if log_path is None else ''}",
        )
        raise
