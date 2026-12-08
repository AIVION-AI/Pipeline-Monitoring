"""Ingest endpoints called by PipelineMonitor on production servers. HTTP layer only: validate, authenticate, delegate."""
import secrets
from typing import Optional, Union
from fastapi import APIRouter, Depends, Header, HTTPException
import config, container as c
from models.schemas import PipelineAlertIn, PipelineLogIn, PipelineStatusIn

def require_key(x_api_key: Optional[str] = Header(None)):
    if config.INGEST_API_KEY and not (x_api_key and secrets.compare_digest(x_api_key, config.INGEST_API_KEY)):
        raise HTTPException(401, "Invalid or missing X-API-Key")

router = APIRouter(prefix="/api", tags=["ingest"])

def _call(fn, *a):
    try: return fn(*a)
    except KeyError as e: raise HTTPException(404, f"Unknown pipeline {e}; auto-registration is disabled")
    except ValueError as e: raise HTTPException(400, str(e))

@router.get("/health")
def health(): return {"status": "ok", "ingest_auth": bool(config.INGEST_API_KEY)}

@router.post("/pipeline-status", dependencies=[Depends(require_key)])
def pipeline_status(body: PipelineStatusIn): return _call(c.adapter.receive_status, body.model_dump())

@router.post("/pipeline-log", dependencies=[Depends(require_key)])
def pipeline_log(body: Union[PipelineLogIn, list[PipelineLogIn]]):
    items = body if isinstance(body, list) else [body]
    return _call(c.adapter.receive_logs, [i.model_dump() for i in items])

@router.post("/pipeline-alert", dependencies=[Depends(require_key)])
def pipeline_alert(body: Union[PipelineAlertIn, list[PipelineAlertIn]]):
    items = body if isinstance(body, list) else [body]
    return _call(c.adapter.receive_alerts, [i.model_dump() for i in items])

@router.post("/admin/reset", dependencies=[Depends(require_key)])
def reset_all_data():
    """Wipe every collection (demo reset). Disabled unless INGEST_API_KEY is configured."""
    if not config.INGEST_API_KEY: raise HTTPException(403, "Set INGEST_API_KEY to enable reset")
    for repo in (c.repos.pipelines, c.repos.runs, c.repos.logs, c.repos.alerts, c.repos.docs): repo.replace_all([])
    return {"reset": True}
