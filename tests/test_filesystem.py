from pathlib import PurePosixPath

from simulator.filesystem import VirtualFileSystem


def test_path_resolution_stays_inside_virtual_root() -> None:
    filesystem = VirtualFileSystem()
    assert filesystem.resolve("../../../../Windows") == PurePosixPath("/Windows")
    assert filesystem.get_entry("../../../../Windows") is None
    assert filesystem.get_entry("/") is filesystem.root


def test_snapshot_rejects_missing_current_directory() -> None:
    filesystem = VirtualFileSystem()
    snapshot = filesystem.to_json().replace("/home/learner", "/missing", 1)
    try:
        VirtualFileSystem.from_json(snapshot)
    except ValueError as exc:
        assert "current directory" in str(exc)
    else:
        raise AssertionError("Invalid snapshot was accepted")
