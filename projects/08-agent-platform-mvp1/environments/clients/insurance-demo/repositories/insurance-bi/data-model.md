
# Insurance BI — Data Model

**Version:** 1.0.0  
**Status:** Draft  
**Database:** `insurance`  
**Schema:** `bi`

## 1. Overview

The Insurance BI database uses a relational model with five primary entities:

1. Customer
2. Insurance Product
3. Insurance Contract
4. Claim
5. Payment

The model supports analytical reporting across customers, contracts, products, claims and financial transactions.

## 2. Entity Relationship Diagram

```mermaid
erDiagram
    CUSTOMER ||--o{ INSURANCE_CONTRACT : owns
    INSURANCE_PRODUCT ||--o{ INSURANCE_CONTRACT : classifies
    INSURANCE_CONTRACT ||--o{ CLAIM : receives
    INSURANCE_CONTRACT ||--o{ PAYMENT : generates

    CUSTOMER {
        varchar customer_id PK
        varchar first_name
        varchar last_name
        varchar city
        char province
        date customer_since
        varchar customer_status
    }

    INSURANCE_PRODUCT {
        varchar product_code PK
        varchar product_name
        varchar product_line
        text description
    }

    INSURANCE_CONTRACT {
        varchar contract_id PK
        varchar contract_number UK
        varchar customer_id FK
        varchar product_code FK
        date start_date
        date end_date
        numeric annual_premium
        char currency
        varchar contract_status
    }

    CLAIM {
        varchar claim_id PK
        varchar contract_id FK
        date claim_date
        varchar claim_type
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
        char currency
    }
```

## 3. Entity descriptions

### Customer

Represents an insurance customer.

A customer can own multiple insurance contracts.

### Insurance Product

Represents an insurance product offered by the company.

A product can be associated with multiple contracts.

### Insurance Contract

Represents the contractual relationship between a customer and an insurance product.

Each contract:
- Belongs to one customer.
- References one insurance product.
- Can have multiple claims.
- Can have multiple payments.

### Claim

Represents a claim submitted against an insurance contract.

A claim contains:
- Submission date
- Claim type
- Submitted amount
- Approved amount
- Claim status

### Payment

Represents a financial transaction associated with a contract.

Payment types:
- Premium
- Claim

Payment statuses:
- Pending
- Completed
- Failed

## 4. Analytical model

The analytical model exposes four views.

| View | Grain | Main purpose |
|---|---|---|
| v_contract_portfolio | One row per contract | Contract portfolio analysis |
| v_monthly_premium | One row per month and currency | Premium collection analysis |
| v_claims_by_product | One row per product | Claims analysis |
| v_business_kpis | One row for the complete dataset | Executive indicators |

## 5. Data flow

```mermaid
flowchart TD
    A[Customer] --> C[Insurance Contract]
    B[Insurance Product] --> C
    C --> D[Claims]
    C --> E[Payments]

    C --> F[v_contract_portfolio]
    D --> G[v_claims_by_product]
    B --> G
    E --> H[v_monthly_premium]

    F --> I[BI Reports]
    G --> I
    H --> I
    C --> J[v_business_kpis]
    D --> J
    J --> I
```

## 6. Modeling decisions

- PostgreSQL is the analytical database engine.
- The model is normalized around five core entities.
- Foreign keys enforce entity relationships.
- Business reporting is exposed through database views.
- Monetary values use `NUMERIC(12,2)`.
- Currency is stored explicitly on contracts and payments.
- The initial demonstration dataset uses CAD.
- No currency conversion is performed by the current model.

## 7. Security considerations

- Customer and contract information is Confidential.
- Direct table access should be restricted.
- BI consumers should use approved views.
- Database access must use a dedicated read-only role.
- Access to each data source must be authorized by the platform.
- Row-level security or equivalent restrictions must be introduced if team-specific data segregation becomes necessary.

## 8. Known limitations

The model is designed for demonstration and architecture validation.

It is not a complete insurance enterprise data model.

Future extensions may include:
- Policy endorsements
- Contract renewal history
- Customer consent
- Claims assessment history
- Payment allocation
- Broker and intermediary entities
- Currency conversion
- Earned premium
- Accounting and reconciliation

