# Deployment Guide: GitHub, Render, Vercel, and local testing

Architecture of the demo:

```
Fake production pipelines (your laptop, Windows Task Scheduler)
   -> PipelineMonitor -> POST /api/pipeline-status | pipeline-log | pipeline-alert
        -> Backend on Render (FastAPI + SQLite)
              -> Frontend on Vercel (React) reads the same API
```

The dashboard shows only API-generated data: the deployed backend never seeds sample data and never runs its own scheduler (`AUTO_SEED=false`, `SCHEDULER_ENABLED=false`). A fresh database means an empty dashboard until the first pipeline event arrives.

## 1. What goes to GitHub

The same project you have now, plus the new files. `.gitignore` already excludes `node_modules`, `.venv`, `.env`, `*.db`, `storage/*.json` (old sample data), and the fake pipelines' `output/` and `logs/` folders.

Use a **private** repository, and never commit real pipeline code, `.env` files, SAS tokens, API keys or company data.

```
git init
git add .
git commit -m "Pipeline monitoring portal"
git branch -M main
git remote add origin https://github.com/<you>/<repo>.git
git push -u origin main
```

## 2. Local testing (do this first)

**Backend**
```
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env          # sqlite, no seed, no scheduler, INGEST_API_KEY=change-me
uvicorn main:app --reload --port 8000
```
Check http://localhost:8000/health and http://localhost:8000/version. Delete an old `portal.db` if you want a clean start.

**Frontend**
```
cd frontend
copy .env.example .env          # VITE_API_URL=http://localhost:8000
npm install
npm run dev                     # http://localhost:5173 (empty until pipelines report)
```

**Fake pipelines**
```
cd fake_pipeline
pip install -r requirements.txt
copy .env.example .env          # PORTAL_* urls point to localhost; PORTAL_API_KEY must equal INGEST_API_KEY
python client_funds_fake.py     # one run: RUNNING, then COMPLETED or FAILED
python run_all_loop.py 60       # optional: all five, repeating, no Task Scheduler needed
```

**Schedule them with Windows Task Scheduler** (as the real pipelines are):
```
.\scheduler\register_tasks.ps1        # CF and MW every 1 min, FX 2, LP 3, BlackRock 5
.\scheduler\unregister_tasks.ps1      # remove them again
```
Each task runs `python <script>` with the working directory set to the folder, so `.env` is found. If tasks do not run, open Task Scheduler, find "PMP-Fake-*", and check Last Run Result.

Container option: `docker compose up --build` starts the API on port 8000 (API key `change-me`).

## 3. Render (backend)

1. Render dashboard, New, **Blueprint** (uses `render.yaml`), or New, Web Service with root directory `backend`, build `pip install -r requirements.txt`, start `uvicorn main:app --host 0.0.0.0 --port $PORT`.
2. Connect the GitHub repository and deploy. `INGEST_API_KEY` is generated; copy it from Environment.
3. Set `CORS_ORIGINS` to your Vercel URL (comma-separate several). Redeploy after changing it.
4. Verify: `https://<service>.onrender.com/health` and `/version` (should show `"storage":"sqlite"`).

**Free tier limits (checked against Render's documentation):**
- The filesystem is ephemeral: the SQLite file is **lost on every restart, redeploy and spin-down**. History then starts again from empty, and pipelines re-register themselves on their next event.
- Free services spin down after 15 minutes without traffic and take about a minute to wake. Your fake pipelines, which post every minute while your laptop is on, keep it awake. The first request after a sleep can time out; the PipelineMonitor retries.
- Persistent disks are paid only. For history that survives, use a paid instance with a disk, or a Postgres database (a new `PostgresRepository` implementing `Repository`; services stay unchanged). Free Render Postgres databases expire after 30 days.

## 4. Vercel (frontend)

1. Import the GitHub repo, set **Root Directory** to `frontend` (Vite is auto-detected; `vercel.json` handles page refreshes on routes like `/pipelines/CF001`).
2. Add environment variable `VITE_API_URL=https://<service>.onrender.com` (no trailing slash), then deploy.
3. Add the resulting Vercel URL to `CORS_ORIGINS` on Render.

## 5. Point the fake pipelines at the deployed API

Edit `fake_pipeline\.env`:
```
PORTAL_STATUS_URL=https://<service>.onrender.com/api/pipeline-status
PORTAL_LOG_URL=https://<service>.onrender.com/api/pipeline-log
PORTAL_ALERT_URL=https://<service>.onrender.com/api/pipeline-alert
PORTAL_API_KEY=<INGEST_API_KEY from Render>
```
Run one script, then open the Vercel URL. Pipelines appear automatically (name from `job_name`, owner and frequency from the optional fields).

## 6. Clearing data

`curl -X POST https://<service>.onrender.com/api/admin/reset -H "X-API-Key: <key>"` empties everything (works only when `INGEST_API_KEY` is set). Records older than `RETENTION_DAYS` (default 30) are also purged at startup.

## 7. From fake to real pipelines

The fake scripts keep the real structure: `PipelineMonitor(...)`, `with monitor.monitor_execution(): metrics = main()`, `monitor.update_metadata(metrics)`. To onboard a real pipeline, copy the portal-publishing parts of `fake_pipeline/pipeline_monitor.py` into the shared `pipeline_monitor.py` and set the `PORTAL_*` variables on the server. No portal, frontend or pipeline-script change. Details are in `PRODUCTION_MIGRATION_GUIDE.md`.

## 8. Known limits

- The services read whole tables, which is fine for a demo (tens of thousands of rows) but should become SQL queries before production.
- Documentation pages for auto-registered pipelines show "TBD" (no edit screen yet).
- Free-tier cold starts make the first page load slow.
