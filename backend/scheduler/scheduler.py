"""APScheduler wrapper mimicking Windows Task Scheduler: a recurring trigger that launches enabled jobs.
Skips pipelines already running (like Task Scheduler's 'do not start a new instance') and modes without an executor."""
import logging
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from apscheduler.schedulers.background import BackgroundScheduler
import config
from utils import now
from services.executors import get_executor, RUNNING

log = logging.getLogger("scheduler")

def build_scheduler(container) -> BackgroundScheduler:
    pool = ThreadPoolExecutor(max_workers=8)

    def tick():
        for p in container.repos.pipelines.all():
            if not p.get("enabled", True) or p["pipeline_id"] in RUNNING: continue
            if not get_executor(p["execution_mode"]).supported: continue
            pool.submit(_safe_run, p["pipeline_id"])

    def _safe_run(pid):
        try: container.execution.run(pid, "scheduler")
        except Exception as e: log.warning("run %s skipped: %s", pid, e)

    s = BackgroundScheduler()
    s.add_job(tick, "interval", seconds=config.SCHEDULER_INTERVAL_SECONDS, id="tick",
              next_run_time=now() + timedelta(seconds=5), max_instances=1)
    return s
