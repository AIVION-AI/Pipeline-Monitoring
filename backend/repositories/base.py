"""Repository interface. Services depend ONLY on this. To move to SQL, implement it and register in __init__.py."""
from abc import ABC, abstractmethod
from typing import Optional

class Repository(ABC):
    @abstractmethod
    def all(self) -> list[dict]: ...
    @abstractmethod
    def get(self, id_: str) -> Optional[dict]: ...
    @abstractmethod
    def add(self, item: dict) -> dict: ...
    @abstractmethod
    def add_many(self, items: list[dict]) -> None: ...
    @abstractmethod
    def update(self, id_: str, patch: dict) -> Optional[dict]: ...
    @abstractmethod
    def replace_all(self, items: list[dict]) -> None: ...

    def upsert(self, id_: str, item: dict) -> dict:
        """Create or merge-update by id. Used by API-generated (production) runs so repeated events are idempotent.
        SQL repositories should override with INSERT ... ON CONFLICT / MERGE."""
        return self.update(id_, item) if self.get(id_) else self.add(item)

    def find(self, **equals) -> list[dict]:
        """Default equality filter. SQL repositories should override with a WHERE clause."""
        return [r for r in self.all() if all(r.get(k) == v for k, v in equals.items())]

    def purge_before(self, iso_ts: str) -> int:
        """Delete records older than iso_ts (by the repository's sort field). No-op by default."""
        return 0

    def count(self) -> int:
        return len(self.all())
