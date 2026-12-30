INSERT INTO bi.customer (
    customer_id, first_name, last_name, city, province,
    customer_since, customer_status
)
VALUES
    ('CUS-0001', 'Emma', 'Wilson', 'Toronto', 'ON', '2020-03-15', 'active'),
    ('CUS-0002', 'Noah', 'Martin', 'Oakville', 'ON', '2021-06-10', 'active'),
    ('CUS-0003', 'Olivia', 'Brown', 'Ottawa', 'ON', '2019-11-20', 'active'),
    ('CUS-0004', 'Liam', 'Taylor', 'Montreal', 'QC', '2022-02-01', 'active'),
    ('CUS-0005', 'Ava', 'Anderson', 'Vancouver', 'BC', '2018-08-12', 'active'),
    ('CUS-0006', 'Ethan', 'Thomas', 'Calgary', 'AB', '2023-01-05', 'active'),
    ('CUS-0007', 'Sophia', 'Jackson', 'Toronto', 'ON', '2020-09-30', 'inactive'),
    ('CUS-0008', 'Lucas', 'White', 'Hamilton', 'ON', '2024-04-18', 'active')
ON CONFLICT (customer_id) DO NOTHING;


INSERT INTO bi.insurance_product (
    product_code, product_name, product_line, description
)
VALUES
    (
        'AUTO-STANDARD',
        'Auto Standard',
        'auto',
        'Standard personal automobile insurance.'
    ),
    (
        'AUTO-PREMIUM',
        'Auto Premium',
        'auto',
        'Enhanced automobile insurance coverage.'
    ),
    (
        'HOME-STANDARD',
        'Home Standard',
        'home',
        'Standard residential property insurance.'
    ),
    (
        'LIFE-TERM',
        'Term Life',
        'life',
        'Term life insurance coverage.'
    ),
    (
        'COMMERCIAL-PLUS',
        'Commercial Plus',
        'commercial',
        'Small business insurance coverage.'
    )
ON CONFLICT (product_code) DO NOTHING;


INSERT INTO bi.insurance_contract (
    contract_id, contract_number, customer_id, product_code,
    start_date, end_date, annual_premium, currency, contract_status
)
VALUES
    ('CTR-0001', 'POL-2026-0001', 'CUS-0001', 'AUTO-PREMIUM',
     '2026-01-01', '2027-01-01', 1250.00, 'CAD', 'active'),

    ('CTR-0002', 'POL-2026-0002', 'CUS-0002', 'HOME-STANDARD',
     '2025-03-01', '2026-12-31', 980.00, 'CAD', 'active'),

    ('CTR-0003', 'POL-2026-0003', 'CUS-0003', 'LIFE-TERM',
     '2024-06-01', '2025-06-01', 720.00, 'CAD', 'expired'),

    ('CTR-0004', 'POL-2026-0004', 'CUS-0004', 'AUTO-STANDARD',
     '2025-09-01', '2027-09-01', 890.00, 'CAD', 'cancelled'),

    ('CTR-0005', 'POL-2026-0005', 'CUS-0005', 'HOME-STANDARD',
     '2026-02-01', '2027-02-01', 1450.00, 'CAD', 'active'),

    ('CTR-0006', 'POL-2026-0006', 'CUS-0006', 'COMMERCIAL-PLUS',
     '2026-04-01', '2027-04-01', 3200.00, 'CAD', 'active'),

    ('CTR-0007', 'POL-2026-0007', 'CUS-0007', 'AUTO-STANDARD',
     '2024-01-01', '2025-01-01', 850.00, 'CAD', 'expired'),

    ('CTR-0008', 'POL-2026-0008', 'CUS-0008', 'LIFE-TERM',
     '2026-05-01', '2036-05-01', 1100.00, 'CAD', 'active'),

    ('CTR-0009', 'POL-2026-0009', 'CUS-0001', 'HOME-STANDARD',
     '2025-07-01', '2026-07-01', 1300.00, 'CAD', 'expired'),

    ('CTR-0010', 'POL-2026-0010', 'CUS-0002', 'AUTO-STANDARD',
     '2026-06-01', '2027-06-01', 1050.00, 'CAD', 'active'),

    ('CTR-0011', 'POL-2026-0011', 'CUS-0005', 'AUTO-PREMIUM',
     '2026-08-01', '2027-08-01', 1600.00, 'CAD', 'active'),

    ('CTR-0012', 'POL-2026-0012', 'CUS-0006', 'HOME-STANDARD',
     '2025-05-01', '2026-05-01', 1150.00, 'CAD', 'expired')
ON CONFLICT (contract_id) DO NOTHING;


INSERT INTO bi.claim (
    claim_id, contract_id, claim_date, claim_type,
    claim_amount, approved_amount, claim_status
)
VALUES
    ('CLM-0001', 'CTR-0001', '2026-02-15', 'collision',
     4500.00, 4200.00, 'paid'),

    ('CLM-0002', 'CTR-0002', '2026-03-20', 'water_damage',
     7200.00, 6500.00, 'paid'),

    ('CLM-0003', 'CTR-0005', '2026-04-11', 'property_damage',
     3100.00, 0.00, 'under_review'),

    ('CLM-0004', 'CTR-0006', '2026-05-02', 'commercial_property',
     12000.00, 10000.00, 'approved'),

    ('CLM-0005', 'CTR-0007', '2025-02-14', 'collision',
     2800.00, 2500.00, 'paid'),

    ('CLM-0006', 'CTR-0010', '2026-07-19', 'windshield',
     850.00, 850.00, 'paid'),

    ('CLM-0007', 'CTR-0011', '2026-09-10', 'collision',
     6400.00, 6000.00, 'approved'),

    ('CLM-0008', 'CTR-0012', '2025-10-08', 'water_damage',
     1900.00, 0.00, 'rejected')
ON CONFLICT (claim_id) DO NOTHING;


INSERT INTO bi.payment (
    payment_id, contract_id, payment_date, payment_type,
    amount, payment_status, currency
)
VALUES
    ('PAY-0001', 'CTR-0001', '2026-01-01', 'premium',
     1250.00, 'completed', 'CAD'),

    ('PAY-0002', 'CTR-0002', '2026-03-01', 'premium',
     980.00, 'completed', 'CAD'),

    ('PAY-0003', 'CTR-0001', '2026-02-20', 'claim',
     4200.00, 'completed', 'CAD'),

    ('PAY-0004', 'CTR-0002', '2026-03-25', 'claim',
     6500.00, 'completed', 'CAD'),

    ('PAY-0005', 'CTR-0005', '2026-02-01', 'premium',
     1450.00, 'completed', 'CAD'),

    ('PAY-0006', 'CTR-0006', '2026-04-01', 'premium',
     3200.00, 'completed', 'CAD'),

    ('PAY-0007', 'CTR-0007', '2025-02-14', 'claim',
     2500.00, 'completed', 'CAD'),

    ('PAY-0008', 'CTR-0010', '2026-06-01', 'premium',
     1050.00, 'completed', 'CAD'),

    ('PAY-0009', 'CTR-0010', '2026-07-20', 'claim',
     850.00, 'completed', 'CAD'),

    ('PAY-0010', 'CTR-0011', '2026-08-01', 'premium',
     1600.00, 'completed', 'CAD'),

    ('PAY-0011', 'CTR-0011', '2026-09-15', 'claim',
     6000.00, 'pending', 'CAD'),

    ('PAY-0012', 'CTR-0012', '2025-05-01', 'premium',
     1150.00, 'completed', 'CAD')
ON CONFLICT (payment_id) DO NOTHING;
