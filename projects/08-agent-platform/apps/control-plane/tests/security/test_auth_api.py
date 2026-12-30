from datetime import UTC, datetime, timedelta
from uuid import uuid4

import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi import FastAPI
from fastapi.testclient import TestClient

from agent_platform.api.auth import router
from agent_platform.security.oidc import OidcTokenVerifier
from agent_platform.security.tenant_resolver import IdentityGrant, StaticTenantResolver


def test_me_endpoint_returns_server_resolved_tenant_and_roles():
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    private_pem = private_key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    ).decode()
    public_pem = (
        private_key.public_key()
        .public_bytes(
            serialization.Encoding.PEM,
            serialization.PublicFormat.SubjectPublicKeyInfo,
        )
        .decode()
    )
    issuer = "https://local-issuer.agent-platform.test"
    tenant_id = uuid4()
    now = datetime.now(UTC)
    token = jwt.encode(
        {
            "iss": issuer,
            "sub": "user-123",
            "aud": "agent-platform-control-plane",
            "iat": now,
            "exp": now + timedelta(minutes=5),
        },
        private_pem,
        algorithm="RS256",
    )

    app = FastAPI()
    app.include_router(router)
    app.state.oidc_token_verifier = OidcTokenVerifier(
        issuer=issuer,
        audience="agent-platform-control-plane",
        public_key_pem=public_pem,
    )
    app.state.tenant_resolver = StaticTenantResolver(
        {
            (issuer, "user-123"): IdentityGrant(
                tenant_id=tenant_id,
                roles=frozenset({"agent_reader"}),
            )
        }
    )

    response = TestClient(app).get("/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json()["tenant_id"] == str(tenant_id)
    assert response.json()["roles"] == ["agent_reader"]
