# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""PostgreSQL connections and bounded readiness for reusable Core services."""
from collections import OrderedDict
import os
from threading import Lock

from sqlalchemy import create_engine, event, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import SQLAlchemyError

SCHEMA_REVISION = "0054_embedding_coverage"


class _EmbeddingCoverageMemo:
    def __init__(self) -> None:
        self._entries = OrderedDict()
        self._lock = Lock()

    def get(self, key) -> bool | None:
        with self._lock:
            value = self._entries.get(key)
            if value is not None:
                self._entries.move_to_end(key)
            return value

    def remember(self, key, ready: bool) -> None:
        with self._lock:
            self._entries[key] = ready
            self._entries.move_to_end(key)
            if len(self._entries) > 256:
                self._entries.popitem(last=False)


class Database:
    def __init__(self, url: str | None = None):
        url = url if url is not None else os.getenv("CZERO_DATABASE_URL", "")
        try:
            parsed = make_url(url)
        except Exception:
            raise ValueError("A valid CZERO_DATABASE_URL is required") from None
        if parsed.drivername != "postgresql+psycopg":
            raise ValueError("C0 requires PostgreSQL with the psycopg driver")
        size = int(os.getenv("CZERO_DB_POOL_SIZE", "16"))
        overflow = int(os.getenv("CZERO_DB_MAX_OVERFLOW", "4"))
        timeout = int(os.getenv("CZERO_DB_POOL_TIMEOUT", "10"))
        if not (1 <= size <= 128 and 0 <= overflow <= 64 and 1 <= timeout <= 60):
            raise ValueError("invalid_database_capacity")
        self.engine = create_engine(parsed, pool_pre_ping=True, pool_size=size,
            max_overflow=overflow, pool_timeout=timeout, hide_parameters=True,
            connect_args={"connect_timeout": 2, "options": "-c statement_timeout=5000 -c c0.content_protocol=1"})

        self._embedding_coverage = _EmbeddingCoverageMemo()
        event.listen(self.engine, "engine_disposed", self._reset_embedding_coverage)

    def _reset_embedding_coverage(self, _engine) -> None:
        # In-flight readers can only populate the old memo after disposal.
        self._embedding_coverage = _EmbeddingCoverageMemo()

    def health(self) -> dict[str, str]:
        try:
            with self.engine.connect() as connection:
                revision = connection.execute(text("SELECT version_num FROM alembic_version")).scalar_one()
                vector_version = connection.execute(text(
                    "SELECT extversion FROM pg_extension WHERE extname = 'vector'"
                )).scalar_one_or_none()
            if revision != SCHEMA_REVISION or not vector_version:
                return {"status": "unavailable", "reason": "schema_incompatible"}
            return {"status": "ok", "schema_revision": revision, "vector_version": vector_version}
        except SQLAlchemyError:
            # Do not return connection URLs, credentials or driver messages.
            return {"status": "unavailable", "reason": "database_unavailable"}

    def close(self) -> None:
        self.engine.dispose()
