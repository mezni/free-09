# MVP1-03 Acceptance Checklist

- [ ] Root workspace syncs with new SQLAlchemy/Alembic/psycopg dependencies.
- [ ] PostgreSQL starts using Compose on loopback only.
- [ ] Runtime role exists and is `NOSUPERUSER NOBYPASSRLS`.
- [ ] Alembic migration creates `agents`.
- [ ] `agents` has RLS enabled and forced.
- [ ] Tenant policy has both `USING` and `WITH CHECK`.
- [ ] Application connects with `agent_platform_app`, not migration owner.
- [ ] Tenant context is set transaction-locally before repository access.
- [ ] Unit tests and quality gates pass.
- [ ] Optional PostgreSQL integration test confirms cross-tenant reads/writes are blocked.
