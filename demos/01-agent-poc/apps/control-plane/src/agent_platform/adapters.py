from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class TokenClaims:
    subject: str
    roles: tuple[str, ...]
    tenant_id: str


class AuthVerifier(Protocol):
    def verify_bearer(self, token: str) -> TokenClaims: ...


class SecretProvider(Protocol):
    def get_secret(self, name: str) -> str: ...


class WormAuditSink(Protocol):
    def append_json_line(self, blob_name: str, line: str) -> None: ...


class LocalEnvAuthVerifier:
    def verify_bearer(self, token: str) -> TokenClaims:
        # Mock POC local : à remplacer par validation JWKS Microsoft Entra ID
        return TokenClaims(subject=token or "local-dev", roles=("developer",), tenant_id="team-app")


class EntraIdAuthVerifier:
    def __init__(self, tenant_id: str, audience: str) -> None:
        self.tenant_id = tenant_id
        self.audience = audience

    def verify_bearer(self, token: str) -> TokenClaims:
        if not token:
            raise PermissionError("MISSING_BEARER_TOKEN")
        # Brancher ici la vérification JWT/JWKS (issuer + aud + tid + roles/groups Entra ID)
        raise NotImplementedError("Wire Entra ID JWKS validation before staging rollout")


class EnvSecretProvider:
    def get_secret(self, name: str) -> str:
        val = os.getenv(name, "")
        if not val:
            raise KeyError(f"Missing secret env var: {name}")
        return val


class KeyVaultSecretProvider:
    def __init__(self, vault_url: str) -> None:
        self.vault_url = vault_url

    def get_secret(self, name: str) -> str:
        # Utiliser azure.identity.DefaultAzureCredential + SecretClient(vault_url)
        raise NotImplementedError("Wire Key Vault SecretClient with Managed Identity")


class LocalFileAuditSink:
    def __init__(self, path: str) -> None:
        self.path = path

    def append_json_line(self, blob_name: str, line: str) -> None:
        with open(self.path, "a", encoding="utf-8") as fh:
            fh.write(line if line.endswith("\n") else f"{line}\n")


class AzureBlobWormSink:
    def __init__(self, account_url: str, container: str) -> None:
        self.account_url = account_url
        self.container = container

    def append_json_line(self, blob_name: str, line: str) -> None:
        # Écrire un bloc/append blob puis appliquer le verrou d'immutabilité (WORM / Legal Hold)
        raise NotImplementedError("Wire Azure Blob Storage immutable policy sink")
