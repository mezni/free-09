
-- Insurance Demo: BI reader security configuration.
-- Run as a database administrator.

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM pg_roles
        WHERE rolname = 'insurance_bi_reader'
    ) THEN
        CREATE ROLE insurance_bi_reader
            LOGIN
            NOSUPERUSER
            NOCREATEDB
            NOCREATEROLE
            NOINHERIT
            NOREPLICATION
            NOBYPASSRLS;
    END IF;
END
$$;

-- Explicitly enforce restricted role attributes.
ALTER ROLE insurance_bi_reader
    NOSUPERUSER
    NOCREATEDB
    NOCREATEROLE
    NOINHERIT
    NOREPLICATION
    NOBYPASSRLS;

-- Revoke inherited public access to the BI schema objects.
REVOKE ALL PRIVILEGES ON SCHEMA bi FROM PUBLIC;
REVOKE ALL PRIVILEGES ON ALL TABLES IN SCHEMA bi FROM PUBLIC;

-- Revoke any previous direct grants to the BI reader.
REVOKE ALL PRIVILEGES ON SCHEMA bi FROM insurance_bi_reader;
REVOKE ALL PRIVILEGES ON ALL TABLES IN SCHEMA bi
    FROM insurance_bi_reader;

-- Allow access to the BI schema.
GRANT USAGE ON SCHEMA bi TO insurance_bi_reader;

-- Explicitly grant SELECT on approved views only.
GRANT SELECT ON
    bi.v_contract_portfolio,
    bi.v_monthly_premium,
    bi.v_claims_by_product,
    bi.v_business_kpis
TO insurance_bi_reader;

-- Do not grant access to future tables automatically.
-- Future views require explicit security review and grants.

