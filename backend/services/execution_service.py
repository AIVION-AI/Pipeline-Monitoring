"""Scheduler / manual execution (SOURCE 1: simulated pipelines the portal itself runs)."""
import uuid
from utils import now, iso
from .executors import get_executor, RUNNING

class ExecutionService:
    def __init__(self, repos, alerts): self.r, self.alerts = repos, alerts

    def run(self, pipeline_id: str, triggered_by="scheduler") -> dict:
        p = self.r.pipelines.get(pipeline_id)
        if not p: raise KeyError(pipeline_id)
        if not p.get("enabled", True): raise ValueError("Pipeline is disabled")
        if pipeline_id in RUNNING: raise ValueError("Pipeline is already running")
        ex = get_executor(p["execution_mode"])
        RUNNING.add(pipeline_id)
        start = now()
        try:
            res = ex.retry_pipeline(p) if triggered_by == "retry" else ex.run_pipeline(p)
        finally:
            RUNNING.discard(pipeline_id)
        return self._persist(p, res, start, now(), triggered_by)

    def cancel(self, pipeline_id: str) -> bool:
        p = self.r.pipelines.get(pipeline_id)
        return bool(p) and get_executor(p["execution_mode"]).cancel_pipeline(pipeline_id)

    def status(self, pipeline_id: str) -> str:
        p = self.r.pipelines.get(pipeline_id)
        return get_executor(p["execution_mode"]).get_status(pipeline_id)

    def _persist(self, p, res, start, end, triggered_by):
        rid = "RUN-" + uuid.uuid4().hex[:8].upper()
        run = dict(run_id=rid, pipeline_id=p["pipeline_id"], pipeline_name=p["name"], status=res.status,
                   start_time=iso(start), end_time=iso(end), duration_seconds=round((end - start).total_seconds(), 1),
                   environment=p["environment"], triggered_by=triggered_by, error=res.error,
                   source=p.get("source", "simulated"))
        self.r.runs.add(run)
        self.r.logs.add_many([dict(log_id=f"{rid}-{i}", timestamp=l.get("ts") or iso(end), level=l["level"],
                                   message=l["message"], pipeline_id=p["pipeline_id"], pipeline_name=p["name"],
                                   run_id=rid) for i, l in enumerate(res.logs)])
        self.alerts.evaluate_run(p, run)
        return run
