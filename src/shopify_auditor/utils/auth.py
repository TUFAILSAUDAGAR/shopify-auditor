from __future__ import annotations

import keyring
from loguru import logger

from shopify_auditor.utils.errors import CredentialNotFoundError

_SERVICE = "shopify-auditor"


class AuthManager:
    """
    Manages credential lifecycle via the OS keychain.

    Credential keys are namespaced as:
        {store_id}/{source}_{credential_type}

    Examples:
        "acme-store/shopify_access_token"
        "acme-store/ga4_oauth_token"
        "global/gtm_service_account_path"

    Secrets are NEVER logged or serialised to disk by this class.
    """

    @staticmethod
    def _build_key(store_id: str, source: str, credential_type: str) -> str:
        return f"{store_id}/{source}_{credential_type}"

    def store(
        self,
        store_id: str,
        source: str,
        credential_type: str,
        value: str,
    ) -> None:
        """Persist a credential in the OS keychain."""
        key = self._build_key(store_id, source, credential_type)
        keyring.set_password(_SERVICE, key, value)
        logger.debug("Stored credential", key=key, service=_SERVICE)

    def retrieve(
        self,
        store_id: str,
        source: str,
        credential_type: str,
    ) -> str:
        """
        Retrieve a credential.

        Raises:
            CredentialNotFoundError: if no matching credential exists.
        """
        key = self._build_key(store_id, source, credential_type)
        value = keyring.get_password(_SERVICE, key)
        if value is None:
            raise CredentialNotFoundError(
                f"No credential found for source='{source}' store='{store_id}'.",
                hint=f"Run: audit login {source} --store {store_id}",
            )
        return value

    def delete(self, store_id: str, source: str, credential_type: str) -> None:
        """Remove a credential from the keychain."""
        key = self._build_key(store_id, source, credential_type)
        keyring.delete_password(_SERVICE, key)
        logger.debug("Deleted credential", key=key)

    def exists(self, store_id: str, source: str, credential_type: str) -> bool:
        """Check if a credential exists without raising."""
        try:
            key = self._build_key(store_id, source, credential_type)
            return keyring.get_password(_SERVICE, key) is not None
        except Exception:
            return False
