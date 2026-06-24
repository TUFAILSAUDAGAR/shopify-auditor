from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4


@dataclass
class Store:
    """
    Local record of a configured Shopify store.

    Mirrors the StoreConfig Pydantic model but is the domain entity used
    by the analysis engine and reports.  Credentials are never stored here.
    """

    store_id: str
    shopify_domain: str
    display_name: str
    enabled_collectors: list[str] = field(default_factory=list)
    is_active: bool = True

    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
