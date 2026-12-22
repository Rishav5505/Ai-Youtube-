"""Create and restore-test an offline SQLite and demo media snapshot."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import shutil
import sqlite3
import tempfile
from contextlib import closing


def verify(root):
    with closing(
        sqlite3.connect((root / "toonnova.db").resolve().as_uri() + "?mode=ro", uri=True)
    ) as db:
        assert db.execute("pragma integrity_check").fetchone() == ("ok",)
        assert not db.execute("pragma foreign_key_check").fetchall()
        for key, report in db.execute(
            "select job_id, output from generation_jobs where status='COMPLETED' and provider in ('mock','local-piper') and job_type='video'"
        ):
            for name, item in json.loads(report).items():
                file = root / "media" / key / name
                if not file.resolve().is_relative_to(root.resolve()):
                    raise ValueError("Outside backup")
                assert hashlib.sha256(file.read_bytes()).hexdigest() == item["sha256"]


if __name__ == "__main__":
    source = Path("data/toonnova.db")
    if not source.is_file():
        raise FileNotFoundError(source)
    dest = Path("data/backups") / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    dest.mkdir(parents=True)
    with closing(sqlite3.connect(source)) as live, closing(
        sqlite3.connect(dest / "toonnova.db")
    ) as copy:
        live.backup(copy)
    shutil.copytree("output", dest / "media")
    with tempfile.TemporaryDirectory() as tmp:
        restored = Path(tmp) / "restore"
        shutil.copytree(dest, restored)
        verify(restored)
    print("Verified restored snapshot", dest)
