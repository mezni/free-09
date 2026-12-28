from __future__ import annotations

import os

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


def build_adapters() -> tuple[AuthVerifier, SecretProvider, WormAuditSink]:
    env = os.getenv("ENVIRONMENT", "local").strip().lower()
    if env == "azure":
        return (
            EntraIdAuthVerifier(
                tenant_id=os.environ["AZURE_ENTRA_TENANT_ID"],
                audience=os.environ["AZURE_ENTRA_AUDIENCE"],
            ),
            KeyVaultSecretProvider(vault_url=os.environ["AZURE_KEYVAULT_URL"]),
            AzureBlobWormSink(
                account_url=os.environ["AZURE_BLOB_ACCOUNT_URL"],
                container=os.environ.get("AZURE_BLOB_AUDIT_CONTAINER", "agent-audit-worm"),
            ),
        )
    return (
        LocalEnvAuthVerifier(),
        EnvSecretProvider(),
        LocalFileAuditSink(os.getenv("AUDIT_LOG_PATH", "/var/lib/agent-poc/audit.jsonl")),
    )
