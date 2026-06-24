from __future__ import annotations

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """
    SQLAlchemy declarative base shared by all ORM models.

    All models must import and inherit from this class so that
    ``Base.metadata.create_all()`` covers the full schema.
    """
