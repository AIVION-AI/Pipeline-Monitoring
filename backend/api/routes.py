"""HTTP layer only: parse input, call a service, shape the response. No storage access, no business logic."""
from typing import Optional
from fastapi import APIRouter, HTTPException
import container as c
from models.schemas import PipelineIn

router = APIRouter()

def _call(fn, *a, **k):
    try: return fn(*a, **k)
    except KeyError: raise HTTPException(404, "Pipeline not found")
    except NotImplementedError as e: raise HTTPException(501, str(e))
    except ValueError as e: raise HTTPException(400, str(e))

@router.get("/dashboard")
def dashboard(): return c.metrics.dashboard()

@router.get("/pipelines")
def pipelines(): return c.metrics.list_pipelines()

@router.get("/pipeline/{pid}")
def pipeline(pid: str):
    d = c.metrics.pipeline_detail(pid)
    if not d: raise HTTPException(404, "Pipeline not found")
    return d

@router.post("/pipelines", status_code=201)
def create_pipeline(body: PipelineIn): return _call(c.pipelines.create, body.model_dump())

@router.patch("/pipelines/{pid}/enabled")
def set_enabled(pid: str, enabled: bool):
    return _call(lambda: c.pipelines.set_enabled(pid, enabled) or (_ for _ in ()).throw(KeyError(pid)))

@router.get("/runs")
def runs(pipeline_id: Optional[str] = None, status: Optional[str] = None, date_from: Optional[str] = None,
         date_to: Optional[str] = None, limit: int = 1000, source: Optional[str] = None):
    return c.queries.runs(pipeline_id, status, date_from, date_to, limit, source)

@router.get("/logs")
def logs(pipeline_id: Optional[str] = None, level: Optional[str] = None, q: Optional[str] = None,
         run_id: Optional[str] = None, date_from: Optional[str] = None, date_to: Optional[str] = None, limit: int = 500):
    return c.queries.logs(pipeline_id, level, q, run_id, date_from, date_to, limit)

@router.get("/alerts")
def alerts(pipeline_id: Optional[str] = None, severity: Optional[str] = None, date_from: Optional[str] = None,
           date_to: Optional[str] = None, limit: int = 500):
    return c.queries.alerts(pipeline_id, severity, date_from, date_to, limit)

@router.get("/documentation")
def documentation(pipeline_id: Optional[str] = None):
    if pipeline_id:
        d = c.repos.docs.get(pipeline_id)
        if not d: raise HTTPException(404, "No documentation")
        return d
    names = {p["pipeline_id"]: p["name"] for p in c.repos.pipelines.all()}
    return [{**d, "name": names.get(d["pipeline_id"], d["pipeline_id"])} for d in c.repos.docs.all()]

@router.post("/run-pipeline/{pid}")
def run_pipeline(pid: str): return _call(c.execution.run, pid, "manual")

@router.post("/retry/{pid}")
def retry(pid: str): return _call(c.execution.run, pid, "retry")

@router.post("/cancel/{pid}")
def cancel(pid: str): return {"cancelled": _call(c.execution.cancel, pid)}
