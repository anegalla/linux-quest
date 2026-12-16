from pathlib import Path

from database.repository import Database


def test_database_migration_and_xp(tmp_path: Path) -> None:
    db = Database(tmp_path / "test.sqlite3")
    db.migrate()
    assert db.get_xp() == 0
    assert db.award_xp(10, "test") == 10


def test_lesson_completion(tmp_path: Path) -> None:
    db = Database(tmp_path / "test.sqlite3")
    db.migrate()
    assert not db.is_lesson_complete("what-is-linux")
    db.complete_lesson("what-is-linux")
    assert db.is_lesson_complete("what-is-linux")


def test_progress_survives_reopen_and_mission_rewards_are_idempotent(tmp_path: Path) -> None:
    path = tmp_path / "test.sqlite3"
    db = Database(path)
    db.migrate()
    assert db.complete_mission("first", 20, 2)
    assert not db.complete_mission("first", 20, 2)
    assert db.get_xp() == 20
    assert db.is_mission_complete("first")
    assert [item["id"] for item in db.unlocked_achievements()] == ["first-mission"]

    reopened = Database(path)
    reopened.migrate()
    assert reopened.get_xp() == 20
    assert reopened.is_mission_complete("first")
    assert reopened.complete_lesson("terminal-basics") is None
    assert reopened.completed_lesson_count() == 1
    assert reopened.complete_mission("second", 30, 2)
    assert reopened.get_xp() == 50
    assert {item["id"] for item in reopened.unlocked_achievements()} == {
        "first-mission", "all-missions",
    }
