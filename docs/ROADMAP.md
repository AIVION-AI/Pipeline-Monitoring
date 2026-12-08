# Roadmap: from MVP to production

| Upgrade | Approach | Code extension point |
|---|---|---|
| Azure SQL / PostgreSQL | Implement `Repository` with SQLAlchemy; add indexes on `pipeline_id`, `start_time` | `repositories/__init__.py` |
| Azure Entra ID SSO | Validate JWT bearer tokens with a FastAPI dependency; use MSAL in React | `api/routes.py` router dependencies |
| Role-based access | Map Entra groups to roles (viewer, operator, admin); guard POST routes | same dependency |
| Task Scheduler integration | Implement `remote_task_scheduler` executor (`schtasks /S`, WinRM, or read Task Scheduler event logs) | `services/executors.py` |
| Production pipeline monitor integration | Add a read-only "collector" that ingests run results from servers into the Run/Log repositories | new service next to `ExecutionService._persist` |
| Teams / email alerts | `Notifier` interface called when an alert is created | `ExecutionService._persist` |
| Live log streaming | Server-sent events or WebSocket endpoint tailing the log repository | `api/routes.py` |
| Pipeline dependency mapping | Add `depends_on: [pipeline_id]` to the pipeline record; render a graph page | `models/schemas.py`, new page |
| Scheduler control | Pause/resume endpoints that toggle `enabled` (already exposed at `PATCH /pipelines/{id}/enabled`) | `scheduler/scheduler.py` |
| Triggering from portal | `POST /run-pipeline/{id}` already routes through the executor registry | `services/executors.py` |
