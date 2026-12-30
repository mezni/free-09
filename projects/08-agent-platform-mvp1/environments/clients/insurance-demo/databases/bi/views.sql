CREATE OR REPLACE VIEW bi.v_contract_portfolio AS
SELECT
    c.contract_id,
    c.contract_number,
    c.customer_id,
    CONCAT(cu.first_name, ' ', cu.last_name) AS customer_name,
    cu.city,
    cu.province,
    p.product_code,
    p.product_name,
    p.product_line,
    c.start_date,
    c.end_date,
    c.annual_premium,
    c.currency,
    c.contract_status
FROM bi.insurance_contract c
JOIN bi.customer cu
    ON cu.customer_id = c.customer_id
JOIN bi.insurance_product p
    ON p.product_code = c.product_code;


CREATE OR REPLACE VIEW bi.v_monthly_premium AS
SELECT
    DATE_TRUNC('month', payment_date)::DATE AS reporting_month,
    currency,
    COUNT(*) AS payment_count,
    SUM(amount) AS premium_collected
FROM bi.payment
WHERE payment_type = 'premium'
  AND payment_status = 'completed'
GROUP BY
    DATE_TRUNC('month', payment_date)::DATE,
    currency;


CREATE OR REPLACE VIEW bi.v_claims_by_product AS
SELECT
    p.product_code,
    p.product_name,
    p.product_line,
    COUNT(cl.claim_id) AS claim_count,
    COALESCE(SUM(cl.claim_amount), 0) AS submitted_claim_amount,
    COALESCE(SUM(cl.approved_amount), 0) AS approved_claim_amount,
    COALESCE(
        SUM(
            CASE
                WHEN cl.claim_status = 'paid'
                THEN cl.approved_amount
                ELSE 0
            END
        ),
        0
    ) AS paid_claim_amount
FROM bi.insurance_product p
LEFT JOIN bi.insurance_contract c
    ON c.product_code = p.product_code
LEFT JOIN bi.claim cl
    ON cl.contract_id = c.contract_id
GROUP BY
    p.product_code,
    p.product_name,
    p.product_line;


CREATE OR REPLACE VIEW bi.v_business_kpis AS
SELECT
    (
        SELECT COUNT(*)
        FROM bi.customer
        WHERE customer_status = 'active'
    ) AS active_customers,

    (
        SELECT COUNT(*)
        FROM bi.insurance_contract
        WHERE contract_status = 'active'
    ) AS active_contracts,

    (
        SELECT COALESCE(SUM(annual_premium), 0)
        FROM bi.insurance_contract
        WHERE contract_status = 'active'
    ) AS active_annual_premium,

    (
        SELECT COUNT(*)
        FROM bi.claim
    ) AS total_claims,

    (
        SELECT COALESCE(SUM(claim_amount), 0)
        FROM bi.claim
    ) AS total_submitted_claim_amount,

    (
        SELECT COALESCE(SUM(approved_amount), 0)
        FROM bi.claim
        WHERE claim_status IN ('approved', 'paid')
    ) AS total_approved_claim_amount;
