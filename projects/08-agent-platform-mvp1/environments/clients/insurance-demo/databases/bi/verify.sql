DO $$
DECLARE
    customer_count INTEGER;
    product_count INTEGER;
    contract_count INTEGER;
    claim_count INTEGER;
    payment_count INTEGER;
    view_count INTEGER;
BEGIN
    SELECT COUNT(*) INTO customer_count FROM bi.customer;
    SELECT COUNT(*) INTO product_count FROM bi.insurance_product;
    SELECT COUNT(*) INTO contract_count FROM bi.insurance_contract;
    SELECT COUNT(*) INTO claim_count FROM bi.claim;
    SELECT COUNT(*) INTO payment_count FROM bi.payment;

    IF customer_count <> 8 THEN
        RAISE EXCEPTION 'Expected 8 customers, found %', customer_count;
    END IF;

    IF product_count <> 5 THEN
        RAISE EXCEPTION 'Expected 5 products, found %', product_count;
    END IF;

    IF contract_count <> 12 THEN
        RAISE EXCEPTION 'Expected 12 contracts, found %', contract_count;
    END IF;

    IF claim_count <> 8 THEN
        RAISE EXCEPTION 'Expected 8 claims, found %', claim_count;
    END IF;

    IF payment_count <> 12 THEN
        RAISE EXCEPTION 'Expected 12 payments, found %', payment_count;
    END IF;

    SELECT COUNT(*)
    INTO view_count
    FROM information_schema.views
    WHERE table_schema = 'bi'
      AND table_name IN (
          'v_contract_portfolio',
          'v_monthly_premium',
          'v_claims_by_product',
          'v_business_kpis'
      );

    IF view_count <> 4 THEN
        RAISE EXCEPTION 'Expected 4 analytical views, found %', view_count;
    END IF;

    RAISE NOTICE 'BI database validation passed.';
END $$;
