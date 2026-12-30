from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from agent_platform.adapters import (
    AuthVerifier,
    AzureBlobWormSink,
    EntraIdAuthVerifier,
    EnvSecretProvider,
    KeyVaultSecretProvider,
    LocalEnvAuthVerifier,
    LocalFileAuditSink,
    SecretProvider,
    WormAuditSink,
)


@dataclass(frozen=True)
class PlatformAdapters:
    environment: str
    auth_verifier: AuthVerifier
    secret_provider: SecretProvider
    audit_sink: WormAuditSink


def build_adapters(env: str | None = None) -> PlatformAdapters:
    """Compose concrete adapters from ENVIRONMENT (fail-closed on unknown values)."""
    environment = (env if env is not None else os.getenv("ENVIRONMENT", "local")).strip().lower()

    if environment == "local":
        audit_path = Path(os.getenv("AUDIT_LOG_PATH", "/var/lib/agent-poc/audit.jsonl"))
        return PlatformAdapters(
            environment="local",
            auth_verifier=LocalEnvAuthVerifier(),
            secret_provider=EnvSecretProvider(),
            audit_sink=LocalFileAuditSink(base_dir=audit_path.parent),
        )

    if environment == "azure":
        tenant_id = os.getenv("AZURE_ENTRA_TENANT_ID", "").strip()
        audience = os.getenv("AZURE_ENTRA_AUDIENCE", "").strip()
        vault_url = os.getenv("AZURE_KEYVAULT_URL", "").strip()
        account_url = os.getenv("AZURE_BLOB_ACCOUNT_URL", "").strip()
        container = os.getenv("AZURE_BLOB_AUDIT_CONTAINER", "worm-audit").strip()

        missing = [
            key
            for key, val in (
                ("AZURE_ENTRA_TENANT_ID", tenant_id),
                ("AZURE_ENTRA_AUDIENCE", audience),
                ("AZURE_KEYVAULT_URL", vault_url),
                ("AZURE_BLOB_ACCOUNT_URL", account_url),
            )
            if not val
        ]
        if missing:
            raise ValueError(f"MISSING_AZURE_ADAPTER_CONFIG:{','.join(missing)}")

        return PlatformAdapters(
            environment="azure",
            auth_verifier=EntraIdAuthVerifier(tenant_id=tenant_id, audience=audience),
            secret_provider=KeyVaultSecretProvider(vault_url=vault_url),
            audit_sink=AzureBlobWormSink(account_url=account_url, container=container),
        )

    raise ValueError(f"UNSUPPORTED_ENVIRONMENT:{environment}")
