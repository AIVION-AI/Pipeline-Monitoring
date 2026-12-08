"""Data contracts. Records are plain dicts in storage so any repository backend can hold them.

Run   : run_id, pipeline_id, pipeline_name, status(success|failed|cancelled), start_time, end_time,
        duration_seconds, environment, triggered_by(scheduler|manual|retry), error
Log   : log_id, timestamp, level(INFO|WARNING|ERROR), message, pipeline_id, pipeline_name, run_id
Alert : alert_id, timestamp, pipeline_id, pipeline_name, alert_type, severity(critical|warning|info), message
"""
from typing import Literal, Optional
from typing import Any
from pydantic import BaseModel, field_validator

ExecutionMode = Literal["local", "external", "remote_task_scheduler", "azure_function", "rest_trigger"]

class PipelineIn(BaseModel):
    name: str
    owner: str
    frequency: str
    environment: str = "DEV"
    execution_mode: ExecutionMode = "local"
    type: str = "python"
    script_path: Optional[str] = None     # local
    server: Optional[str] = None          # remote_task_scheduler
    task_name: Optional[str] = None       # remote_task_scheduler
    enabled: bool = True
    source: Optional[str] = None          # simulated | production (derived from execution_mode when omitted)


# ---------------- Ingest contracts (production PipelineMonitor -> portal) ----------------
_STATUS_ALIASES = {"SUCCESS": "COMPLETED", "SUCCEEDED": "COMPLETED", "FAILURE": "FAILED", "ERROR": "FAILED", "STARTED": "RUNNING"}
_LEVEL_ALIASES = {"WARN": "WARNING", "CRITICAL": "ERROR", "FATAL": "ERROR", "DEBUG": "INFO"}
_SEVERITY_ALIASES = {"error": "critical", "fatal": "critical", "warn": "warning"}

class PipelineStatusIn(BaseModel):
    pipeline_id: str
    pipeline_name: Optional[str] = None
    job_id: Optional[str] = None            # one id per execution; RUNNING and COMPLETED/FAILED events share it
    job_name: Optional[str] = None
    status: Literal["RUNNING", "COMPLETED", "FAILED"]
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    duration: Optional[float] = None        # seconds
    metadata: dict = {}
    error_message: Optional[str] = None
    error_details: Optional[Any] = None
    environment: Optional[str] = None
    server: Optional[str] = None
    owner: Optional[str] = None             # optional: used when auto-registering a pipeline
    frequency: Optional[str] = None

    @field_validator("status", mode="before")
    @classmethod
    def _status(cls, v):
        u = str(v).upper(); return _STATUS_ALIASES.get(u, u)

class PipelineLogIn(BaseModel):
    pipeline_id: str
    pipeline_name: Optional[str] = None
    job_id: Optional[str] = None
    level: Literal["INFO", "WARNING", "ERROR"] = "INFO"
    message: str
    timestamp: Optional[str] = None

    @field_validator("level", mode="before")
    @classmethod
    def _level(cls, v):
        u = str(v).upper(); return _LEVEL_ALIASES.get(u, u)

class PipelineAlertIn(BaseModel):
    pipeline_id: str
    pipeline_name: Optional[str] = None
    job_id: Optional[str] = None
    alert_type: str = "Pipeline Alert"
    severity: Literal["critical", "warning", "info"] = "warning"
    message: str
    timestamp: Optional[str] = None

    @field_validator("severity", mode="before")
    @classmethod
    def _sev(cls, v):
        l = str(v).lower(); return _SEVERITY_ALIASES.get(l, l)
