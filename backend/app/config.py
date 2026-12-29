"""Settings from backend/.env (real environment variables win)."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

PT_CONTROLLER_URL = os.environ.get("PT_CONTROLLER_URL") or "http://127.0.0.1:58000"
PT_CONTROLLER_USERNAME = os.environ.get("PT_CONTROLLER_USERNAME", "")
PT_CONTROLLER_PASSWORD = os.environ.get("PT_CONTROLLER_PASSWORD", "")
PT_POLL_SECONDS = float(os.environ.get("PT_POLL_SECONDS") or 5)
PT_SETTLE_SECONDS = float(os.environ.get("PT_SETTLE_SECONDS") or 20)
PT_MONITOR_ENABLED = os.environ.get("PT_MONITOR_ENABLED", "true").lower() != "false"
