
DO $$
DECLARE
    view_name TEXT;
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM pg_roles
        WHERE rolname = 'insurance_bi_reader'
          AND rolcanlogin
          AND NOT rolsuper
          AND NOT rolcreatedb
          AND NOT rolcreaterole
          AND NOT rolreplication
          AND NOT rolbypassrls
    ) THEN
        RAISE EXCEPTION 'BI reader role attributes are incorrect';
    END IF;

    IF NOT has_schema_privilege(
        'insurance_bi_reader',
        'bi',
        'USAGE'
    ) THEN
        RAISE EXCEPTION 'BI reader does not have schema USAGE';
    END IF;

    FOREACH view_name IN ARRAY ARRAY[
        'v_contract_portfolio',
        'v_monthly_premium',
        'v_claims_by_product',
        'v_business_kpis'
    ]
    LOOP
        IF NOT has_table_privilege(
            'insurance_bi_reader',
            'bi.' || view_name,
            'SELECT'
        ) THEN
            RAISE EXCEPTION
                'BI reader cannot SELECT approved view %',
                view_name;
        END IF;
    END LOOP;

    IF has_table_privilege(
        'insurance_bi_reader',
        'bi.customer',
        'SELECT'
    ) THEN
        RAISE EXCEPTION 'BI reader must not SELECT customer table';
    END IF;

    IF has_table_privilege(
        'insurance_bi_reader',
        'bi.insurance_contract',
        'SELECT'
    ) THEN
        RAISE EXCEPTION 'BI reader must not SELECT contract table';
    END IF;

    IF has_table_privilege(
        'insurance_bi_reader',
        'bi.claim',
        'SELECT'
    ) THEN
        RAISE EXCEPTION 'BI reader must not SELECT claim table';
    END IF;

    IF has_table_privilege(
        'insurance_bi_reader',
        'bi.payment',
        'SELECT'
    ) THEN
        RAISE EXCEPTION 'BI reader must not SELECT payment table';
    END IF;

    IF has_table_privilege(
        'insurance_bi_reader',
        'bi.insurance_product',
        'SELECT'
    ) THEN
        RAISE EXCEPTION 'BI reader must not SELECT insurance_product table';
    END IF;

    IF has_database_privilege(
        'insurance_bi_reader',
        current_database(),
        'CREATE'
    ) THEN
        RAISE EXCEPTION 'BI reader must not CREATE in database';
    END IF;

    RAISE NOTICE 'BI reader permissions verified successfully';
END
$$;

