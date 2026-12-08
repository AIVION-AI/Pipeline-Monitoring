# Production Migration Guide

How the monitoring portal moves from a simulated MVP to monitoring the real production pipelines, **without rewriting pipelines, moving them, changing the frontend or rebuilding the dashboard**.

Phase 1 (this guide) is **read-only monitoring**. The portal receives status events; it never starts, stops or schedules a pipeline, and it stores no server usernames or passwords. Nothing depends on RDP.

## 1. Current MVP architecture

```
Frontend (React)  ->  API layer  ->  Services  ->  Repositories  ->  JSON storage

SOURCE 1  Simulated:   APScheduler -> ExecutionService -> LocalPythonExecutor -> fake_pipelines/*.py
                                                  \
                                                   -> AlertService -> repositories   (same models)
                                                  /
SOURCE 2  Production:  POST /api/pipeline-* -> ProductionPipelineAdapter -> repositories
```

Both sources write the same Run, Log and Alert records. Every run and pipeline has a `source` field (`simulated` or `production`), shown in the Source column of Execution History and Pipeline History. Records created before this field existed are treated as `simulated`, so no data migration is needed.

New and changed building blocks:

| File | Role |
|---|---|
| `backend/api/ingest_routes.py` | `/api/pipeline-status`, `/api/pipeline-log`, `/api/pipeline-alert`, `/api/health`; API-key check; no business logic |
| `backend/services/production_adapter.py` | `ProductionPipelineAdapter`: `receive_status()`, `receive_logs()`, `receive_alerts()` |
| `backend/services/alert_service.py` | Alert rules (failure, recovered, slow run) shared by both sources |
| `backend/services/executors.py` | New `external` execution mode: read-only, never run by the scheduler |
| `backend/repositories/*` | New `upsert()` so repeated events for one job update a single run |
| `integration/portal_publisher.py` | Small module for the shared `pipeline_monitor.py` |

## 2. Current production architecture

```
Windows Task Scheduler -> Python pipeline script -> PipelineMonitor -> MyDataWorks Monitoring API
```

Pipelines run on dedicated Windows servers. Users reach them by RDP. `PipelineMonitor` already reports RUNNING, COMPLETED and FAILED with `job_id`, `pipeline_id`, `job_name`, `start_time`, `end_time`, `duration`, `metadata`, `error_message` and `error_details`.

## 3. Integration steps

1. **Deploy the backend** on an internal host (for example `http://monitor01:8000`). Set `STORAGE_DIR`, `INGEST_API_KEY` (a long random value), `INGEST_NAIVE_TZ` (for example `Europe/London`) and `SCHEDULER_ENABLED=false` if you no longer want simulated runs there. Allow inbound TCP 8000 from the pipeline servers only.
2. **Check connectivity** from a pipeline server: `curl http://monitor01:8000/api/health` should return `{"status":"ok","ingest_auth":true}`.
3. **Send a test event**:
   ```
   curl -X POST http://monitor01:8000/api/pipeline-status -H "Content-Type: application/json" -H "X-API-Key: <key>" ^
     -d "{\"pipeline_id\":\"CF001\",\"pipeline_name\":\"Client Funds\",\"status\":\"COMPLETED\",\"start_time\":\"2026-11-29T10:00:00\",\"end_time\":\"2026-11-29T10:05:00\",\"duration\":300,\"metadata\":{\"rows_processed\":15000}}"
   ```
4. **Update `pipeline_monitor.py`** (section 4) and set the four `PORTAL_*` environment variables on each server (machine-level variables, or in the scheduled task's environment).
5. **Open the portal.** Unknown `pipeline_id`s are auto-registered as production pipelines (owner "Unassigned", mode `external`). Fix owner, frequency and documentation on the Configuration and Documentation pages. Set `AUTO_REGISTER_PIPELINES=false` if you prefer to register every pipeline first (use mode `external` on the Configuration page); unknown IDs then get HTTP 404.
6. **Avoid ID collisions.** The seeded simulated pipelines use IDs such as `CF001`. If a production pipeline uses the same ID its runs are stored with `source: production` under that pipeline, but the simulated scheduler would keep adding runs too. Disable the simulated twin (`PATCH /pipelines/CF001/enabled?enabled=false`) or use a different ID. The API response includes a warning when this happens.
7. **Retire the simulated data** when ready: set `SCHEDULER_ENABLED=false`, or filter with `GET /runs?source=production`.

## 4. Required changes in PipelineMonitor

Current:

```
PipelineMonitor -> MyDataWorks
```

Future:

```
PipelineMonitor -> MyDataWorks
PipelineMonitor -> Monitoring Portal
```

Only `pipeline_monitor.py` changes. Copy `integration/portal_publisher.py` beside it and, wherever the class already sends RUNNING, COMPLETED or FAILED to MyDataWorks, make one extra call. This is a sketch; adapt the names to the real class:

```python
from portal_publisher import publish_status

# when execution starts (RUNNING)
publish_status(pipeline_id=self.pipeline_id, pipeline_name=self.job_name, job_id=self.job_id,
               status="RUNNING", start_time=self.start_time.isoformat())

# on success (COMPLETED)
publish_status(pipeline_id=self.pipeline_id, pipeline_name=self.job_name, job_id=self.job_id, status="COMPLETED",
               start_time=self.start_time.isoformat(), end_time=end.isoformat(), duration=seconds, metadata=self.metadata)

# on exception (FAILED)
publish_status(pipeline_id=self.pipeline_id, pipeline_name=self.job_name, job_id=self.job_id, status="FAILED",
               start_time=self.start_time.isoformat(), end_time=end.isoformat(), duration=seconds,
               error_message=str(exc), error_details=traceback_text)
```

Configuration (environment variables, nothing hard-coded):

```
PORTAL_STATUS_URL=http://monitor01:8000/api/pipeline-status
PORTAL_LOG_URL=http://monitor01:8000/api/pipeline-log
PORTAL_ALERT_URL=http://monitor01:8000/api/pipeline-alert
PORTAL_API_KEY=<same as INGEST_API_KEY>
```

Behaviour: if `PORTAL_STATUS_URL` is empty nothing is sent; calls time out after 3 seconds; failures are swallowed so a portal outage never fails a pipeline. `job_id` must be the same for the RUNNING event and the final event of one execution. Timestamps without an offset are interpreted in `INGEST_NAIVE_TZ`.

## 5. API endpoints

All POST endpoints require the header `X-API-Key` when `INGEST_API_KEY` is set (leave it unset only for local development). Status values are case-insensitive; `SUCCESS`, `FAILURE`, `ERROR` and `STARTED` are accepted as aliases.

| Endpoint | Body | Behaviour |
|---|---|---|
| `GET /api/health` | none | connectivity check |
| `POST /api/pipeline-status` | `pipeline_id`, `status` (RUNNING, COMPLETED, FAILED), optional `pipeline_name`, `job_id`, `job_name`, `start_time`, `end_time`, `duration`, `metadata`, `error_message`, `error_details`, `environment`, `server` | creates or updates the run `<pipeline_id>-<job_id>`; idempotent; a late RUNNING after completion is ignored; adds a status log line; raises alerts on FAILED, recovery and slow runs |
| `POST /api/pipeline-log` | one object or a list: `pipeline_id`, `message`, optional `job_id`, `level`, `timestamp` | appends log lines, linked to the run when `job_id` is given |
| `POST /api/pipeline-alert` | one object or a list: `pipeline_id`, `message`, optional `severity`, `alert_type`, `job_id`, `timestamp` | stores alerts |

Status mapping: RUNNING becomes `running`, COMPLETED becomes `success`, FAILED becomes `failed`. Running runs are excluded from success-rate, runtime, MTTR and MTBF until they finish. The run list also supports `GET /runs?source=production|simulated`.

Known limit: a run whose COMPLETED or FAILED event never arrives (for example the server crashed) stays `running`. A stale-run timeout is a sensible next step.

## 6. Future: Task Scheduler integration (Phase 2, not implemented)

```
Portal -> Task Scheduler Adapter -> Windows Scheduled Tasks
```

- Implement a `TaskSchedulerExecutor` in `services/executors.py` and register it for `remote_task_scheduler` (the pipeline record already carries `server` and `task_name`). `PipelineExecutor.run_pipeline`, `cancel_pipeline` and `get_status` map to start, end and query of the task.
- Run the adapter as a **service account on the portal host** with the minimum rights to start, stop and read specific tasks (for example via WinRM or `schtasks /S`). Do not store per-user passwords, do not automate RDP.
- Trigger and status events still come back through `/api/pipeline-status`, so the UI keeps working. Then replace the `external` mode with the new executor per pipeline by changing its configuration.
- Add role-based access before enabling any control action.

## 7. Future: Azure SQL migration

1. Add `repositories/sql_repository.py` implementing `Repository`, including `upsert` as `MERGE` and `find` as `WHERE`.
2. Return it from `build_repositories()` when `STORAGE_BACKEND=azure_sql`.
3. Create tables with indexes on `pipeline_id` and `start_time`; keep `metadata` and `error_details` as JSON columns.
4. Copy existing data once: read each JSON repository with `all()` and write it with `replace_all()`.
5. Services, ingest endpoints, adapter and frontend stay unchanged. Use managed identity or Key Vault for the connection string.

## 8. Future: Entra ID authentication

- **Users (UI):** register an app in Entra ID, sign users in with MSAL in the React app, and validate the JWT in a FastAPI dependency on the `api/routes.py` router. Map Entra groups to roles (viewer, operator, admin).
- **Pipelines (ingest):** replace the shared `INGEST_API_KEY` with a per-pipeline-server credential, ideally an Entra app registration (client credentials) so tokens can be revoked per server. Until then use HTTPS behind an internal reverse proxy and restrict the source IPs.
- Serve the backend over HTTPS (`monitoring.company.local`) before sending real data.
