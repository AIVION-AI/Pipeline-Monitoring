"""Generates 30 days of realistic history: 500+ runs, 100+ alerts, 5000+ log lines, plus docs."""
import random, uuid
from datetime import timedelta
from utils import now, iso

PIPELINES = [
 ("CF001", "Client Funds", "Data Engineering", "Every 3 hours", 3, "PROD", "LONAPP01", "client_funds", 0.12),
 ("FX001", "FX Rates", "Market Data", "Every 6 hours", 6, "PROD", "LONAPP02", "fx_rates", 0.08),
 ("LP001", "LP Data", "Investment Ops", "Every 6 hours", 6, "PROD", "LONAPP01", "lp_data", 0.15),
 ("BR001", "BlackRock", "Custodian Feeds", "Daily 06:00", 24, "PROD", "NYAPP01", "blackrock", 0.10),
 ("IE001", "ICE EOD", "Market Data", "Daily 22:00", 24, "PROD", "LONAPP02", "ice_eod", 0.10),
]
FAILS = ["Network timeout while connecting to source (30s)", "SharePoint unavailable: HTTP 503",
         "Blob upload failure: container 'etl-output' returned HTTP 500", "Missing source file: expected input not found"]
STEPS = ["Authenticating with source", "Connecting to source", "Downloading data", "Validating records ({n} rows)", "Transforming data", "Uploading output", "Archiving source file"]
DOC = {
 "Client Funds": ("Consolidate client fund positions for reporting.", "Fund admin SFTP", "Azure Blob: clientfunds/"),
 "FX Rates": ("Publish daily and intraday FX rates to downstream models.", "Vendor REST API", "Azure Blob: fx/"),
 "LP Data": ("Load limited-partner capital activity.", "SharePoint list", "Azure Blob: lp/"),
 "BlackRock": ("Ingest BlackRock holdings files.", "BlackRock SFTP", "Azure Blob: blackrock/"),
 "ICE EOD": ("Load ICE end-of-day pricing.", "ICE data feed", "Azure Blob: ice/eod/"),
}
TROUBLE = [
 {"symptom": "Network timeout", "action": "Check VPN/firewall to the source; re-run once connectivity is restored."},
 {"symptom": "SharePoint unavailable", "action": "Check Microsoft 365 service health; retry after 15 minutes."},
 {"symptom": "Blob upload failure", "action": "Verify the storage account key/SAS token and container permissions."},
 {"symptom": "Missing source file", "action": "Confirm the upstream provider delivered the file; contact the owner."}]
RUNBOOK = ["Open the failed run in the portal and read the ERROR log line.", "Match it to the troubleshooting guide.",
           "Fix the cause, then use Retry on the pipeline page.", "If it fails twice, escalate to the pipeline owner."]

def seed(repos, days=30, rng_seed=7):
    rng = random.Random(rng_seed)
    end = now(); runs, logs, alerts = [], [], []
    pipes = [dict(pipeline_id=i, name=n, owner=o, frequency=f, type="python", execution_mode="local",
                  script_path=f"./fake_pipelines/{s}.py", environment=env, server=srv, task_name=None, enabled=True)
             for i, n, o, f, _, env, srv, s, _ in PIPELINES]
    pipes.append(dict(pipeline_id="MW001", name="MarketWatch", owner="Market Data", frequency="Every 15 min",
                      type="python", execution_mode="remote_task_scheduler", script_path=None, environment="PROD",
                      server="LONAPP03", task_name="MarketWatchJob", enabled=False))
    def log(ts, lvl, msg, p, rid): logs.append(dict(log_id=f"{rid}-{len(logs)}", timestamp=iso(ts), level=lvl,
                                                     message=msg, pipeline_id=p[0], pipeline_name=p[1], run_id=rid))
    for p in PIPELINES:
        pid, name, _, _, hrs, env, _, _, fr = p
        t = end - timedelta(days=days); prev_failed = False; durs = []
        while t < end - timedelta(minutes=10):
            rid = "RUN-" + uuid.UUID(int=rng.getrandbits(128)).hex[:8].upper()
            n = rng.randint(800, 60000); fail = rng.random() < fr; base = rng.uniform(25, 140) * (1.8 if fail else 1)
            slow = (not fail) and rng.random() < 0.08
            dur = round(base * (2.2 if slow else 1), 1); cur = t; log(cur, "INFO", f"[{name}] Job started", p, rid)
            fail_at = rng.randrange(0, 7) if fail else None
            for i, s in enumerate(STEPS):
                cur += timedelta(seconds=dur / 6); log(cur, "INFO", s.format(n=n), p, rid)
                if "Validating" in s and rng.random() < 0.2: log(cur, "WARNING", f"{rng.randint(1, 25)} malformed records skipped", p, rid)
                if i == fail_at: break
            err = rng.choice(FAILS) if fail else None
            if fail: log(cur, "ERROR", err, p, rid); log(cur, "ERROR", f"[{name}] Job failed", p, rid)
            else: log(cur, "INFO", f"Metric records_processed={n}", p, rid); log(cur, "INFO", "Completed successfully", p, rid)
            e = t + timedelta(seconds=dur)
            runs.append(dict(run_id=rid, pipeline_id=pid, pipeline_name=name, status="failed" if fail else "success",
                             start_time=iso(t), end_time=iso(e), duration_seconds=dur, environment=env,
                             triggered_by="scheduler", error=err))
            def alert(typ, sev, msg): alerts.append(dict(alert_id="ALT-" + uuid.UUID(int=rng.getrandbits(128)).hex[:8].upper(),
                timestamp=iso(e), pipeline_id=pid, pipeline_name=name, alert_type=typ, severity=sev, message=msg))
            if fail: alert("Run Failure", "critical", err)
            elif prev_failed: alert("Recovered", "info", "Pipeline recovered after failure")
            elif slow: alert("Slow Run", "warning", f"Runtime {dur}s exceeds 1.5x average")
            if not fail: durs.append(dur)
            prev_failed = fail; t += timedelta(hours=hrs, minutes=rng.randint(-5, 5))
    repos.pipelines.replace_all(pipes); repos.runs.replace_all(runs); repos.logs.replace_all(logs); repos.alerts.replace_all(alerts)
    repos.docs.replace_all([dict(pipeline_id=p["pipeline_id"], purpose=DOC.get(p["name"], ("Market data ingestion.",) * 3)[0],
        source=DOC.get(p["name"], ("", "Vendor feed", "Azure Blob"))[1], target=DOC.get(p["name"], ("", "", "Azure Blob"))[2],
        schedule=p["frequency"], owner=p["owner"], business_description=f"{p['name']} supports downstream reporting and risk. Delays affect morning reporting.",
        troubleshooting=TROUBLE, runbook=RUNBOOK) for p in pipes])
    return dict(pipelines=len(pipes), runs=len(runs), logs=len(logs), alerts=len(alerts))
