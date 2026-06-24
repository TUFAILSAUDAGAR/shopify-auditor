from __future__ import annotations

from dataclasses import dataclass

from shopify_auditor.utils.auth import AuthManager


@dataclass
class CredentialInfo:
    store_id: str
    source: str
    credential_type: str


def store_credential(
    store_id: str,
    source: str,
    credential_type: str,
    value: str,
) -> CredentialInfo:
    """Persist *value* to the OS keychain under the given key triple."""
    AuthManager().store(store_id, source, credential_type, value)
    return CredentialInfo(store_id=store_id, source=source, credential_type=credential_type)


def credential_exists(store_id: str, source: str, credential_type: str) -> bool:
    """Return True if a credential is already stored for the key triple."""
    return AuthManager().exists(store_id, source, credential_type)


def delete_credential(store_id: str, source: str, credential_type: str) -> None:
    """Remove a credential from the OS keychain."""
    AuthManager().delete(store_id, source, credential_type)
