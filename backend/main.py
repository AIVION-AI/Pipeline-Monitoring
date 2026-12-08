from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import config, container
from api.routes import router
from api.ingest_routes import router as ingest_router
from scheduler.scheduler import build_scheduler
from services.seed_service import seed

@asynccontextmanager
async def lifespan(app):
    if config.AUTO_SEED and container.repos.pipelines.count() == 0:
        print("Seeding sample data:", seed(container.repos))
    if config.RETENTION_DAYS > 0:
        from datetime import timedelta
        from utils import now, iso
        cutoff = iso(now() - timedelta(days=config.RETENTION_DAYS))
        for repo in (container.repos.runs, container.repos.logs, container.repos.alerts): repo.purge_before(cutoff)
    sched = build_scheduler(container) if config.SCHEDULER_ENABLED else None
    if sched: sched.start()
    yield
    if sched: sched.shutdown(wait=False)

app = FastAPI(title="Pipeline Monitoring Portal", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=config.CORS_ORIGINS, allow_methods=["*"], allow_headers=["*"])
app.include_router(router)
app.include_router(ingest_router)

@app.get("/health")
def health(): return {"status": "ok"}

@app.get("/version")
def version():
    return {"version": config.APP_VERSION, "storage": config.STORAGE_BACKEND, "scheduler": config.SCHEDULER_ENABLED,
            "ingest_auth": bool(config.INGEST_API_KEY)}
