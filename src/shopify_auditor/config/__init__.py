from __future__ import annotations

from shopify_auditor.config.credentials import (
    CredentialManager,
    CredentialSource,
    GA4Credentials,
    GoogleAdsCredentials,
    GTMCredentials,
    RechargeCredentials,
    ResolvedCredential,
    ShopifyCredentials,
    SOURCE_CREDENTIAL_TYPES,
    SOURCE_REQUIRED_CREDENTIALS,
)
from shopify_auditor.config.env_loader import EnvOverrideLoader, load_dotenv
from shopify_auditor.config.manager import ConfigManager
from shopify_auditor.config.models import (
    CollectorConfig,
    GlobalConfig,
    StoreConfig,
    # Legacy aliases (deprecated — import from source_configs directly)
    GA4Config,
    GTMConfig,
    GoogleAdsConfig,
    RechargeConfig,
)
from shopify_auditor.config.paths import (
    config_dir,
    data_dir,
    database_file,
    global_config_file,
    log_dir,
    workspace_config_file,
    workspace_dir,
)
from shopify_auditor.config.source_configs import (
    GA4SourceConfig,
    GoogleAdsSourceConfig,
    GTMSourceConfig,
    RechargeSourceConfig,
    ShopifySourceConfig,
)

__all__ = [
    # Manager
    "ConfigManager",
    # Models
    "CollectorConfig",
    "GlobalConfig",
    "StoreConfig",
    # Source configs
    "ShopifySourceConfig",
    "GA4SourceConfig",
    "GTMSourceConfig",
    "GoogleAdsSourceConfig",
    "RechargeSourceConfig",
    # Credentials
    "CredentialManager",
    "CredentialSource",
    "ResolvedCredential",
    "ShopifyCredentials",
    "GA4Credentials",
    "GTMCredentials",
    "GoogleAdsCredentials",
    "RechargeCredentials",
    "SOURCE_CREDENTIAL_TYPES",
    "SOURCE_REQUIRED_CREDENTIALS",
    # Env loader
    "load_dotenv",
    "EnvOverrideLoader",
    # Paths
    "config_dir",
    "data_dir",
    "database_file",
    "global_config_file",
    "log_dir",
    "workspace_config_file",
    "workspace_dir",
    # Legacy aliases
    "GA4Config",
    "GTMConfig",
    "GoogleAdsConfig",
    "RechargeConfig",
]
