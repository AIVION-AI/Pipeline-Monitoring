"""SQLite implementation of the Repository interface (one table per collection: id, pipeline_id, sort_key, JSON data).
Services are unaffected; the same pattern maps to PostgreSQL / Azure SQL later."""
import json, sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Optional
from .base import Repository

class SqliteDatabase:
    def __init__(self, path):
        self.path = Path(path); self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as c: c.execute("PRAGMA journal_mode=WAL")

    def connect(self):
        conn = sqlite3.connect(self.path, timeout=30, isolation_level=None)
        conn.execute("PRAGMA busy_timeout=30000")
        return conn

    @contextmanager
    def write(self):
        conn = self.connect()
        try:
            conn.execute("BEGIN IMMEDIATE")
            yield conn
            conn.execute("COMMIT")
        except Exception:
            try: conn.execute("ROLLBACK")
            except sqlite3.Error: pass
            raise
        finally:
            conn.close()

class SqliteRepository(Repository):
    def __init__(self, db: SqliteDatabase, table: str, id_field: str, sort_field: Optional[str] = None):
        self.db, self.t, self.id_field, self.sort_field = db, table, id_field, sort_field
        with db.write() as c:
            c.execute(f"CREATE TABLE IF NOT EXISTS {table} (id TEXT PRIMARY KEY, pipeline_id TEXT, sort_key TEXT, data TEXT NOT NULL)")
            c.execute(f"CREATE INDEX IF NOT EXISTS ix_{table}_pipeline ON {table}(pipeline_id)")
            c.execute(f"CREATE INDEX IF NOT EXISTS ix_{table}_sort ON {table}(sort_key)")

    def _row(self, item):
        return (item[self.id_field], item.get("pipeline_id"), item.get(self.sort_field) if self.sort_field else None, json.dumps(item, default=str))

    def _select(self, sql, args=()):
        conn = self.db.connect()
        try: return [json.loads(r[0]) for r in conn.execute(sql, args)]
        finally: conn.close()

    def all(self): return self._select(f"SELECT data FROM {self.t} ORDER BY rowid")
    def get(self, id_) -> Optional[dict]:
        rows = self._select(f"SELECT data FROM {self.t} WHERE id=?", (id_,)); return rows[0] if rows else None
    def find(self, **equals):
        if set(equals) <= {"pipeline_id"} and equals:
            return self._select(f"SELECT data FROM {self.t} WHERE pipeline_id=? ORDER BY rowid", (equals["pipeline_id"],))
        return super().find(**equals)
    def count(self):
        conn = self.db.connect()
        try: return conn.execute(f"SELECT COUNT(*) FROM {self.t}").fetchone()[0]
        finally: conn.close()

    def add(self, item):
        with self.db.write() as c: c.execute(f"INSERT INTO {self.t} VALUES (?,?,?,?)", self._row(item))
        return item
    def add_many(self, items):
        with self.db.write() as c: c.executemany(f"INSERT OR REPLACE INTO {self.t} VALUES (?,?,?,?)", [self._row(i) for i in items])
    def upsert(self, id_, item):
        with self.db.write() as c:
            row = c.execute(f"SELECT data FROM {self.t} WHERE id=?", (id_,)).fetchone()
            merged = {**json.loads(row[0]), **item} if row else item
            c.execute(f"INSERT OR REPLACE INTO {self.t} VALUES (?,?,?,?)", self._row(merged))
        return merged
    def update(self, id_, patch):
        with self.db.write() as c:
            row = c.execute(f"SELECT data FROM {self.t} WHERE id=?", (id_,)).fetchone()
            if not row: return None
            merged = {**json.loads(row[0]), **patch}
            c.execute(f"INSERT OR REPLACE INTO {self.t} VALUES (?,?,?,?)", self._row(merged))
        return merged
    def replace_all(self, items):
        with self.db.write() as c:
            c.execute(f"DELETE FROM {self.t}")
            c.executemany(f"INSERT OR REPLACE INTO {self.t} VALUES (?,?,?,?)", [self._row(i) for i in items])
    def purge_before(self, iso_ts):
        if not self.sort_field: return 0
        with self.db.write() as c: return c.execute(f"DELETE FROM {self.t} WHERE sort_key < ?", (iso_ts,)).rowcount
