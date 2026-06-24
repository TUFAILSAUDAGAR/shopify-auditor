from __future__ import annotations

from pathlib import Path

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from shopify_auditor.models.db.base import Base

# Import all models here so Base.metadata is fully populated before create_all()
from shopify_auditor.models.db import audit_run_model, collection_model, finding_model  # noqa: F401


class Database:
    """
    Async SQLite database wrapper.

    Usage:
        db = Database(database_file())
        db.initialize()
        await db.create_tables()

        async with db.get_session() as session:
            ...

        await db.close()
    """

    def __init__(self, db_path: Path) -> None:
        self._url = f"sqlite+aiosqlite:///{db_path}"
        self._engine: AsyncEngine | None = None
        self._session_factory: async_sessionmaker[AsyncSession] | None = None

    def initialize(self) -> None:
        """Create the async engine and session factory."""
        self._engine = create_async_engine(
            self._url,
            echo=False,
            connect_args={"check_same_thread": False},
        )
        self._session_factory = async_sessionmaker(
            bind=self._engine,
            expire_on_commit=False,
            class_=AsyncSession,
        )

    async def create_tables(self) -> None:
        """Create all tables defined in Base.metadata (idempotent)."""
        assert self._engine is not None, "Call initialize() first."
        async with self._engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    def get_session(self) -> AsyncSession:
        """Return an AsyncSession from the factory."""
        assert self._session_factory is not None, "Call initialize() first."
        return self._session_factory()

    async def close(self) -> None:
        """Dispose the engine and release all connections."""
        if self._engine:
            await self._engine.dispose()
            self._engine = None
            self._session_factory = None
