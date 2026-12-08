from collections import defaultdict
from datetime import timedelta
from utils import now, parse, with_source
from .executors import RUNNING

def _stats(runs):
    done = [r for r in runs if r["status"] in ("success", "failed")]
    ok = [r for r in done if r["status"] == "success"]
    bad = [r for r in done if r["status"] == "failed"]
    srt = sorted(runs, key=lambda r: r["start_time"])
    return dict(
        total_runs=len(done), success_pct=round(100 * len(ok) / len(done), 1) if done else None,
        failure_pct=round(100 * len(bad) / len(done), 1) if done else None,
        avg_runtime=round(sum(r["duration_seconds"] for r in done) / len(done), 1) if done else None,
        last_run=srt[-1]["start_time"] if srt else None, last_status=srt[-1]["status"] if srt else None,
        last_failure=max((r["start_time"] for r in bad), default=None))

def _status(p, st):
    if not p.get("enabled", True): return "disabled"
    if p["pipeline_id"] in RUNNING or st["last_status"] == "running": return "running"
    if st["last_status"] == "failed": return "failed"
    return "healthy" if st["last_run"] else "unknown"

class MetricsService:
    def __init__(self, repos): self.r = repos

    def list_pipelines(self):
        by = defaultdict(list)
        for run in self.r.runs.all(): by[run["pipeline_id"]].append(run)
        out = []
        for p in self.r.pipelines.all():
            st = _stats(by[p["pipeline_id"]])
            out.append({**p, **st, "status": _status(p, st), "server": p.get("server") or ("localhost" if p.get("source", "simulated") == "simulated" else "—"), "source": p.get("source", "simulated")})
        return out

    def pipeline_detail(self, pid):
        p = self.r.pipelines.get(pid)
        if not p: return None
        runs = sorted(self.r.runs.find(pipeline_id=pid), key=lambda r: r["start_time"], reverse=True)
        st = _stats(runs)
        logs = sorted(self.r.logs.find(pipeline_id=pid), key=lambda l: l["timestamp"], reverse=True)[:200]
        alerts = sorted(self.r.alerts.find(pipeline_id=pid), key=lambda a: a["timestamp"], reverse=True)[:25]
        return {**p, **st, "status": _status(p, st), "server": p.get("server") or ("localhost" if p.get("source", "simulated") == "simulated" else "—"), "source": p.get("source", "simulated"),
                "runs": [with_source(r) for r in runs[:100]], "alerts": alerts, "logs": logs, "documentation": self.r.docs.get(pid)}

    def dashboard(self):
        pipes = self.list_pipelines()
        runs = self.r.runs.all()
        cutoff = now() - timedelta(days=30)
        recent = [r for r in runs if parse(r["start_time"]) >= cutoff and r["status"] not in ("cancelled", "running")]
        today = now().date().isoformat()
        ok = [r for r in recent if r["status"] == "success"]
        count = lambda s: sum(1 for p in pipes if p["status"] == s)
        # MTTR: failure start -> next success end; MTBF: gap between consecutive failures
        by = defaultdict(list)
        for r in recent: by[r["pipeline_id"]].append(r)
        rec, gaps = [], []
        for rs in by.values():
            rs.sort(key=lambda r: r["start_time"]); fail_t = None; last_fail = None
            for r in rs:
                if r["status"] == "failed":
                    if last_fail: gaps.append((parse(r["start_time"]) - last_fail).total_seconds() / 3600)
                    last_fail = parse(r["start_time"]); fail_t = fail_t or last_fail
                elif fail_t:
                    rec.append((parse(r["end_time"]) - fail_t).total_seconds() / 60); fail_t = None
        days = defaultdict(lambda: dict(success=0, failed=0, rt=[]))
        for r in recent:
            d = days[r["start_time"][:10]]
            d["success" if r["status"] == "success" else "failed"] += 1; d["rt"].append(r["duration_seconds"])
        trend = [dict(date=k, success=v["success"], failed=v["failed"], avg_runtime=round(sum(v["rt"]) / len(v["rt"]), 1))
                 for k, v in sorted(days.items())]
        failed = sorted([r for r in recent if r["status"] == "failed"], key=lambda r: r["start_time"], reverse=True)
        top = defaultdict(int)
        for r in failed: top[r["pipeline_name"]] += 1
        return dict(
            cards=dict(total=len(pipes), healthy=count("healthy"), failed=count("failed"), running=count("running"),
                       disabled=count("disabled"), runs_today=sum(1 for r in runs if r["start_time"][:10] == today),
                       success_rate=round(100 * len(ok) / len(recent), 1) if recent else 0,
                       avg_runtime=round(sum(r["duration_seconds"] for r in recent) / len(recent), 1) if recent else 0,
                       mttr_minutes=round(sum(rec) / len(rec), 1) if rec else 0,
                       mtbf_hours=round(sum(gaps) / len(gaps), 1) if gaps else 0),
            trend=trend, recent_failures=[with_source(r) for r in failed[:8]],
            top_failed=[dict(pipeline=k, failures=v) for k, v in sorted(top.items(), key=lambda x: -x[1])[:5]],
            recent_runs=[with_source(r) for r in sorted(runs, key=lambda r: r["start_time"], reverse=True)[:10]])
