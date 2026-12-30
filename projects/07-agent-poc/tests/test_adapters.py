from pathlib import Path

import pytest
from agent_platform.adapters import (
    AzureBlobWormSink,
    EntraIdAuthVerifier,
    KeyVaultSecretProvider,
    LocalFileAuditSink,
)
from agent_platform.factory import build_adapters


def test_build_adapters_local(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    log_file = tmp_path / "audit.jsonl"
    monkeypatch.setenv("AUDIT_LOG_PATH", str(log_file))

    adapters = build_adapters("local")
    assert adapters.environment == "local"
    assert isinstance(adapters.audit_sink, LocalFileAuditSink)

    adapters.audit_sink.append_json_line("audit.jsonl", '{"decision":"ALLOW"}')
    assert log_file.read_text(encoding="utf-8") == '{"decision":"ALLOW"}\n'


def test_build_adapters_azure_requires_config(monkeypatch: pytest.MonkeyPatch) -> None:
    for var in (
        "AZURE_ENTRA_TENANT_ID",
        "AZURE_ENTRA_AUDIENCE",
        "AZURE_KEYVAULT_URL",
        "AZURE_BLOB_ACCOUNT_URL",
    ):
        monkeypatch.delenv(var, raising=False)

    with pytest.raises(ValueError) as exc:
        build_adapters("azure")
    assert "MISSING_AZURE_ADAPTER_CONFIG" in str(exc.value)


def test_build_adapters_azure_wires_stubs(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AZURE_ENTRA_TENANT_ID", "tenant-123")
    monkeypatch.setenv("AZURE_ENTRA_AUDIENCE", "api://agent-harness")
    monkeypatch.setenv("AZURE_KEYVAULT_URL", "https://kv-harness.vault.azure.net")
    monkeypatch.setenv("AZURE_BLOB_ACCOUNT_URL", "https://stharness.blob.core.windows.net")

    adapters = build_adapters("azure")
    assert isinstance(adapters.auth_verifier, EntraIdAuthVerifier)
    assert isinstance(adapters.secret_provider, KeyVaultSecretProvider)
    assert isinstance(adapters.audit_sink, AzureBlobWormSink)
