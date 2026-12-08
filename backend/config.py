"""Central configuration. Everything environment-specific lives here (env vars override)."""
import os
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parent / ".env")
except ImportError:
    pass

BACKEND_DIR = Path(__file__).resolve().parent
STORAGE_DIR = Path(os.getenv("STORAGE_DIR", BACKEND_DIR.parent / "storage"))
STORAGE_BACKEND = os.getenv("STORAGE_BACKEND", "json")          # json | sqlite | postgres | azure_sql (future)
SCHEDULER_ENABLED = os.getenv("SCHEDULER_ENABLED", "true").lower() == "true"
SCHEDULER_INTERVAL_SECONDS = int(os.getenv("SCHEDULER_INTERVAL_SECONDS", "60"))
AUTO_SEED = os.getenv("AUTO_SEED", "true").lower() == "true"
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")

# --- Production ingest (Phase 1, read-only monitoring) ---
INGEST_API_KEY = os.getenv("INGEST_API_KEY", "")                  # empty = no auth (local dev ONLY)
INGEST_NAIVE_TZ = os.getenv("INGEST_NAIVE_TZ", "UTC")             # timezone assumed for timestamps without an offset, e.g. Europe/London
AUTO_REGISTER_PIPELINES = os.getenv("AUTO_REGISTER_PIPELINES", "true").lower() == "true"
SYNTHESIZE_STATUS_LOGS = os.getenv("SYNTHESIZE_STATUS_LOGS", "true").lower() == "true"

# --- Deployment ---
SQLITE_PATH = Path(os.getenv("SQLITE_PATH", STORAGE_DIR / "portal.db"))
APP_VERSION = os.getenv("APP_VERSION", "0.2.0")
RETENTION_DAYS = int(os.getenv("RETENTION_DAYS", "30"))           # 0 = keep everything
