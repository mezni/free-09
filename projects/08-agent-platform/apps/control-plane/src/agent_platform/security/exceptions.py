class AuthenticationError(Exception):
    """The bearer token is missing, malformed, expired, or invalid."""


class IdentityNotProvisionedError(Exception):
    """A valid OIDC identity has no server-side tenant/role mapping."""
