# ADR-002: Server-Derived Identity via Microsoft Entra ID (`OIDC`)

* **Status:** Accepted
* **Date:** 2026-12-31
* **Owners:** IAM, RSSI, Platform
* **Related Specs:** `sod-matrix.md`, `zero-trust-model.md`

## Context

Accepting `tenant_id`, `team`, or `approver_id` from client headers or JSON payloads allows spoofing and `SoD` bypasses.

## Decision

Derive `tenant_id`, `team` (`app`/`BI`), and `roles` exclusively from server-verified **`Microsoft Entra ID` (`OIDC`)** JWT claims (`iss`, `aud`, `exp`, signature, group mappings). Local V0 development may use signed mock tokens solely behind an explicit non-production flag, never bypassing `PEP`/`PDP` checks.

## Consequences

* **Positive:** Eliminates client-side tenant/role spoofing and supports explicit backup approver groups for `SoD`.
* **Negative:** Requires staging/production `Entra ID` app registrations, clock synchronization, and token-revocation testing prior to V1 Go-Live.

