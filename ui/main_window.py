import subprocess
from typing import Callable, Optional

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication, QFrame, QHBoxLayout, QLabel, QLineEdit, QListWidget,
    QListWidgetItem, QMainWindow, QPlainTextEdit, QPushButton, QSlider,
    QStackedWidget, QVBoxLayout, QWidget,
)

from database.repository import Database
from learning.curriculum import CURRICULUM, Lesson, validate_lesson
from missions.engine import MISSIONS, Mission
from terminal.shell import Shell


DARK_STYLE = """
QMainWindow, QWidget { background: #10151c; color: #e8eef5; font-family: Segoe UI; }
QFrame#sidebar { background: #171e28; border-right: 1px solid #293443; }
QPushButton#nav { text-align: left; padding: 11px 14px; border: none;
    border-radius: 7px; color: #aeb9c7; background: transparent; }
QPushButton#nav:hover { background: #222d3a; color: #ffffff; }
QPushButton#nav:checked { background: #25364a; color: #73a9ff; }
QFrame#card { background: #171e28; border: 1px solid #293443; border-radius: 10px; }
QPushButton[class="primary"] { background: #3979c9; color: white; border: none;
    border-radius: 7px; padding: 9px 14px; font-weight: 600; }
QPushButton[class="primary"]:hover { background: #4388dc; }
QPushButton[class="secondary"] { background: #222d3a; color: #dce6f1; border: 1px solid #344255;
    border-radius: 7px; padding: 8px 12px; }
QLineEdit, QPlainTextEdit, QListWidget { background: #0d1117; border: 1px solid #303d4d;
    border-radius: 7px; padding: 8px; color: #e8eef5; }
QLabel[class="muted"] { color: #98a5b5; }
"""


class Card(QFrame):
    def __init__(self, title: str, body: str = "") -> None:
        super().__init__()
        self.setObjectName("card")
        layout = QVBoxLayout(self)
        self.content_layout = layout
        layout.setContentsMargins(18, 16, 18, 16)
        title_label = QLabel(title)
        title_label.setStyleSheet("font-size: 16px; font-weight: 700;")
        layout.addWidget(title_label)
        if body:
            text = QLabel(body)
            text.setWordWrap(True)
            text.setProperty("class", "muted")
            layout.addWidget(text)
            self.body_label = text
        else:
            self.body_label = None

    def set_body_text(self, text: str) -> None:
        if self.body_label is None:
            raise RuntimeError("This card has no body label")
        self.body_label.setText(text)


class DashboardPage(QWidget):
    def __init__(self, database: Database) -> None:
        super().__init__()
        self.database = database
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)

        heading = QLabel("Welcome back, Learner")
        heading.setStyleSheet("font-size: 28px; font-weight: 700;")
        layout.addWidget(heading)
        layout.addWidget(QLabel("Continue building practical Linux skills."))

        stats = QHBoxLayout()
        xp = database.get_xp()
        completed_lessons = database.completed_lesson_count()
        self.stat_cards: dict[str, Card] = {}
        for title, value in (
            ("Experience", f"{xp} XP"),
            ("Current level", str(xp // 100)),
            ("Lessons", f"{completed_lessons} completed"),
        ):
            card = Card(title, value)
            self.stat_cards[title] = card
            stats.addWidget(card)
        layout.addLayout(stats)

        layout.addWidget(Card(
            "Recommended: Linux Fundamentals",
            "Learn what Linux is, use the terminal, and explore the filesystem.",
        ))
        layout.addStretch()

    def refresh(self) -> None:
        xp = self.database.get_xp()
        self.stat_cards["Experience"].set_body_text(f"{xp} XP")
        self.stat_cards["Current level"].set_body_text(str(xp // 100))
        self.stat_cards["Lessons"].set_body_text(
            f"{self.database.completed_lesson_count()} completed"
        )


class LearningPage(QWidget):
    def __init__(
        self,
        database: Database,
        shell: Shell,
        open_terminal: Callable[[str], None],
    ) -> None:
        super().__init__()
        self.database = database
        self.shell = shell
        self.open_terminal = open_terminal
        self.current_lesson: Optional[Lesson] = None

        layout = QHBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(18)

        left = QWidget()
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.addWidget(QLabel("Learning paths"))
        self.path_list = QListWidget()
        for path in CURRICULUM:
            completed = sum(
                1 for lesson in path["lessons"]
                if database.is_lesson_complete(lesson["id"])
            )
            item_text = f"{path['level']}  {path['title']}\n"
            item_text += f"{completed}/{len(path['lessons'])} lessons"
            self.path_list.addItem(item_text)
        self.path_list.currentRowChanged.connect(self.show_path)
        left_layout.addWidget(self.path_list)
        left.setFixedWidth(260)
        layout.addWidget(left)

        self.detail = QWidget()
        detail_layout = QVBoxLayout(self.detail)
        detail_layout.setContentsMargins(0, 0, 0, 0)
        detail_layout.setSpacing(12)
        self.detail_title = QLabel()
        self.detail_title.setStyleSheet("font-size: 24px; font-weight: 700;")
        detail_layout.addWidget(self.detail_title)
        self.lesson_list = QListWidget()
        self.lesson_list.currentRowChanged.connect(self.show_lesson)
        detail_layout.addWidget(self.lesson_list)

        self.lesson_text = QPlainTextEdit()
        self.lesson_text.setReadOnly(True)
        detail_layout.addWidget(self.lesson_text)

        actions = QHBoxLayout()
        self.try_button = QPushButton("Try in Terminal")
        self.try_button.setProperty("class", "secondary")
        self.try_button.clicked.connect(self.try_lesson)
        self.complete_button = QPushButton("Complete lesson")
        self.complete_button.setProperty("class", "primary")
        self.complete_button.clicked.connect(self.complete_lesson)
        actions.addWidget(self.try_button)
        actions.addWidget(self.complete_button)
        actions.addStretch()
        detail_layout.addLayout(actions)

        layout.addWidget(self.detail)
        self.path_list.setCurrentRow(0)

    def show_path(self, row: int) -> None:
        if row < 0:
            return
        path = CURRICULUM[row]
        self.detail_title.setText(f"{path['level']} — {path['title']}")
        self.lesson_list.clear()
        if any(
            not self.database.is_lesson_complete(lesson["id"])
            for previous_path in CURRICULUM[:row]
            for lesson in previous_path["lessons"]
        ):
            self.current_lesson = None
            self.lesson_text.setPlainText(
                "Complete the earlier learning path before starting this one."
            )
            return
        unlocked = True
        for lesson in path["lessons"]:
            marker = "✓ " if self.database.is_lesson_complete(lesson["id"]) else ""
            item = QListWidgetItem(marker + lesson["title"])
            if not unlocked:
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEnabled)
            self.lesson_list.addItem(item)
            unlocked = unlocked and self.database.is_lesson_complete(lesson["id"])
        if self.lesson_list.count():
            self.lesson_list.setCurrentRow(0)

    def refresh(self) -> None:
        for index, path in enumerate(CURRICULUM):
            completed = sum(
                1 for lesson in path["lessons"]
                if self.database.is_lesson_complete(lesson["id"])
            )
            item = self.path_list.item(index)
            item.setText(
                f"{path['level']}  {path['title']}\n"
                f"{completed}/{len(path['lessons'])} lessons"
            )
        current_row = self.path_list.currentRow()
        if current_row >= 0:
            self.show_path(current_row)

    def show_lesson(self, row: int) -> None:
        path_row = self.path_list.currentRow()
        if path_row < 0 or row < 0:
            return
        lessons = CURRICULUM[path_row]["lessons"]
        if row >= len(lessons):
            return
        lesson = lessons[row]
        self.current_lesson = lesson
        parts: list[str] = []
        for heading, text in lesson["sections"]:
            parts.append(f"{heading}\n{text}\n")
        parts.append(f"Practice\n{lesson['explanation']}")
        self.lesson_text.setPlainText("\n".join(parts))

    def try_lesson(self) -> None:
        if self.current_lesson:
            self.open_terminal(self.current_lesson["practice_command"])

    def complete_lesson(self) -> None:
        if not self.current_lesson:
            return
        lesson_id = self.current_lesson["id"]
        if not validate_lesson(self.current_lesson, self.shell):
            self.lesson_text.appendPlainText(
                "\n\nNot complete yet. Run the practice command in the simulated "
                "terminal, then try again."
            )
            return
        if not self.database.is_lesson_complete(lesson_id):
            self.database.complete_lesson(lesson_id)
            self.database.award_xp(10, f"Completed lesson: {lesson_id}")
        path_row = self.path_list.currentRow()
        lesson_row = self.lesson_list.currentRow()
        self.show_path(path_row)
        self.lesson_list.setCurrentRow(lesson_row)


class TerminalPage(QWidget):
    def __init__(self, shell: Shell) -> None:
        super().__init__()
        self.shell = shell
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(10)

        heading = QLabel("Interactive Linux Terminal")
        heading.setStyleSheet("font-size: 24px; font-weight: 700;")
        layout.addWidget(heading)
        layout.addWidget(QLabel("A safe, simulated Linux environment.", self))

        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.output.setMinimumHeight(360)
        self.output.setStyleSheet(
            "background: #090d12; border: 1px solid #303d4d; "
            "font-family: Consolas; font-size: 14px;"
        )
        layout.addWidget(self.output)

        line_layout = QHBoxLayout()
        self.prompt_label = QLabel(self.shell.prompt())
        self.prompt_label.setStyleSheet("font-family: Consolas; color: #73a9ff;")
        self.input = QLineEdit()
        self.input.setPlaceholderText("Type a Linux command")
        self.input.returnPressed.connect(self.run_command)
        line_layout.addWidget(self.prompt_label)
        line_layout.addWidget(self.input)
        layout.addLayout(line_layout)
        self.output.appendPlainText("Welcome to Linux Quest.\nType 'help' to see available commands.")

    def run_command(self) -> None:
        command = self.input.text().strip()
        if not command:
            return
        self.output.appendPlainText(self.shell.prompt() + command)
        result = self.shell.execute(command)
        if result == "__CLEAR__":
            self.output.clear()
        elif result:
            self.output.appendPlainText(result)
        self.prompt_label.setText(self.shell.prompt())
        self.input.clear()

    def prepare_command(self, command: str) -> None:
        self.input.setText(command)
        self.input.setFocus()


class ReferencePage(QWidget):
    def __init__(self, open_terminal: Callable[[str], None]) -> None:
        super().__init__()
        self.open_terminal = open_terminal
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        heading = QLabel("Linux Command Reference")
        heading.setStyleSheet("font-size: 24px; font-weight: 700;")
        layout.addWidget(heading)
        search = QLineEdit()
        search.setPlaceholderText("Search commands")
        layout.addWidget(search)

        commands = [
            ("pwd", "Print the current directory", "pwd"),
            ("ls", "List directory contents", "ls -l"),
            ("cd", "Change the current directory", "cd projects"),
            ("mkdir", "Create a directory", "mkdir practice"),
            ("touch", "Create an empty file", "touch notes.txt"),
            ("cat", "Display a file", "cat welcome.txt"),
            ("cp", "Copy a file", "cp welcome.txt copy.txt"),
            ("mv", "Move or rename an item", "mv copy.txt notes.txt"),
            ("rm", "Remove a file", "rm notes.txt"),
            ("grep", "Search text in a file", "grep Linux welcome.txt"),
            ("whoami", "Print the current user", "whoami"),
            ("history", "Show command history", "history"),
        ]
        list_widget = QListWidget()
        self.list_widget = list_widget
        for name, description, example in commands:
            list_widget.addItem(f"{name}  —  {description}\nExample: {example}")
        def update_filter(text: str) -> None:
            self.filter_reference(list_widget, text)

        search.textChanged.connect(update_filter)
        list_widget.itemDoubleClicked.connect(self.open_example)
        layout.addWidget(list_widget)

    @staticmethod
    def filter_reference(list_widget: QListWidget, text: str) -> None:
        needle = text.lower()
        for index in range(list_widget.count()):
            item = list_widget.item(index)
            item.setHidden(needle not in item.text().lower())

    def open_example(self, item: QListWidgetItem) -> None:
        self.open_terminal(item.text().split("Example: ", 1)[-1])


class LabPage(QWidget):
    def __init__(
        self,
        database: Database,
        shell: Shell,
        open_terminal: Callable[[str], None],
    ) -> None:
        super().__init__()
        self.database = database
        self.shell = shell
        self.open_terminal = open_terminal
        self.status_labels: dict[str, QLabel] = {}
        self.verify_buttons: dict[str, QPushButton] = {}
        self.verify_buttons = {}
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(12)
        heading = QLabel("Practice Lab")
        heading.setStyleSheet("font-size: 24px; font-weight: 700;")
        layout.addWidget(heading)
        for mission in MISSIONS:
            card = Card(mission.title, mission.objective)
            card_layout = card.content_layout
            status = QLabel()
            status.setProperty("class", "muted")
            status.setWordWrap(True)
            card_layout.addWidget(status)
            self.status_labels[mission.id] = status

            actions = QHBoxLayout()
            hint = QPushButton("Show hint")
            hint.setProperty("class", "secondary")
            hint.clicked.connect(
                lambda _checked=False, item=mission: self.show_hint(item.id)
            )
            terminal = QPushButton("Open terminal")
            terminal.setProperty("class", "secondary")
            terminal.clicked.connect(
                lambda _checked=False, item=mission: self.open_terminal(item.command)
            )
            verify = QPushButton("Verify mission")
            verify.setProperty("class", "primary")
            verify.clicked.connect(
                lambda _checked=False, item=mission: self.verify_mission(item)
            )
            actions.addWidget(hint)
            actions.addWidget(terminal)
            actions.addWidget(verify)
            self.verify_buttons[mission.id] = verify
            actions.addStretch()
            card_layout.addLayout(actions)
            layout.addWidget(card)
        layout.addStretch()
        self.refresh()

    def show_hint(self, mission_id: str) -> None:
        mission = next(item for item in MISSIONS if item.id == mission_id)
        self.status_labels[mission_id].setText(mission.hint)

    def verify_mission(self, mission: Mission) -> None:
        if not mission.validate(self.shell.fs):
            self.status_labels[mission.id].setText(
                "Not complete yet. Check the objective and try the hint."
            )
            return
        newly_completed = self.database.complete_mission(
            mission.id, mission.xp, len(MISSIONS)
        )
        if newly_completed:
            self.status_labels[mission.id].setText(
                f"Mission complete! +{mission.xp} XP."
            )
        else:
            self.status_labels[mission.id].setText("Mission already completed.")

    def refresh(self) -> None:
        for mission in MISSIONS:
            if self.database.is_mission_complete(mission.id):
                self.status_labels[mission.id].setText("Completed")


class ProgressPage(QWidget):
    def __init__(self, database: Database) -> None:
        super().__init__()
        self.database = database
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(12)
        heading = QLabel("Your Progress")
        heading.setStyleSheet("font-size: 24px; font-weight: 700;")
        layout.addWidget(heading)
        self.experience_card = Card("Experience", f"{database.get_xp()} XP")
        self.level_card = Card("Level", str(database.get_xp() // 100))
        self.mission_card = Card(
            "Missions",
            f"{database.completed_mission_count()}/{len(MISSIONS)} completed",
        )
        achievements = database.unlocked_achievements()
        achievement_text = "\n".join(
            f"{item['name']} — {item['description']}" for item in achievements
        ) or "No achievements unlocked yet."
        self.achievements_card = Card("Achievements", achievement_text)
        layout.addWidget(self.experience_card)
        layout.addWidget(self.level_card)
        layout.addWidget(self.mission_card)
        layout.addWidget(self.achievements_card)
        layout.addStretch()

    def refresh(self) -> None:
        xp = self.database.get_xp()
        self.experience_card.set_body_text(f"{xp} XP")
        self.level_card.set_body_text(str(xp // 100))
        self.mission_card.set_body_text(
            f"{self.database.completed_mission_count()}/{len(MISSIONS)} completed"
        )
        achievements = self.database.unlocked_achievements()
        text = "\n".join(
            f"{item['name']} — {item['description']}" for item in achievements
        ) or "No achievements unlocked yet."
        self.achievements_card.set_body_text(text)


class SettingsPage(QWidget):
    def __init__(self, database: Database) -> None:
        super().__init__()
        self.database = database
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(14)
        heading = QLabel("Settings")
        heading.setStyleSheet("font-size: 24px; font-weight: 700;")
        layout.addWidget(heading)

        text_size = QHBoxLayout()
        text_size.addWidget(QLabel("Text size"))
        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setRange(80, 125)
        slider.setValue(int(database.get_setting("font_scale") or "100"))
        slider.valueChanged.connect(self.save_font_scale)
        text_size.addWidget(slider)
        layout.addLayout(text_size)

        wsl_status = QLabel(
            "WSL is optional. Select this page to check for WSL. This version "
            "does not open real WSL sessions."
        )
        layout.addWidget(wsl_status)
        self.wsl_status = wsl_status
        layout.addStretch()

    def refresh(self) -> None:
        try:
            result = subprocess.run(
                ["wsl.exe", "-l", "-v"],
                capture_output=True,
                text=True,
                encoding="utf-16-le",
                errors="replace",
                timeout=5,
                check=False,
            )
            if result.returncode == 0:
                self.wsl_status.setText("WSL detection: available.")
            else:
                self.wsl_status.setText(
                    "WSL detection: no working distribution found. "
                    "The app did not install or change WSL."
                )
        except FileNotFoundError:
            self.wsl_status.setText(
                "WSL detection: wsl.exe is unavailable. The app did not install WSL."
            )
        except subprocess.TimeoutExpired:
            self.wsl_status.setText("WSL detection timed out; try again later.")
        except OSError as exc:
            self.wsl_status.setText(f"WSL detection failed: {exc}")

    def save_font_scale(self, value: int) -> None:
        self.database.set_setting("font_scale", str(value))
        font = QApplication.font()
        font.setPointSizeF(10 * value / 100)
        QApplication.setFont(font)


class MainWindow(QMainWindow):
    def __init__(self, database: Database, shell: Shell) -> None:
        super().__init__()
        self.database = database
        self.setWindowTitle("Linux Quest")
        self.resize(1120, 720)

        root = QWidget()
        root_layout = QHBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(210)
        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(12, 18, 12, 14)
        brand = QLabel("  LINUX QUEST")
        brand.setStyleSheet("font-size: 13px; font-weight: 800; letter-spacing: 1px;")
        side_layout.addWidget(brand)
        side_layout.addSpacing(18)

        self.pages = QStackedWidget()
        self.terminal = TerminalPage(shell)
        self.learning = LearningPage(database, shell, self.open_terminal)
        self.pages.addWidget(DashboardPage(database))
        self.pages.addWidget(self.learning)
        self.pages.addWidget(self.terminal)
        self.pages.addWidget(ReferencePage(self.open_terminal))
        self.pages.addWidget(LabPage(database, shell, self.open_terminal))
        self.pages.addWidget(ProgressPage(database))
        self.pages.addWidget(SettingsPage(database))

        nav_names = [
            "Dashboard", "Learn", "Terminal", "Command Reference",
            "Practice Lab", "Progress", "Settings",
        ]
        self.nav_buttons: list[QPushButton] = []
        for index, name in enumerate(nav_names):
            button = QPushButton(name)
            button.setObjectName("nav")
            button.setCheckable(True)
            button.clicked.connect(lambda _checked=False, i=index: self.switch_page(i))
            side_layout.addWidget(button)
            self.nav_buttons.append(button)
        side_layout.addStretch()
        root_layout.addWidget(sidebar)
        root_layout.addWidget(self.pages)

        self.setCentralWidget(root)
        font_scale = int(database.get_setting("font_scale") or "100")
        application_font = QApplication.font()
        application_font.setPointSizeF(10 * font_scale / 100)
        QApplication.setFont(application_font)
        self.switch_page(0)
        self.setStyleSheet(DARK_STYLE)

    def switch_page(self, index: int) -> None:
        self.pages.setCurrentIndex(index)
        page = self.pages.widget(index)
        refresh = getattr(page, "refresh", None)
        if callable(refresh):
            refresh()
        for button_index, button in enumerate(self.nav_buttons):
            button.setChecked(button_index == index)

    def open_terminal(self, command: str) -> None:
        self.switch_page(2)
        self.terminal.prepare_command(command)
