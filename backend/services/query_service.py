"""Filtering for runs / logs / alerts. Pure functions over repository output."""
from utils import with_source

def _between(ts, date_from, date_to):
    d = (ts or "")[:10]
    return (not date_from or d >= date_from) and (not date_to or d <= date_to)

class QueryService:
    def __init__(self, repos): self.r = repos

    def runs(self, pipeline_id=None, status=None, date_from=None, date_to=None, limit=1000, source=None):
        rows = [x for x in self.r.runs.all() if (not pipeline_id or x["pipeline_id"] == pipeline_id)
                and (not status or x["status"] == status) and (not source or with_source(x)["source"] == source) and _between(x["start_time"], date_from, date_to)]
        return [with_source(r) for r in sorted(rows, key=lambda x: x["start_time"], reverse=True)[:limit]]

    def logs(self, pipeline_id=None, level=None, q=None, run_id=None, date_from=None, date_to=None, limit=500):
        q = q.lower() if q else None
        rows = [x for x in self.r.logs.all() if (not pipeline_id or x["pipeline_id"] == pipeline_id)
                and (not level or x["level"] == level) and (not run_id or x["run_id"] == run_id)
                and (not q or q in x["message"].lower()) and _between(x["timestamp"], date_from, date_to)]
        return sorted(rows, key=lambda x: x["timestamp"], reverse=True)[:limit]

    def alerts(self, pipeline_id=None, severity=None, date_from=None, date_to=None, limit=500):
        rows = [x for x in self.r.alerts.all() if (not pipeline_id or x["pipeline_id"] == pipeline_id)
                and (not severity or x["severity"] == severity) and _between(x["timestamp"], date_from, date_to)]
        return sorted(rows, key=lambda x: x["timestamp"], reverse=True)[:limit]
