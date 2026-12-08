"""Portal publisher: the ONLY code that needs to be added to the shared pipeline_monitor.py.

Copy this file next to pipeline_monitor.py and call publish_* wherever PipelineMonitor already reports to MyDataWorks.
Pipelines themselves are not touched. Everything is configured through environment variables:

    PORTAL_STATUS_URL=http://monitor01:8000/api/pipeline-status
    PORTAL_LOG_URL=http://monitor01:8000/api/pipeline-log
    PORTAL_ALERT_URL=http://monitor01:8000/api/pipeline-alert
    PORTAL_API_KEY=<same value as INGEST_API_KEY on the portal>
    PORTAL_TIMEOUT_SECONDS=3

If PORTAL_STATUS_URL is not set nothing is sent, so the change is safe to deploy before the portal exists.
Monitoring must never break a pipeline: every failure is swallowed.
Uses only the standard library (no pip install needed on the servers).
"""
import json
import os
import urllib.request


def _post(url_env: str, payload: dict) -> None:
    url = os.getenv(url_env)
    if not url:
        return
    headers = {"Content-Type": "application/json"}
    if os.getenv("PORTAL_API_KEY"):
        headers["X-API-Key"] = os.environ["PORTAL_API_KEY"]
    try:
        req = urllib.request.Request(url, data=json.dumps(payload, default=str).encode("utf-8"), headers=headers, method="POST")
        urllib.request.urlopen(req, timeout=float(os.getenv("PORTAL_TIMEOUT_SECONDS", "3"))).read()
    except Exception:
        pass  # never raise into the pipeline


def publish_status(**fields) -> None:
    """pipeline_id, pipeline_name, job_id, status (RUNNING|COMPLETED|FAILED), start_time, end_time, duration,
    metadata, error_message, error_details, environment, server"""
    _post("PORTAL_STATUS_URL", fields)


def publish_log(**fields) -> None:
    """pipeline_id, job_id, level (INFO|WARNING|ERROR), message, timestamp"""
    _post("PORTAL_LOG_URL", fields)


def publish_alert(**fields) -> None:
    """pipeline_id, job_id, alert_type, severity (critical|warning|info), message"""
    _post("PORTAL_ALERT_URL", fields)
