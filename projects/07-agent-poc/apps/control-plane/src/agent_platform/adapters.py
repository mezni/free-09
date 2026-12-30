from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol, runtime_checkable


@dataclass(frozen=True)
class TokenClaims:
    """Normalized identity claims returned by an AuthVerifier adapter."""

    subject: str
    roles: tuple[str, ...]
    tenant_id: str


@runtime_checkable
class AuthVerifier(Protocol):
    def verify_bearer(self, token: str) -> TokenClaims:
        """Verify a bearer token and return normalized claims."""
        ...


@runtime_checkable
class SecretProvider(Protocol):
    def get_secret(self, name: str) -> str:
        """Retrieve a secret value by logical name."""
        ...


@runtime_checkable
class WormAuditSink(Protocol):
    def append_json_line(self, blob_name: str, line: str) -> None:
        """Append a single canonical JSONL record to immutable/WORM storage."""
        ...


@dataclass(frozen=True)
class LocalEnvAuthVerifier:
    """Local POC verifier for header/dev tokens (not for production)."""

    default_tenant_id: str = "team-bi"

    def verify_bearer(self, token: str) -> TokenClaims:
        cleaned = token.strip()
        if not cleaned:
            raise ValueError("MISSING_BEARER_TOKEN")
        return TokenClaims(
            subject=f"local:{cleaned[:12]}",
            roles=("analyst",),
            tenant_id=self.default_tenant_id,
        )


@dataclass(frozen=True)
class EnvSecretProvider:
    """Local POC secret lookup backed by process environment variables."""

    prefix: str = ""

    def get_secret(self, name: str) -> str:
        env_key = f"{self.prefix}{name}".upper().replace("-", "_")
        value = os.getenv(env_key, "")
        if not value:
            raise KeyError(f"SECRET_NOT_FOUND:{env_key}")
        return value


@dataclass(frozen=True)
class LocalFileAuditSink:
    """Local append-only JSONL sink for WORM chain verification."""

    base_dir: Path

    def append_json_line(self, blob_name: str, line: str) -> None:
        target = self.base_dir / blob_name
        target.parent.mkdir(parents=True, exist_ok=True)
        payload = line if line.endswith("\n") else f"{line}\n"
        fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o640)
        try:
            encoded = payload.encode("utf-8")
            view = memoryview(encoded)
            written = 0
            while written < len(encoded):
                written += os.write(fd, view[written:])
        finally:
            os.close(fd)


@dataclass(frozen=True)
class EntraIdAuthVerifier:
    """Azure target adapter for Microsoft Entra ID OIDC/JWKS verification."""

    tenant_id: str
    audience: str

    def verify_bearer(self, token: str) -> TokenClaims:
        raise NotImplementedError(
            f"EntraIdAuthVerifier requires Azure OIDC/JWKS wiring (tenant={self.tenant_id}, "
            f"audience={self.audience}, token_present={bool(token.strip())})"
        )


@dataclass(frozen=True)
class KeyVaultSecretProvider:
    """Azure target adapter for Key Vault via Managed Identity."""

    vault_url: str

    def get_secret(self, name: str) -> str:
        raise NotImplementedError(
            f"KeyVaultSecretProvider requires azure-keyvault-secrets wiring "
            f"(vault_url={self.vault_url}, secret={name})"
        )


@dataclass(frozen=True)
class AzureBlobWormSink:
    """Azure target adapter for immutable/append-only Blob WORM storage."""

    account_url: str
    container: str

    def append_json_line(self, blob_name: str, line: str) -> None:
        raise NotImplementedError(
            f"AzureBlobWormSink requires azure-storage-blob append/immutability wiring "
            f"(account_url={self.account_url}, container={self.container}, blob={blob_name}, "
            f"bytes={len(line.encode('utf-8'))})"
        )
