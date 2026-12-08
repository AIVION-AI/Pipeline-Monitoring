"""Repository factory. EXTENSION POINT: add `sql_repository.py` implementing Repository and branch here on STORAGE_BACKEND."""
from dataclasses import dataclass
import config
from .base import Repository
from .json_repository import JsonRepository
from .sqlite_repository import SqliteDatabase, SqliteRepository

@dataclass
class Repositories:
    pipelines: Repository
    runs: Repository
    logs: Repository
    alerts: Repository
    docs: Repository

def build_repositories() -> Repositories:
    if config.STORAGE_BACKEND == "json":
        d = config.STORAGE_DIR
        return Repositories(
            pipelines=JsonRepository(d / "pipelines.json", "pipeline_id"),
            runs=JsonRepository(d / "runs.json", "run_id"),
            logs=JsonRepository(d / "logs.json", "log_id"),
            alerts=JsonRepository(d / "alerts.json", "alert_id"),
            docs=JsonRepository(d / "documentation.json", "pipeline_id"),
        )
    if config.STORAGE_BACKEND == "sqlite":
        db = SqliteDatabase(config.SQLITE_PATH)
        return Repositories(
            pipelines=SqliteRepository(db, "pipelines", "pipeline_id"),
            runs=SqliteRepository(db, "runs", "run_id", sort_field="start_time"),
            logs=SqliteRepository(db, "logs", "log_id", sort_field="timestamp"),
            alerts=SqliteRepository(db, "alerts", "alert_id", sort_field="timestamp"),
            docs=SqliteRepository(db, "docs", "pipeline_id"),
        )
    raise NotImplementedError(f"Storage backend '{config.STORAGE_BACKEND}' not implemented yet (see docs/ROADMAP.md)")
