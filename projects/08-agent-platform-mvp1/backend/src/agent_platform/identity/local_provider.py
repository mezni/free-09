from pathlib import Path
from typing import Any

import yaml

from agent_platform.identity.models import (
    IdentityContext,
    IdentityRole,
    MembershipRecord,
    TeamMembership,
    UserRecord,
)


class IdentityConfigurationError(Exception):
    """Raised when local identity configuration is invalid."""


class UnknownIdentityError(Exception):
    """Raised when an identity subject is not configured."""


class DisabledIdentityError(Exception):
    """Raised when a configured identity is disabled."""


class LocalIdentityProvider:
    """Resolve local demo identities from YAML configuration.

    This adapter simulates a trusted identity provider. It does not
    authenticate users and must not be exposed as a production IdP.
    """

    ISSUER = "https://identity.insurance-demo.local"
    AUDIENCE = "agent-platform"

    def __init__(self, identity_dir: Path) -> None:
        self._identity_dir = identity_dir

        users_document = self._load_yaml("users.yaml")
        roles_document = self._load_yaml("roles.yaml")
        memberships_document = self._load_yaml("memberships.yaml")

        self._tenant_id = users_document["metadata"]["tenantId"]

        for filename, document in (
            ("roles.yaml", roles_document),
            ("memberships.yaml", memberships_document),
        ):
            configured_tenant = document.get("metadata", {}).get("tenantId")

            if configured_tenant != self._tenant_id:
                raise IdentityConfigurationError(
                    f"Tenant mismatch in {filename}: "
                    f"expected {self._tenant_id}, got {configured_tenant}"
                )

        self._team_ids = self._load_team_ids()

        self._users = self._index_users(users_document)
        self._roles = self._index_roles(roles_document)
        self._memberships = self._load_memberships(memberships_document)

        self._validate_configuration()

    def resolve(self, subject: str) -> IdentityContext:
        user = next(
            (item for item in self._users.values() if item.subject == subject),
            None,
        )

        if user is None:
            raise UnknownIdentityError(f"Unknown identity subject: {subject}")

        if not user.enabled:
            raise DisabledIdentityError(f"Identity is disabled: {subject}")

        memberships = tuple(
            TeamMembership(
                teamId=membership.team_id,
                roles=membership.roles,
                permissions=tuple(
                    permission
                    for role_id in membership.roles
                    for permission in self._roles[role_id].permissions
                ),
            )
            for membership in self._memberships
            if membership.user_id == user.id
        )

        return IdentityContext(
            user_id=user.id,
            subject=user.subject,
            email=user.email,
            display_name=user.display_name,
            tenant_id=self._tenant_id,
            memberships=memberships,
            issuer=self.ISSUER,
            audience=self.AUDIENCE,
        )

    def _load_yaml(self, filename: str) -> dict[str, Any]:
        path = self._identity_dir / filename

        if not path.is_file():
            raise IdentityConfigurationError(
                f"Identity configuration file not found: {path}"
            )

        try:
            with path.open(encoding="utf-8") as file:
                document = yaml.safe_load(file)
        except yaml.YAMLError as exc:
            raise IdentityConfigurationError(
                f"Invalid YAML configuration: {path}"
            ) from exc

        if not isinstance(document, dict):
            raise IdentityConfigurationError(f"Expected YAML mapping in {path}")

        return document

    @staticmethod
    def _index_users(document: dict[str, Any]) -> dict[str, UserRecord]:
        users = [
            UserRecord(
                id=item["id"],
                subject=item["subject"],
                email=item["email"],
                display_name=item["displayName"],
                enabled=item["enabled"],
            )
            for item in document.get("users", [])
        ]

        indexed = {user.id: user for user in users}

        if len(indexed) != len(users):
            raise IdentityConfigurationError("Duplicate user IDs.")

        subjects = [user.subject for user in users]
        if len(set(subjects)) != len(subjects):
            raise IdentityConfigurationError("Duplicate identity subjects.")

        return indexed

    @staticmethod
    def _index_roles(document: dict[str, Any]) -> dict[str, IdentityRole]:
        roles = [
            IdentityRole(
                id=item["id"],
                displayName=item["displayName"],
                description=item["description"],
                permissions=tuple(item.get("permissions", [])),
            )
            for item in document.get("roles", [])
        ]

        indexed = {role.id: role for role in roles}

        if len(indexed) != len(roles):
            raise IdentityConfigurationError("Duplicate role IDs.")

        return indexed

    @staticmethod
    def _load_memberships(
        document: dict[str, Any],
    ) -> tuple[MembershipRecord, ...]:
        return tuple(
            MembershipRecord(
                user_id=item["userId"],
                team_id=item["teamId"],
                roles=tuple(item.get("roles", [])),
            )
            for item in document.get("memberships", [])
        )

    @staticmethod
    def _load_team_yaml(path: Path) -> dict[str, Any]:
        try:
            with path.open(encoding="utf-8") as file:
                document = yaml.safe_load(file)
        except yaml.YAMLError as exc:
            raise IdentityConfigurationError(
                f"Invalid team configuration: {path}"
            ) from exc

        if not isinstance(document, dict):
            raise IdentityConfigurationError(f"Expected YAML mapping in {path}")

        return document

    def _load_team_ids(self) -> frozenset[str]:
        teams_dir = self._identity_dir.parent / "teams"
        team_ids: set[str] = set()

        for team_file in teams_dir.glob("*.yaml"):
            document = self._load_team_yaml(team_file)

            team_id = document.get("metadata", {}).get("id")
            if not team_id:
                raise IdentityConfigurationError(f"Missing team ID in {team_file}")

            if team_id in team_ids:
                raise IdentityConfigurationError(f"Duplicate team ID: {team_id}")

            team_ids.add(team_id)

        return frozenset(team_ids)

    def _validate_configuration(self) -> None:
        seen_memberships: set[tuple[str, str]] = set()

        for membership in self._memberships:
            membership_key = (membership.user_id, membership.team_id)

            if membership_key in seen_memberships:
                raise IdentityConfigurationError(
                    f"Duplicate membership: {membership_key}"
                )

            seen_memberships.add(membership_key)

            if membership.team_id not in self._team_ids:
                raise IdentityConfigurationError(
                    f"Membership references unknown team: {membership.team_id}"
                )

        for membership in self._memberships:
            if membership.user_id not in self._users:
                raise IdentityConfigurationError(
                    f"Membership references unknown user: {membership.user_id}"
                )

            for role_id in membership.roles:
                if role_id not in self._roles:
                    raise IdentityConfigurationError(
                        f"Membership references unknown role: {role_id}"
                    )
