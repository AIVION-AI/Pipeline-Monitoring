from datetime import datetime, timezone

def now() -> datetime:
    return datetime.now(timezone.utc)

def iso(d: datetime) -> str:
    return d.isoformat(timespec="seconds")

def parse(s: str) -> datetime:
    return datetime.fromisoformat(s)

from zoneinfo import ZoneInfo

def with_source(run: dict) -> dict:
    """Runs created before the `source` field existed are simulated."""
    return run if "source" in run else {**run, "source": "simulated"}

def to_utc_iso(value, naive_tz: str = "UTC"):
    """Normalise any ISO timestamp to UTC (naive values are assumed to be in `naive_tz`)."""
    if not value: return None
    d = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    if d.tzinfo is None: d = d.replace(tzinfo=ZoneInfo(naive_tz))
    return iso(d.astimezone(timezone.utc))
