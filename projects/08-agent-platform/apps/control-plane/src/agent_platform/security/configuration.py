import json
from uuid import UUID

from agent_platform.security.tenant_resolver import IdentityGrant, StaticTenantResolver


def build_tenant_resolver(raw_mapping: str) -> StaticTenantResolver:
    """Build the resolver from JSON supplied by trusted deployment config.

    Expected format:
    {
      "https://issuer.example": {
        "subject-123": {
          "tenant_id": "<uuid>",
          "roles": ["agent_reader", "agent_owner"]
        }
      }
    }
    """
    try:
        document = json.loads(raw_mapping)
        grants: dict[tuple[str, str], IdentityGrant] = {}
        for issuer, subjects in document.items():
            if not isinstance(issuer, str) or not isinstance(subjects, dict):
                raise ValueError
            for subject, value in subjects.items():
                if not isinstance(subject, str) or not isinstance(value, dict):
                    raise ValueError
                tenant_id = UUID(value["tenant_id"])
                roles = value["roles"]
                if (
                    not isinstance(roles, list)
                    or not roles
                    or not all(isinstance(role, str) and role.strip() for role in roles)
                ):
                    raise ValueError
                grants[(issuer, subject)] = IdentityGrant(
                    tenant_id=tenant_id,
                    roles=frozenset(roles),
                )
        return StaticTenantResolver(grants)
    except (json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        raise ValueError("Invalid trusted identity/tenant mapping configuration.") from exc
