from datetime import UTC, datetime, timedelta
from uuid import uuid4

import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from agent_platform.security.exceptions import AuthenticationError
from agent_platform.security.oidc import OidcTokenVerifier


@pytest.fixture
def key_pair():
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
    return private_pem, public_pem


def make_token(private_pem: str, **overrides) -> str:
    now = datetime.now(UTC)
    claims = {
        "iss": "https://local-issuer.agent-platform.test",
        "sub": "user-123",
        "aud": "agent-platform-control-plane",
        "iat": now,
        "exp": now + timedelta(minutes=5),
    }
    claims.update(overrides)
    return jwt.encode(claims, private_pem, algorithm="RS256")


def test_accepts_valid_signed_token(key_pair):
    private_pem, public_pem = key_pair
    verifier = OidcTokenVerifier(
        issuer="https://local-issuer.agent-platform.test",
        audience="agent-platform-control-plane",
        public_key_pem=public_pem,
    )
    claims = verifier.verify(make_token(private_pem))
    assert claims["sub"] == "user-123"


def test_rejects_wrong_signature(key_pair):
    private_pem, _ = key_pair
    _, other_public = key_pair
    verifier = OidcTokenVerifier(
        issuer="https://local-issuer.agent-platform.test",
        audience="agent-platform-control-plane",
        public_key_pem=other_public,
    )
    with pytest.raises(AuthenticationError):
        verifier.verify(make_token(private_pem))


def test_rejects_wrong_audience(key_pair):
    private_pem, public_pem = key_pair
    verifier = OidcTokenVerifier(
        issuer="https://local-issuer.agent-platform.test",
        audience="agent-platform-control-plane",
        public_key_pem=public_pem,
    )
    with pytest.raises(AuthenticationError):
        verifier.verify(make_token(private_pem, aud="another-api"))


def test_rejects_expired_token(key_pair):
    private_pem, public_pem = key_pair
    verifier = OidcTokenVerifier(
        issuer="https://local-issuer.agent-platform.test",
        audience="agent-platform-control-plane",
        public_key_pem=public_pem,
    )
    past = datetime.now(UTC) - timedelta(minutes=10)
    with pytest.raises(AuthenticationError):
        verifier.verify(make_token(private_pem, exp=past, iat=past - timedelta(minutes=1)))
