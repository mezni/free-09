
# Insurance BI — Data Dictionary

**Version:** 1.0.0  
**Status:** Draft  
**Database:** `insurance`  
**Schema:** `bi`  
**Owner:** BI Team  
**Classification:** Synthetic demonstration data

## 1. Purpose

This document describes the relational data model used by the Insurance BI environment.

The database contains synthetic insurance information for analytical use cases:

- Customer analysis
- Insurance product analysis
- Contract portfolio analysis
- Claims analysis
- Premium collection analysis
- Business KPI reporting

All data is synthetic and intended exclusively for demonstration and development.

## 2. Data classification

| Classification | Description | Examples |
|---|---|---|
| Public | Information intended for unrestricted distribution | None currently |
| Internal | General business information | Product descriptions |
| Confidential | Customer or business information requiring controlled access | Customer names, locations, contracts, claims, payments |
| Restricted | Highly sensitive information requiring additional controls | None currently |

The following rules apply:

- Customer names and locations are Confidential.
- Contract identifiers and financial information are Confidential.
- Claim and payment information is Confidential.
- Product descriptions are Internal.
- All tables must be accessed through authorized database roles.
- BI agents must use approved views rather than unrestricted table access.

## 3. Tables

### 3.1 `bi.customer`

Stores synthetic customer information.

| Column | Type | Nullable | Description | Classification |
|---|---|---|---|---|
| customer_id | VARCHAR(20) | No | Unique customer identifier (PK) | Confidential |
| first_name | VARCHAR(100) | No | Customer first name | Confidential |
| last_name | VARCHAR(100) | No | Customer last name | Confidential |
| city | VARCHAR(100) | No | Customer city | Confidential |
| province | CHAR(2) | No | Province code | Confidential |
| customer_since | DATE | No | Customer relationship start date | Confidential |
| customer_status | VARCHAR(20) | No | Customer status: active or inactive | Confidential |

Constraints:
- Primary key: `customer_id`
- `customer_status` must be `active` or `inactive`.

### 3.2 `bi.insurance_product`

Stores available insurance products.

| Column | Type | Nullable | Description | Classification |
|---|---|---|---|---|
| product_code | VARCHAR(30) | No | Unique product code (PK) | Internal |
| product_name | VARCHAR(150) | No | Product display name | Internal |
| product_line | VARCHAR(30) | No | Product category | Internal |
| description | TEXT | No | Product description | Internal |

Allowed product lines:
- auto
- home
- life
- commercial

### 3.3 `bi.insurance_contract`

Stores insurance contracts associated with customers and products.

| Column | Type | Nullable | Description | Classification |
|---|---|---|---|---|
| contract_id | VARCHAR(30) | No | Unique contract identifier (PK) | Confidential |
| contract_number | VARCHAR(30) | No | Business contract number (unique) | Confidential |
| customer_id | VARCHAR(20) | No | Customer reference (FK) | Confidential |
| product_code | VARCHAR(30) | No | Product reference (FK) | Internal |
| start_date | DATE | No | Contract start date | Confidential |
| end_date | DATE | No | Contract end date | Confidential |
| annual_premium | NUMERIC(12,2) | No | Annual contract premium | Confidential |
| currency | CHAR(3) | No | ISO-style currency code; defaults to CAD | Internal |
| contract_status | VARCHAR(20) | No | Contract lifecycle status | Confidential |

Allowed contract statuses:
- active
- expired
- cancelled

Constraints:
- `contract_number` is unique.
- `customer_id` references `bi.customer`.
- `product_code` references `bi.insurance_product`.
- `annual_premium` must be greater than zero.
- `end_date` must be later than `start_date`.

### 3.4 `bi.claim`

Stores claims submitted against insurance contracts.

| Column | Type | Nullable | Description | Classification |
|---|---|---|---|---|
| claim_id | VARCHAR(30) | No | Unique claim identifier (PK) | Confidential |
| contract_id | VARCHAR(30) | No | Related contract (FK) | Confidential |
| claim_date | DATE | No | Claim submission date | Confidential |
| claim_type | VARCHAR(50) | No | Claim category | Confidential |
| claim_amount | NUMERIC(12,2) | No | Submitted claim amount | Confidential |
| approved_amount | NUMERIC(12,2) | No | Approved claim amount | Confidential |
| claim_status | VARCHAR(20) | No | Claim lifecycle status | Confidential |

Allowed claim statuses:
- submitted
- under_review
- approved
- rejected
- paid

Constraints:
- `contract_id` references `bi.insurance_contract`.
- `claim_amount` must be greater than or equal to zero.
- `approved_amount` must be greater than or equal to zero.
- `approved_amount` cannot exceed `claim_amount`.

### 3.5 `bi.payment`

Stores premium and claim payment transactions.

| Column | Type | Nullable | Description | Classification |
|---|---|---|---|---|
| payment_id | VARCHAR(30) | No | Unique payment identifier (PK) | Confidential |
| contract_id | VARCHAR(30) | No | Related contract (FK) | Confidential |
| payment_date | DATE | No | Payment date | Confidential |
| payment_type | VARCHAR(20) | No | premium or claim | Confidential |
| amount | NUMERIC(12,2) | No | Transaction amount | Confidential |
| payment_status | VARCHAR(20) | No | Payment processing status | Confidential |
| currency | CHAR(3) | No | Currency code; defaults to CAD | Internal |

Allowed payment types:
- premium
- claim

Allowed payment statuses:
- pending
- completed
- failed

Constraints:
- `contract_id` references `bi.insurance_contract`.
- `amount` must be greater than zero.

## 4. Relationships

- One customer can have multiple contracts.
- One insurance product can be associated with multiple contracts.
- One contract can have multiple claims.
- One contract can have multiple payments.

## 5. Indexes

The following indexes support common analytical and filtering operations:

| Index | Table | Column |
|---|---|---|
| idx_contract_customer | insurance_contract | customer_id |
| idx_contract_product | insurance_contract | product_code |
| idx_contract_status | insurance_contract | contract_status |
| idx_claim_contract | claim | contract_id |
| idx_claim_date | claim | claim_date |
| idx_payment_contract | payment | contract_id |
| idx_payment_date | payment | payment_date |

## 6. Analytical views

| View | Purpose |
|---|---|
| `bi.v_contract_portfolio` | Contract portfolio enriched with customer and product attributes |
| `bi.v_monthly_premium` | Monthly completed premium payments |
| `bi.v_claims_by_product` | Claims aggregated by insurance product |
| `bi.v_business_kpis` | High-level business indicators |

### 6.1 `bi.v_contract_portfolio`

Combines contracts, customers and products.

Contains:
- Contract identifiers and dates
- Customer identifier and display name
- City and province
- Product code, name and line
- Annual premium and currency
- Contract status

### 6.2 `bi.v_monthly_premium`

Aggregates completed premium payments by month and currency.

Contains:
- reporting_month
- currency
- payment_count
- premium_collected

Only payments where:
- payment_type = `premium`
- payment_status = `completed`

are included.

### 6.3 `bi.v_claims_by_product`

Aggregates claims by insurance product.

Contains:
- Product identifiers and classification
- Claim count
- Submitted claim amount
- Approved claim amount
- Paid claim amount

Products without claims remain visible with zero-valued aggregates.

### 6.4 `bi.v_business_kpis`

Provides the following indicators:
- active_customers
- active_contracts
- active_annual_premium
- total_claims
- total_submitted_claim_amount
- total_approved_claim_amount

## 7. Data quality considerations

- Foreign keys enforce referential integrity.
- Check constraints validate statuses and financial amounts.
- Contract end dates must follow start dates.
- Approved claim amounts cannot exceed submitted amounts.
- Currency must be considered when aggregating monetary values.
- The model does not currently contain an exchange-rate table.
- The model does not define earned premium or a complete accounting period.

## 8. Known limitations

This is a simplified analytical model.

It does not currently implement:
- Customer consent and retention metadata
- Currency conversion
- Historical contract versions
- Claim event history
- Payment allocation and reconciliation
- Earned premium calculation
- Full regulatory reporting definitions

These limitations must be considered before using the model for production financial reporting.

