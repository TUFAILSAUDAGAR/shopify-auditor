from __future__ import annotations

from uuid import uuid4

from shopify_auditor.models.domain.audit_run import AuditRun, AuditRunStatus
from shopify_auditor.models.domain.collection import Collection, CollectionStatus
from shopify_auditor.models.domain.finding import Finding, FindingSeverity
from shopify_auditor.models.domain.store import Store


class TestAuditRun:
    def test_defaults(self) -> None:
        run = AuditRun(store_id="s1", date_from="2024-01-01", date_to="2024-01-31")
        assert run.status == AuditRunStatus.PENDING
        assert run.id is not None
        assert run.completed_at is None
        assert run.error is None

    def test_unique_ids(self) -> None:
        r1 = AuditRun(store_id="s", date_from="2024-01-01", date_to="2024-01-31")
        r2 = AuditRun(store_id="s", date_from="2024-01-01", date_to="2024-01-31")
        assert r1.id != r2.id


class TestCollection:
    def test_creation(self) -> None:
        col = Collection(
            audit_run_id=uuid4(),
            plugin_id="shopify",
            store_id="s1",
            status=CollectionStatus.SUCCESS,
        )
        assert col.raw_data == {}
        assert col.error is None

    def test_failed_status(self) -> None:
        col = Collection(
            audit_run_id=uuid4(),
            plugin_id="ga4",
            store_id="s1",
            status=CollectionStatus.FAILED,
            error="Connection refused",
        )
        assert col.status == CollectionStatus.FAILED
        assert col.error == "Connection refused"


class TestFinding:
    def test_creation(self) -> None:
        finding = Finding(
            audit_run_id=uuid4(),
            metric_name="transactions",
            source_a="shopify",
            value_a=100,
            source_b="ga4",
            value_b=82,
            delta_percentage=18.0,
            severity=FindingSeverity.MEDIUM,
        )
        assert finding.delta_percentage == 18.0
        assert finding.severity == FindingSeverity.MEDIUM
        assert finding.context == {}

    def test_severity_ordering(self) -> None:
        severities = [
            FindingSeverity.CRITICAL,
            FindingSeverity.HIGH,
            FindingSeverity.MEDIUM,
            FindingSeverity.LOW,
            FindingSeverity.INFO,
        ]
        # Ensure all enum values are distinct strings
        assert len(set(severities)) == 5


class TestStore:
    def test_defaults(self) -> None:
        store = Store(
            store_id="acme",
            shopify_domain="acme.myshopify.com",
            display_name="Acme Corp",
        )
        assert store.is_active is True
        assert store.enabled_collectors == []
        assert store.id is not None
