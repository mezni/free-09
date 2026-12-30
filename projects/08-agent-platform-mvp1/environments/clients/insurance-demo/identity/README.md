# Insurance Demo Identity

## Purpose

Provides simulated identities for the insurance-demo tenant.

## Files

- `users.yaml`: local user identities.
- `roles.yaml`: role definitions and permission labels.
- `memberships.yaml`: user-to-team and user-to-role assignments.

## Identity contract

The local adapter resolves a stable identity subject into a provider-neutral
IdentityContext.

The context contains:

- User ID
- Subject (`sub`)
- Email
- Display name
- Tenant ID
- Team memberships
- Roles per team
- Issuer (`iss`)
- Audience (`aud`)

## Local identities

| Subject | User | Team | Role |
|---|---|---|---|
| local\|alice | Alice Martin | app | team-developer |
| local\|bob | Bob Laurent | app | team-lead |
| local\|charlie | Charlie Bernard | bi | team-bi-analyst |
| local\|diana | Diana Moreau | app, bi | platform-admin |
| local\|erin | Erin Thomas | disabled | none |

## Security limitations

This adapter does not authenticate users, validate JWTs, issue tokens,
or establish a secure browser session.

It must only be used in the local demo environment.

The subject passed to the adapter must come from a trusted authentication
boundary. Never accept an arbitrary subject from an untrusted API request
and treat it as an authenticated identity.

The future Entra ID adapter must validate token signature, issuer, audience,
expiry and relevant claims before producing the same IdentityContext.
