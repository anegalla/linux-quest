import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

from database.repository import Database
from simulator.filesystem import VirtualFileSystem
from terminal.shell import Shell
from ui.main_window import LabPage, MainWindow, ProgressPage, SettingsPage


def test_navigation_and_lesson_completion_flow(tmp_path: Path) -> None:
    app = QApplication.instance()
    if not isinstance(app, QApplication):
        app = QApplication([])
    database = Database(tmp_path / "ui.sqlite3")
    database.migrate()
    shell = Shell(VirtualFileSystem())
    window = MainWindow(database, shell)
    window.show()

    window.nav_buttons[2].click()
    assert window.pages.currentIndex() == 2
    window.nav_buttons[1].click()
    assert window.pages.currentIndex() == 1
    assert window.learning.lesson_list.currentRow() == 0

    window.learning.complete_button.click()
    assert not database.is_lesson_complete("what-is-linux")
    shell.execute("whoami")
    window.learning.complete_button.click()
    assert database.is_lesson_complete("what-is-linux")
    assert database.get_xp() == 10

    window.nav_buttons[4].click()
    lab = window.pages.widget(4)
    assert isinstance(lab, LabPage)
    lab.verify_buttons["first-workspace"].click()
    assert not database.is_mission_complete("first-workspace")
    shell.execute("mkdir practice")
    shell.execute("touch practice/notes.txt")
    lab.verify_buttons["first-workspace"].click()
    assert database.is_mission_complete("first-workspace")
    assert database.get_xp() == 30
    lab.verify_buttons["first-workspace"].click()
    assert database.get_xp() == 30

    window.nav_buttons[5].click()
    progress = window.pages.widget(5)
    assert isinstance(progress, ProgressPage)
    assert progress.experience_card.body_label is not None
    assert progress.experience_card.body_label.text() == "30 XP"
    window.nav_buttons[6].click()
    assert window.pages.currentIndex() == 6
    settings = window.pages.widget(6)
    assert isinstance(settings, SettingsPage)
    assert "WSL detection:" in settings.wsl_status.text()
    window.close()
    app.processEvents()
