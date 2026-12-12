"""Isolated test environment.

backend.main reads PHOTO_DIR, DATA_DIR and DB_PATH from the environment when it
is imported, so they are pointed at a temporary folder here, before any test
module imports the app. The tests start from an empty album and never read the
real photos or write to the repository's data/ folder.
"""
import os
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TMP = Path(tempfile.mkdtemp(prefix="thelovewalk-tests-"))
os.environ.update({
    "PHOTO_DIR": str(TMP / "fotos"),
    "DATA_DIR": str(TMP / "data"),
    "DB_PATH": str(TMP / "data" / "the_love_walk.sqlite3"),
})
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def pytest_unconfigure(config):
    shutil.rmtree(TMP, ignore_errors=True)
