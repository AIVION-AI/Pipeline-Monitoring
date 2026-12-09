"""Delete demo / test data from whichever storage backend is configured (.env).
Run from the backend folder, ideally with the API stopped:

    python reset_data.py --all                                   wipe everything
    python reset_data.py --pipeline CF001 --pipeline FX001       remove only these pipelines
                                                                 (their runs, logs, alerts, docs and the pipeline record)
"""
import argparse
from container import repos

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true", help="delete everything")
    ap.add_argument("--pipeline", action="append", default=[], help="pipeline_id to delete (repeatable)")
    a = ap.parse_args()
    if not a.all and not a.pipeline:
        ap.error("use --all or --pipeline <ID>")
    for name in ("pipelines", "runs", "logs", "alerts", "docs"):
        repo = getattr(repos, name)
        before = repo.count()
        repo.replace_all([] if a.all else [r for r in repo.all() if r.get("pipeline_id") not in a.pipeline])
        print(f"{name}: {before} -> {repo.count()}")

if __name__ == "__main__":
    main()
