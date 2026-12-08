# Pipeline Monitoring Portal

FastAPI + SQLite backend, React/Vite/Tailwind/Recharts frontend. Receives status, logs and alerts from pipelines over HTTP (`/api/pipeline-status`, `/api/pipeline-log`, `/api/pipeline-alert`) and shows them on a live dashboard. Read-only monitoring (Phase 1).

Start with **docs/DEPLOYMENT_GUIDE.md** (local run, GitHub, Render, Vercel). Production onboarding is in **docs/PRODUCTION_MIGRATION_GUIDE.md**; the roadmap is in **docs/ROADMAP.md**.

```
backend/    FastAPI app: api/ (routes), services/, repositories/ (JSON + SQLite), scheduler/, fake_pipelines/ (built-in simulator)
frontend/   React app (Vite)
docs/       guides
integration/portal_publisher.py   stand-alone publisher snippet
render.yaml, docker-compose.yml, .gitignore
```
The fake *production* pipelines live in a separate folder (`fake_pipeline`) and talk to this portal over HTTP only.

Quick local start: `cd backend; copy .env.example .env; pip install -r requirements.txt; uvicorn main:app --reload` and `cd frontend; copy .env.example .env; npm install; npm run dev`.
