"""Alert rules shared by BOTH sources (scheduler-generated and API-generated runs)."""
import uuid
from utils import iso, now

class AlertService:
    def __init__(self, repos): self.r = repos

    def raise_alert(self, p: dict, alert_type: str, severity: str, message: str, timestamp: str | None = None) -> dict:
        return self.r.alerts.add(dict(alert_id="ALT-" + uuid.uuid4().hex[:8].upper(), timestamp=timestamp or iso(now()),
                                      pipeline_id=p["pipeline_id"], pipeline_name=p["name"],
                                      alert_type=alert_type, severity=severity, message=message))

    def evaluate_run(self, p: dict, run: dict):
        """Call once when a run reaches a terminal state (success / failed)."""
        if run["status"] == "failed":
            return self.raise_alert(p, "Run Failure", "critical", run.get("error") or "Run failed", run["end_time"])
        if run["status"] != "success": return None
        prev = sorted((x for x in self.r.runs.find(pipeline_id=p["pipeline_id"])
                       if x["run_id"] != run["run_id"] and x["status"] in ("success", "failed") and x["start_time"] < run["start_time"]),
                      key=lambda x: x["start_time"])
        if prev and prev[-1]["status"] == "failed":
            return self.raise_alert(p, "Recovered", "info", "Pipeline recovered after failure", run["end_time"])
        ok = [x["duration_seconds"] for x in prev if x["status"] == "success" and x.get("duration_seconds")]
        dur = run.get("duration_seconds") or 0
        if len(ok) >= 5 and dur > 1.5 * sum(ok) / len(ok):
            return self.raise_alert(p, "Slow Run", "warning", f"Runtime {dur}s exceeds 1.5x average", run["end_time"])
        return None
