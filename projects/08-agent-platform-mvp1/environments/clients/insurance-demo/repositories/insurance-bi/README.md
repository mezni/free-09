# Insurance BI

## Purpose

This repository describes the analytical data environment for the
insurance-demo tenant.

It provides synthetic insurance data and reporting definitions for
business intelligence use cases.

## Data source

- PostgreSQL database: insurance
- Schema: bi
- Data classification: synthetic
- Currency: CAD

## Data domains

- Customers
- Insurance products
- Contracts
- Claims
- Payments

## Analytical views

| View | Purpose |
|---|---|
| v_contract_portfolio | Contract portfolio and customer context |
| v_monthly_premium | Collected premium by month |
| v_claims_by_product | Claims grouped by insurance product |
| v_business_kpis | High-level business indicators |

## Initialize the database

From the agent-platform repository root:

```bash
./scripts/client-env/init-bi.sh



Create `data-dictionary.md`:

```markdown
# Insurance BI Data Dictionary

## bi.customer

| Column | Type | Description |
|---|---|---|
| customer_id | VARCHAR(20) | Unique customer identifier |
| first_name | VARCHAR(100) | Synthetic first name |
| last_name | VARCHAR(100) | Synthetic last name |
| city | VARCHAR(100) | Customer city |
| province | CHAR(2) | Province or territory code |
| customer_since | DATE | Customer relationship start date |
| customer_status | VARCHAR(20) | active or inactive |

## bi.insurance_product

| Column | Type | Description |
|---|---|---|
| product_code | VARCHAR(30) | Unique product code |
| product_name | VARCHAR(150) | Business product name |
| product_line | VARCHAR(30) | auto, home, life or commercial |
| description | TEXT | Product description |

## bi.insurance_contract

| Column | Type | Description |
|---|---|---|
| contract_id | VARCHAR(30) | Internal contract identifier |
| contract_number | VARCHAR(30) | Business contract number |
| customer_id | VARCHAR(20) | Customer foreign key |
| product_code | VARCHAR(30) | Product foreign key |
| start_date | DATE | Contract start |
| end_date | DATE | Contract expiry |
| annual_premium | NUMERIC(12,2) | Annual premium amount |
| currency | CHAR(3) | ISO-style currency code |
| contract_status | VARCHAR(20) | active, expired or cancelled |

## bi.claim

| Column | Type | Description |
|---|---|---|
| claim_id | VARCHAR(30) | Claim identifier |
| contract_id | VARCHAR(30) | Related contract |
| claim_date | DATE | Claim submission date |
| claim_type | VARCHAR(50) | Claim category |
| claim_amount | NUMERIC(12,2) | Submitted amount |
| approved_amount | NUMERIC(12,2) | Approved amount |
| claim_status | VARCHAR(20) | Claim lifecycle status |

## bi.payment

| Column | Type | Description |
|---|---|---|
| payment_id | VARCHAR(30) | Payment identifier |
| contract_id | VARCHAR(30) | Related contract |
| payment_date | DATE | Payment date |
| payment_type | VARCHAR(20) | premium or claim |
| amount | NUMERIC(12,2) | Payment amount |
| payment_status | VARCHAR(20) | pending, completed or failed |
| currency | CHAR(3) | Currency code |

# Insurance Business Metrics

All definitions below are demo definitions, not approved production
business definitions.

| Metric | Definition | Source |
|---|---|---|
| Active customers | Count of customers with active status | bi.customer |
| Active contracts | Count of contracts with active status | bi.insurance_contract |
| Active annual premium | Sum of annual premiums for active contracts | bi.insurance_contract |
| Total claims | Count of submitted claim records in the dataset | bi.claim |
| Submitted claim amount | Sum of all submitted claim amounts | bi.claim |
| Approved claim amount | Sum of approved amounts for approved and paid claims | bi.claim |
| Collected premium | Completed premium payments | bi.payment |
| Paid claims | Completed claim payments | bi.payment |

## Important distinctions

- Active annual premium is a contract-based annual amount.
- Collected premium is a payment-based cash amount.
- Submitted claim amount is not the same as approved claim amount.
- Approved claim amount is not the same as paid claim amount.
- A production loss ratio requires a formally defined earned-premium
  calculation and consistent reporting periods.

## Reporting rules

- Monetary values are in CAD unless a different currency is explicitly
  selected.
- Do not aggregate different currencies without conversion.
- Always state the reporting period.
- Identify whether the metric is contract-based or payment-based.
- Treat this dataset as synthetic.

# Insurance BI Data Model

## Entities

- Customer
- Insurance Product
- Insurance Contract
- Claim
- Payment

## Relationships

- A customer can own multiple contracts.
- An insurance product can be associated with multiple contracts.
- A contract can have multiple claims.
- A contract can have multiple payments.

## ERD

```mermaid
erDiagram
    CUSTOMER ||--o{ INSURANCE_CONTRACT : owns
    INSURANCE_PRODUCT ||--o{ INSURANCE_CONTRACT : defines
    INSURANCE_CONTRACT ||--o{ CLAIM : receives
    INSURANCE_CONTRACT ||--o{ PAYMENT : generates

    CUSTOMER {
        varchar customer_id PK
        varchar first_name
        varchar last_name
        varchar province
        date customer_since
        varchar customer_status
    }

    INSURANCE_PRODUCT {
        varchar product_code PK
        varchar product_name
        varchar product_line
    }

    INSURANCE_CONTRACT {
        varchar contract_id PK
        varchar customer_id FK
        varchar product_code FK
        date start_date
        date end_date
        numeric annual_premium
        varchar contract_status
    }

    CLAIM {
        varchar claim_id PK
        varchar contract_id FK
        date claim_date
        numeric claim_amount
        numeric approved_amount
        varchar claim_status
    }

    PAYMENT {
        varchar payment_id PK
        varchar contract_id FK
        date payment_date
        varchar payment_type
        numeric amount
        varchar payment_status
    }



Create `environments/clients/insurance-demo/databases/bi/README.md`:

```markdown
# BI Database

## Schema

All BI tables and views are in PostgreSQL schema `bi`.

## Initialization order

1. schema.sql
2. seed.sql
3. views.sql

## Validation

Run `verify.sql` after initialization.

## Reinitialization

The SQL scripts are designed to be repeatable for the supplied demo data.
They do not delete existing records.

To remove the complete local PostgreSQL database volume, use the separate
client environment reset script. This is destructive and should only be
used when a complete environment reset is intended.
