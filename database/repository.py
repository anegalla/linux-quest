from contextlib import contextmanager
import sqlite3
from pathlib import Path
from typing import Generator, Optional


class Database:
    def __init__(self, path: Path) -> None:
        self.path = path

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    @contextmanager
    def connection(self) -> Generator[sqlite3.Connection, None, None]:
        connection = self.connect()
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def migrate(self) -> None:
        with self.connection() as db:
            db.executescript(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL DEFAULT 'Learner',
                    xp INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS lesson_progress (
                    id INTEGER PRIMARY KEY,
                    lesson_id TEXT NOT NULL,
                    state TEXT NOT NULL DEFAULT 'not_started',
                    completed_at TEXT,
                    UNIQUE(lesson_id)
                );
                CREATE TABLE IF NOT EXISTS xp_transactions (
                    id INTEGER PRIMARY KEY,
                    amount INTEGER NOT NULL,
                    reason TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS command_favourites (
                    command TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS learning_history (
                    id INTEGER PRIMARY KEY,
                    activity TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS mission_progress (
                    id INTEGER PRIMARY KEY,
                    mission_id TEXT NOT NULL UNIQUE,
                    completed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS achievements (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    description TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS user_achievements (
                    achievement_id TEXT PRIMARY KEY REFERENCES achievements(id),
                    unlocked_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS schema_migrations (
                    version INTEGER PRIMARY KEY,
                    applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                """
            )
            db.execute("INSERT OR IGNORE INTO users(id, name, xp) VALUES (1, 'Learner', 0)")
            db.execute("INSERT OR IGNORE INTO schema_migrations(version) VALUES (1)")
            db.executemany(
                "INSERT OR IGNORE INTO achievements(id, name, description) VALUES (?, ?, ?)",
                [
                    ("first-mission", "First Steps", "Complete your first mission."),
                    ("all-missions", "Quest Completed", "Complete all available missions."),
                ],
            )

    def get_xp(self) -> int:
        with self.connection() as db:
            return int(db.execute("SELECT xp FROM users WHERE id = 1").fetchone()["xp"])

    def award_xp(self, amount: int, reason: str) -> int:
        with self.connection() as db:
            db.execute("UPDATE users SET xp = xp + ? WHERE id = 1", (amount,))
            db.execute(
                "INSERT INTO xp_transactions(amount, reason) VALUES (?, ?)",
                (amount, reason),
            )
            return int(db.execute("SELECT xp FROM users WHERE id = 1").fetchone()["xp"])

    def complete_lesson(self, lesson_id: str) -> None:
        with self.connection() as db:
            db.execute(
                """
                INSERT INTO lesson_progress(lesson_id, state, completed_at)
                VALUES (?, 'completed', CURRENT_TIMESTAMP)
                ON CONFLICT(lesson_id) DO UPDATE SET
                    state = 'completed',
                    completed_at = CURRENT_TIMESTAMP
                """,
                (lesson_id,),
            )

    def completed_lesson_count(self) -> int:
        with self.connection() as db:
            return int(db.execute(
                "SELECT COUNT(*) FROM lesson_progress WHERE state = 'completed'"
            ).fetchone()[0])

    def complete_mission(self, mission_id: str, xp: int, total_missions: int) -> bool:
        if xp <= 0:
            raise ValueError("Mission XP must be positive")
        if total_missions <= 0:
            raise ValueError("Total missions must be positive")
        with self.connection() as db:
            cursor = db.execute(
                "INSERT OR IGNORE INTO mission_progress(mission_id) VALUES (?)",
                (mission_id,),
            )
            if cursor.rowcount == 0:
                return False
            db.execute("UPDATE users SET xp = xp + ? WHERE id = 1", (xp,))
            db.execute(
                "INSERT INTO xp_transactions(amount, reason) VALUES (?, ?)",
                (xp, f"Completed mission: {mission_id}"),
            )
            db.execute(
                "INSERT OR IGNORE INTO user_achievements(achievement_id) "
                "VALUES ('first-mission')"
            )
            completed = int(db.execute(
                "SELECT COUNT(*) FROM mission_progress"
            ).fetchone()[0])
            if completed >= total_missions:
                db.execute(
                    "INSERT OR IGNORE INTO user_achievements(achievement_id) "
                    "VALUES ('all-missions')"
                )
            return True

    def is_mission_complete(self, mission_id: str) -> bool:
        with self.connection() as db:
            return db.execute(
                "SELECT 1 FROM mission_progress WHERE mission_id = ?",
                (mission_id,),
            ).fetchone() is not None

    def completed_mission_count(self) -> int:
        with self.connection() as db:
            return int(db.execute(
                "SELECT COUNT(*) FROM mission_progress"
            ).fetchone()[0])

    def unlocked_achievements(self) -> list[sqlite3.Row]:
        with self.connection() as db:
            return list(db.execute(
                """
                SELECT a.id, a.name, a.description, ua.unlocked_at
                FROM user_achievements ua
                JOIN achievements a ON a.id = ua.achievement_id
                ORDER BY ua.unlocked_at
                """
            ))

    def is_lesson_complete(self, lesson_id: str) -> bool:
        with self.connection() as db:
            row = db.execute(
                "SELECT 1 FROM lesson_progress WHERE lesson_id = ? AND state = 'completed'",
                (lesson_id,),
            ).fetchone()
            return row is not None

    def set_setting(self, key: str, value: str) -> None:
        with self.connection() as db:
            db.execute(
                "INSERT INTO settings(key, value) VALUES (?, ?) "
                "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                (key, value),
            )

    def get_setting(self, key: str, default: Optional[str] = None) -> Optional[str]:
        with self.connection() as db:
            row = db.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
            return row["value"] if row else default
