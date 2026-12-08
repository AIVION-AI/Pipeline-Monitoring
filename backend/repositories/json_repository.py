import json, os, threading
from pathlib import Path
from typing import Optional
from .base import Repository

_LOCK = threading.RLock()

class JsonRepository(Repository):
    def __init__(self, path: Path, id_field: str):
        self.path, self.id_field = Path(path), id_field
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self._write([])

    def _read(self) -> list[dict]:
        with _LOCK, open(self.path, encoding="utf-8") as f:
            return json.load(f)

    def _write(self, items: list[dict]) -> None:
        with _LOCK:
            tmp = self.path.with_suffix(".tmp")
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(items, f, indent=1)
            os.replace(tmp, self.path)   # atomic on Windows and POSIX

    def all(self): return self._read()
    def get(self, id_) -> Optional[dict]:
        return next((r for r in self._read() if r.get(self.id_field) == id_), None)
    def add(self, item):
        with _LOCK:
            items = self._read(); items.append(item); self._write(items)
        return item
    def add_many(self, items):
        with _LOCK:
            self._write(self._read() + list(items))
    def update(self, id_, patch):
        with _LOCK:
            items = self._read()
            for r in items:
                if r.get(self.id_field) == id_:
                    r.update(patch); self._write(items); return r
        return None
    def upsert(self, id_, item):
        with _LOCK:
            items = self._read()
            for r in items:
                if r.get(self.id_field) == id_:
                    r.update(item); self._write(items); return r
            items.append(item); self._write(items)
        return item
    def replace_all(self, items): self._write(list(items))
