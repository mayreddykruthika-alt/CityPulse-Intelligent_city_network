import os
import sys
import tempfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "backend"))
sys.path.insert(0, str(PROJECT_ROOT))

# Tests must never touch the real database
os.environ["CITYPULSE_DB_PATH"] = str(Path(tempfile.mkdtemp()) / "test.db")

# ...and must not contact a real controller
os.environ["PT_MONITOR_ENABLED"] = "false"

from app.database.initialize import initialize_database  # noqa: E402

initialize_database()
