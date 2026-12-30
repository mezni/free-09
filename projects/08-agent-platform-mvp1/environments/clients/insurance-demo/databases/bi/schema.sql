CREATE SCHEMA IF NOT EXISTS bi;

CREATE TABLE IF NOT EXISTS bi.customer (
    customer_id     VARCHAR(20) PRIMARY KEY,
    first_name      VARCHAR(100) NOT NULL,
    last_name       VARCHAR(100) NOT NULL,
    city            VARCHAR(100) NOT NULL,
    province        CHAR(2) NOT NULL,
    customer_since  DATE NOT NULL,
    customer_status VARCHAR(20) NOT NULL
        CHECK (customer_status IN ('active', 'inactive'))
);

CREATE TABLE IF NOT EXISTS bi.insurance_product (
    product_code  VARCHAR(30) PRIMARY KEY,
    product_name  VARCHAR(150) NOT NULL,
    product_line  VARCHAR(30) NOT NULL
        CHECK (product_line IN ('auto', 'home', 'life', 'commercial')),
    description   TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS bi.insurance_contract (
    contract_id    VARCHAR(30) PRIMARY KEY,
    contract_number VARCHAR(30) NOT NULL UNIQUE,
    customer_id    VARCHAR(20) NOT NULL
        REFERENCES bi.customer(customer_id),
    product_code   VARCHAR(30) NOT NULL
        REFERENCES bi.insurance_product(product_code),
    start_date     DATE NOT NULL,
    end_date       DATE NOT NULL,
    annual_premium NUMERIC(12, 2) NOT NULL
        CHECK (annual_premium > 0),
    currency       CHAR(3) NOT NULL DEFAULT 'CAD',
    contract_status VARCHAR(20) NOT NULL
        CHECK (contract_status IN ('active', 'expired', 'cancelled')),
    CHECK (end_date > start_date)
);

CREATE TABLE IF NOT EXISTS bi.claim (
    claim_id       VARCHAR(30) PRIMARY KEY,
    contract_id    VARCHAR(30) NOT NULL
        REFERENCES bi.insurance_contract(contract_id),
    claim_date     DATE NOT NULL,
    claim_type     VARCHAR(50) NOT NULL,
    claim_amount   NUMERIC(12, 2) NOT NULL
        CHECK (claim_amount >= 0),
    approved_amount NUMERIC(12, 2) NOT NULL DEFAULT 0
        CHECK (approved_amount >= 0),
    claim_status   VARCHAR(20) NOT NULL
        CHECK (
            claim_status IN (
                'submitted',
                'under_review',
                'approved',
                'rejected',
                'paid'
            )
        ),
    CHECK (approved_amount <= claim_amount)
);

CREATE TABLE IF NOT EXISTS bi.payment (
    payment_id     VARCHAR(30) PRIMARY KEY,
    contract_id    VARCHAR(30) NOT NULL
        REFERENCES bi.insurance_contract(contract_id),
    payment_date   DATE NOT NULL,
    payment_type   VARCHAR(20) NOT NULL
        CHECK (payment_type IN ('premium', 'claim')),
    amount         NUMERIC(12, 2) NOT NULL
        CHECK (amount > 0),
    payment_status VARCHAR(20) NOT NULL
        CHECK (payment_status IN ('pending', 'completed', 'failed')),
    currency       CHAR(3) NOT NULL DEFAULT 'CAD'
);

CREATE INDEX IF NOT EXISTS idx_contract_customer
    ON bi.insurance_contract(customer_id);

CREATE INDEX IF NOT EXISTS idx_contract_product
    ON bi.insurance_contract(product_code);

CREATE INDEX IF NOT EXISTS idx_contract_status
    ON bi.insurance_contract(contract_status);

CREATE INDEX IF NOT EXISTS idx_claim_contract
    ON bi.claim(contract_id);

CREATE INDEX IF NOT EXISTS idx_claim_date
    ON bi.claim(claim_date);

CREATE INDEX IF NOT EXISTS idx_payment_contract
    ON bi.payment(contract_id);

CREATE INDEX IF NOT EXISTS idx_payment_date
    ON bi.payment(payment_date);
