from dataclasses import dataclass
from typing import Any

import jwt
from jwt import InvalidTokenError

from agent_platform.security.exceptions import AuthenticationError


@dataclass(frozen=True, slots=True)
class OidcTokenVerifier:
    """Verify signed OIDC JWTs against a configured public key.

    MVP1-04 uses a configured RSA public key for a controlled local/test issuer.
    Production OIDC discovery/JWKS rotation is deliberately a later adapter.
    The verifier never trusts an unsigned token or an algorithm selected by
    the token itself.
    """

    issuer: str
    audience: str
    public_key_pem: str

    def verify(self, token: str) -> dict[str, Any]:
        if not token or len(token) > 16_384:
            raise AuthenticationError("Invalid bearer token.")

        try:
            header = jwt.get_unverified_header(token)
            if header.get("alg") != "RS256":
                raise AuthenticationError("Unsupported token algorithm.")

            claims = jwt.decode(
                token,
                self.public_key_pem,
                algorithms=["RS256"],
                issuer=self.issuer,
                audience=self.audience,
                options={
                    "require": ["iss", "sub", "aud", "exp", "iat"],
                    "verify_signature": True,
                    "verify_exp": True,
                    "verify_iat": True,
                    "verify_iss": True,
                    "verify_aud": True,
                },
                leeway=30,
            )
            if not isinstance(claims.get("sub"), str) or not claims["sub"].strip():
                raise AuthenticationError("Token subject is missing.")
            return claims
        except AuthenticationError:
            raise
        except (InvalidTokenError, TypeError, ValueError) as exc:
            raise AuthenticationError("Bearer token verification failed.") from exc
