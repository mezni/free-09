from pathlib import Path

from agent_platform.identity.local_provider import LocalIdentityProvider
from agent_platform.identity.service import IdentityService

ROOT_DIR = Path(__file__).resolve().parents[2]
IDENTITY_DIR = ROOT_DIR / "environments" / "clients" / "insurance-demo" / "identity"


def main() -> None:
    provider = LocalIdentityProvider(IDENTITY_DIR)
    service = IdentityService(provider)

    for subject in ("local|alice", "local|charlie", "local|diana"):
        identity = service.resolve_identity(subject)

        print(f"\nUser: {identity.display_name}")
        print(f"Subject: {identity.subject}")
        print(f"Tenant: {identity.tenant_id}")

        for membership in identity.memberships:
            print(f"  Team: {membership.team_id} | Roles: {', '.join(membership.roles)}")


if __name__ == "__main__":
    main()
