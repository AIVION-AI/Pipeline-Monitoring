"""Pipeline configuration management (metadata only - registers pipelines, never executes)."""
import re

class PipelineService:
    def __init__(self, repos): self.r = repos

    def create(self, data: dict) -> dict:
        mode = data["execution_mode"]
        if mode == "local" and not data.get("script_path"): raise ValueError("script_path is required for local mode")
        if mode == "remote_task_scheduler" and not (data.get("server") and data.get("task_name")):
            raise ValueError("server and task_name are required for remote_task_scheduler mode")
        prefix = "".join(w[0] for w in re.findall(r"[A-Za-z0-9]+", data["name"]))[:3].upper().ljust(2, "X")
        n = sum(1 for p in self.r.pipelines.all() if p["pipeline_id"].startswith(prefix)) + 1
        p = {**data, "pipeline_id": f"{prefix}{n:03d}", "source": data.get("source") or ("simulated" if mode == "local" else "production")}
        self.r.pipelines.add(p)
        self.r.docs.add(dict(pipeline_id=p["pipeline_id"], purpose="TBD", source="TBD", target="TBD",
                             schedule=data["frequency"], owner=data["owner"], business_description="TBD",
                             troubleshooting=[], runbook=[]))
        return p

    def set_enabled(self, pid, enabled):
        return self.r.pipelines.update(pid, {"enabled": enabled})
