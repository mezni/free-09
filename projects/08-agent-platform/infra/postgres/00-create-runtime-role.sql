-- Local development bootstrap only. PostgreSQL executes this as its initial owner.
-- Do not reuse this password outside a disposable local environment.
CREATE ROLE agent_platform_app
    LOGIN
    PASSWORD 'local-app-password'
    NOSUPERUSER
    NOCREATEDB
    NOCREATEROLE
    NOINHERIT
    NOREPLICATION
    NOBYPASSRLS;

GRANT CONNECT ON DATABASE agent_platform TO agent_platform_app;
