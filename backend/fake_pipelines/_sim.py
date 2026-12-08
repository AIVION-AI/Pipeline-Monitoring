"""Shared ETL simulator. Emits JSON log lines on stdout; exits 1 on simulated failure.
A real script can be onboarded unchanged if it follows this stdout contract, or the executor
for its execution_mode can translate its native logs."""
import json, random, sys, time
from datetime import datetime, timezone

FAILURES = ["Network timeout while connecting to source (30s)", "SharePoint unavailable: HTTP 503",
            "Blob upload failure: container 'etl-output' returned HTTP 500", "Missing source file: expected input not found"]

def emit(level, message):
    print(json.dumps({"ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                      "level": level, "message": message}), flush=True)

def simulate(name, fail_rate=0.1):
    rows = random.randint(800, 60000)
    steps = ["Connecting to source", "Downloading data", f"Validating records ({rows} rows)",
             "Transforming data", "Uploading output"]
    fail_at = random.randrange(0, len(steps)) if random.random() < fail_rate else None
    emit("INFO", f"[{name}] Job started")
    for i, step in enumerate(steps):
        emit("INFO", step)
        time.sleep(random.uniform(0.3, 1.0))
        if i == 2 and random.random() < 0.15:
            emit("WARNING", f"{random.randint(1, 25)} malformed records skipped")
        if i == fail_at:
            emit("ERROR", random.choice(FAILURES)); emit("ERROR", f"[{name}] Job failed")
            sys.exit(1)
    emit("INFO", f"Metric records_processed={rows}")
    emit("INFO", "Completed successfully")
