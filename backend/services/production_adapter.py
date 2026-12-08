"""SOURCE 2: external production pipelines.

Receives events pushed by the shared PipelineMonitor class on the production servers and stores them through the
SAME repositories and models as simulated runs, so the dashboard and every page work unchanged.
Read-only: nothing here starts, stops or schedules a pipeline.

EXTENSION POINT (Phase 2): a TaskSchedulerAdapter would sit next to this class to trigger/cancel scheduled tasks.
"""
import json, re, uuid
import config
from utils import iso, now, parse, to_utc_iso

class ProductionPipelineAdapter:
    SOURCE = "production"
    STATUS_MAP = {"RUNNING": "running", "COMPLETED": "success", "FAILED": "failed"}

    def __init__(self, repos, alerts): self.r, self.alerts = repos, alerts

    # ---------- public API ----------
    def receive_status(self, ev: dict) -> dict:
        p, warnings = self._pipeline(ev)
        tz = config.INGEST_NAIVE_TZ
        start_in = to_utc_iso(ev.get("start_time"), tz)
        job_id = ev.get("job_id") or (re.sub(r"\W", "", start_in) if start_in else uuid.uuid4().hex[:12])
        run_id = f"{p['pipeline_id']}-{job_id}"
        old = self.r.runs.get(run_id)
        status = self.STATUS_MAP[ev["status"]]
        if old and old["status"] != "running" and status == "running":      # late/duplicate RUNNING after completion
            return dict(run_id=run_id, status=old["status"], created=False, warnings=warnings + ["late RUNNING event ignored"])
        start = start_in or (old or {}).get("start_time") or iso(now())
        end = None if status == "running" else (to_utc_iso(ev.get("end_time"), tz) or iso(now()))
        dur = ev.get("duration")
        if dur is None and end: dur = (parse(end) - parse(start)).total_seconds()
        run = dict(run_id=run_id, pipeline_id=p["pipeline_id"], pipeline_name=p["name"], status=status, start_time=start,
                   end_time=end, duration_seconds=round(dur, 1) if dur is not None else None,
                   environment=ev.get("environment") or p["environment"], triggered_by="external",
                   error=ev.get("error_message"), error_details=ev.get("error_details"), metadata=ev.get("metadata") or {},
                   job_id=job_id, job_name=ev.get("job_name"), source=self.SOURCE)
        changed = not old or old["status"] != status
        self.r.runs.upsert(run_id, run)
        if changed and config.SYNTHESIZE_STATUS_LOGS: self._status_log(p, run)
        if changed and status in ("success", "failed"): self.alerts.evaluate_run(p, run)
        return dict(run_id=run_id, status=status, created=old is None, warnings=warnings)

    def receive_logs(self, entries: list[dict]) -> dict:
        rows, warnings = [], []
        for e in entries:
            p, w = self._pipeline(e); warnings += w
            rows.append(dict(log_id="LOG-" + uuid.uuid4().hex[:12], timestamp=to_utc_iso(e.get("timestamp"), config.INGEST_NAIVE_TZ) or iso(now()),
                             level=e["level"], message=e["message"], pipeline_id=p["pipeline_id"], pipeline_name=p["name"],
                             run_id=f"{p['pipeline_id']}-{e['job_id']}" if e.get("job_id") else None))
        self.r.logs.add_many(rows)
        return dict(accepted=len(rows), warnings=sorted(set(warnings)))

    def receive_alerts(self, entries: list[dict]) -> dict:
        warnings = []
        for e in entries:
            p, w = self._pipeline(e); warnings += w
            self.alerts.raise_alert(p, e["alert_type"], e["severity"], e["message"],
                                    to_utc_iso(e.get("timestamp"), config.INGEST_NAIVE_TZ))
        return dict(accepted=len(entries), warnings=sorted(set(warnings)))

    # ---------- helpers ----------
    def _pipeline(self, ev: dict):
        pid = ev["pipeline_id"]; p = self.r.pipelines.get(pid); warnings = []
        if not p:
            if not config.AUTO_REGISTER_PIPELINES: raise KeyError(pid)
            name = ev.get("pipeline_name") or ev.get("job_name") or pid
            p = dict(pipeline_id=pid, name=name, owner=ev.get("owner") or "Unassigned", frequency=ev.get("frequency") or "External", type="python",
                     execution_mode="external", script_path=None, server=ev.get("server"), task_name=None,
                     environment=ev.get("environment") or "PROD", enabled=True, source=self.SOURCE)
            self.r.pipelines.add(p)
            self.r.docs.add(dict(pipeline_id=pid, purpose="TBD", source="TBD", target="TBD", schedule="External", owner="Unassigned",
                                 business_description="Auto-registered from a production status event. Complete this documentation.",
                                 troubleshooting=[], runbook=[]))
        elif p.get("source", "simulated") != self.SOURCE:
            warnings.append(f"{pid} is registered as '{p.get('source', 'simulated')}'; disable the simulated twin or use a new pipeline_id")
        patch = {k: ev[k] for k in ("owner", "frequency") if ev.get(k) and p.get(k) in ("Unassigned", "External")}
        if ev.get("server") and not p.get("server"): patch["server"] = ev["server"]
        if patch: p = self.r.pipelines.update(pid, patch)
        return p, warnings

    def _status_log(self, p, run):
        level, msg = {"running": ("INFO", "Job started"),
                      "success": ("INFO", f"Job completed in {run['duration_seconds']}s"),
                      "failed": ("ERROR", run.get("error") or "Job failed")}[run["status"]]
        if run["status"] == "success" and run["metadata"]: msg += f"; metadata={json.dumps(run['metadata'], default=str)}"
        self.r.logs.upsert(f"{run['run_id']}-status-{run['status']}",
                           dict(log_id=f"{run['run_id']}-status-{run['status']}", timestamp=run["end_time"] or run["start_time"],
                                level=level, message=msg, pipeline_id=p["pipeline_id"], pipeline_name=p["name"], run_id=run["run_id"]))
