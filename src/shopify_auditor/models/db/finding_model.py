from __future__ import annotations

from sqlalchemy import Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from shopify_auditor.models.db.base import Base


class FindingModel(Base):
    __tablename__ = "findings"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    audit_run_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("audit_runs.id", ondelete="CASCADE"), nullable=False, index=True
    )
    metric_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    source_a: Mapped[str] = mapped_column(String(100), nullable=False)
    value_a: Mapped[str] = mapped_column(Text, nullable=False)   # JSON-serialised
    source_b: Mapped[str] = mapped_column(String(100), nullable=False)
    value_b: Mapped[str] = mapped_column(Text, nullable=False)   # JSON-serialised
    delta_percentage: Mapped[float] = mapped_column(Float, nullable=False)
    severity: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    context_json: Mapped[str] = mapped_column(Text, nullable=False, server_default="{}")
    remediation: Mapped[str | None] = mapped_column(Text, nullable=True)
