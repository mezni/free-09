# MVP1-04 Acceptance Checklist

- [ ] Add the JWT cryptography dependency.
- [ ] Configure issuer, audience, public key, and trusted identity mappings.
- [ ] Wire authentication services during application startup.
- [ ] Mount `/v1/auth/me` for the local demo.
- [ ] Run unit and API tests.
- [ ] Confirm tenant context is obtained from `IdentityContext`, never from
      request input.
- [ ] Confirm every tenant-scoped DB transaction uses MVP1-03 transaction-local
      RLS context.
- [ ] Review logs for accidental token/private-key disclosure.
