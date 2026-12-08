"""Pipeline Abstraction Layer.

The UI and API only know `execution_mode` (a string in the pipeline config). Each mode maps to a
PipelineExecutor. Onboarding a production pipeline = new config record whose mode has an executor.

EXTENSION POINTS (stubs below): remote_task_scheduler (schtasks /S, pywinrm or Task Scheduler COM),
azure_function (HTTP trigger + run-status poll), rest_trigger (POST to a trigger URL).
"""
import json, subprocess, sys, threading
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
import config

RUNNING: set[str] = set()   # pipeline_ids currently executing (in-process; use a DB/lock table when multi-instance)

@dataclass
class ExecutionResult:
    status: str                                   # success | failed | cancelled
    logs: list[dict] = field(default_factory=list)  # {ts, level, message}
    error: str | None = None

class PipelineExecutor(ABC):
    supported = True
    @abstractmethod
    def run_pipeline(self, pipeline: dict) -> ExecutionResult: ...
    def retry_pipeline(self, pipeline: dict) -> ExecutionResult:
        return self.run_pipeline(pipeline)
    @abstractmethod
    def cancel_pipeline(self, pipeline_id: str) -> bool: ...
    def get_status(self, pipeline_id: str) -> str:
        return "running" if pipeline_id in RUNNING else "idle"

class LocalPythonExecutor(PipelineExecutor):
    TIMEOUT = 120
    def __init__(self):
        self._procs: dict[str, subprocess.Popen] = {}
        self._cancelled: set[str] = set()
        self._lock = threading.Lock()

    def run_pipeline(self, pipeline):
        pid = pipeline["pipeline_id"]
        path = Path(pipeline.get("script_path") or "")
        path = path if path.is_absolute() else (config.BACKEND_DIR / path).resolve()
        if not path.exists():
            return ExecutionResult("failed", [], f"Script not found: {path}")
        proc = subprocess.Popen([sys.executable, str(path)], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                text=True, cwd=path.parent)
        with self._lock: self._procs[pid] = proc
        timed_out = False
        try:
            out, err = proc.communicate(timeout=self.TIMEOUT)
        except subprocess.TimeoutExpired:
            proc.kill(); out, err = proc.communicate(); timed_out = True
        finally:
            with self._lock: self._procs.pop(pid, None)
        logs = []
        for line in out.splitlines():
            try: logs.append(json.loads(line))
            except ValueError: logs.append({"ts": None, "level": "INFO", "message": line})
        if pid in self._cancelled:
            self._cancelled.discard(pid); return ExecutionResult("cancelled", logs, "Cancelled by user")
        if timed_out: return ExecutionResult("failed", logs, f"Timed out after {self.TIMEOUT}s")
        if proc.returncode != 0:
            errs = [l["message"] for l in logs if l["level"] == "ERROR"]
            return ExecutionResult("failed", logs, errs[0] if errs else (err.strip()[-200:] or "Non-zero exit"))
        return ExecutionResult("success", logs)

    def cancel_pipeline(self, pipeline_id):
        with self._lock: proc = self._procs.get(pipeline_id)
        if proc: self._cancelled.add(pipeline_id); proc.kill(); return True
        return False

class StubExecutor(PipelineExecutor):
    supported = False
    def __init__(self, mode, hint): self.mode, self.hint = mode, hint
    def run_pipeline(self, pipeline):
        raise NotImplementedError(f"'{self.mode}' executor not implemented in MVP. {self.hint}")
    def cancel_pipeline(self, pipeline_id): return False

class ExternalExecutor(PipelineExecutor):
    """Production pipelines run on their own servers (read-only in Phase 1); status arrives via /api/pipeline-status.
    PHASE 2: replace with a Task Scheduler adapter that can trigger and cancel them."""
    supported = False
    def run_pipeline(self, pipeline):
        raise NotImplementedError("This pipeline runs outside the portal (read-only monitoring). Triggering is planned for Phase 2.")
    def cancel_pipeline(self, pipeline_id): return False

EXECUTORS: dict[str, PipelineExecutor] = {
    "external": ExternalExecutor(),
    "local": LocalPythonExecutor(),
    "remote_task_scheduler": StubExecutor("remote_task_scheduler", "Implement via schtasks /S <server> /Run /TN <task_name> + status polling."),
    "azure_function": StubExecutor("azure_function", "Implement via HTTP trigger and run-status polling."),
    "rest_trigger": StubExecutor("rest_trigger", "Implement via POST to the configured trigger URL."),
}

def get_executor(mode: str) -> PipelineExecutor:
    if mode not in EXECUTORS: raise ValueError(f"Unknown execution_mode '{mode}'")
    return EXECUTORS[mode]
