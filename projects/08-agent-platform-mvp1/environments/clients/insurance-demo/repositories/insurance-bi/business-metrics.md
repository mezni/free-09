
# Insurance BI — Business Metrics

**Version:** 1.0.0  
**Status:** Draft  
**Owner:** BI Team  
**Currency:** CAD for the initial synthetic dataset

## 1. Purpose

This document defines the business metrics available in the Insurance BI environment.

It provides:
- Business definitions
- Calculation rules
- SQL references
- Interpretation guidance
- Known limitations

Metrics must be interpreted according to their exact business definitions.

## 2. Customer metrics

### 2.1 Active Customers

**Definition:** Number of customers whose current status is active.

**SQL:**

```sql
SELECT COUNT(*)
FROM bi.customer
WHERE customer_status = 'active';
```

**Source:** `bi.customer`

**Interpretation:** Measures the number of customers currently classified as active.

It does not measure the number of customers with an active insurance contract.

## 3. Contract metrics

### 3.1 Active Contracts

**Definition:** Number of contracts whose status is active.

**SQL:**

```sql
SELECT COUNT(*)
FROM bi.insurance_contract
WHERE contract_status = 'active';
```

**Source:** `bi.insurance_contract`

### 3.2 Active Annual Premium

**Definition:** Sum of annual premiums for contracts classified as active.

**SQL:**

```sql
SELECT
    currency,
    SUM(annual_premium) AS active_annual_premium
FROM bi.insurance_contract
WHERE contract_status = 'active'
GROUP BY currency;
```

**Source:** `bi.insurance_contract`

**Important:** This metric represents annualized contractual premium, not actual cash collected.

It is not a measure of earned premium.

## 4. Premium collection metrics

### 4.1 Monthly Premium Collected

**Definition:** Total completed premium payments grouped by reporting month and currency.

**SQL:**

```sql
SELECT
    reporting_month,
    currency,
    payment_count,
    premium_collected
FROM bi.v_monthly_premium
ORDER BY reporting_month, currency;
```

**Source:** `bi.v_monthly_premium`

Only transactions satisfying both conditions are included:

- payment_type = `premium`
- payment_status = `completed`

Pending and failed payments are excluded.

### 4.2 Completed Premium Payment Count

**Definition:** Number of completed premium payment transactions.

**SQL:**

```sql
SELECT COUNT(*)
FROM bi.payment
WHERE payment_type = 'premium'
  AND payment_status = 'completed';
```

This metric counts payment transactions, not contracts or customers.

## 5. Claims metrics

### 5.1 Total Claims

**Definition:** Number of claims recorded in the database, regardless of status.

**SQL:**

```sql
SELECT COUNT(*)
FROM bi.claim;
```

**Source:** `bi.claim`

### 5.2 Submitted Claim Amount

**Definition:** Sum of submitted claim amounts across all claims.

**SQL:**

```sql
SELECT SUM(claim_amount)
FROM bi.claim;
```

This includes claims in all statuses.

### 5.3 Approved Claim Amount

**Definition:** Sum of approved amounts for claims whose status is approved or paid.

**SQL:**

```sql
SELECT SUM(approved_amount)
FROM bi.claim
WHERE claim_status IN ('approved', 'paid');
```

**Source:** `bi.claim`

### 5.4 Paid Claim Amount

**Definition:** Sum of approved amounts for claims whose status is paid.

**SQL:**

```sql
SELECT
    SUM(approved_amount)
FROM bi.claim
WHERE claim_status = 'paid';
```

This is a claim-status-based measure, not a reconciliation against payment transactions.

### 5.5 Claims by Product

**Definition:** Claim volume and amounts grouped by insurance product.

**SQL:**

```sql
SELECT
    product_code,
    product_name,
    product_line,
    claim_count,
    submitted_claim_amount,
    approved_claim_amount,
    paid_claim_amount
FROM bi.v_claims_by_product
ORDER BY product_line, product_name;
```

**Source:** `bi.v_claims_by_product`

## 6. Executive KPI view

The view `bi.v_business_kpis` exposes the following indicators:

| KPI | Definition |
|---|---|
| active_customers | Customers with active status |
| active_contracts | Contracts with active status |
| active_annual_premium | Sum of annual premiums for active contracts |
| total_claims | Total recorded claims |
| total_submitted_claim_amount | Sum of all submitted claim amounts |
| total_approved_claim_amount | Approved amounts for approved and paid claims |

**SQL:**

```sql
SELECT *
FROM bi.v_business_kpis;
```

## 7. Metric interpretation rules

### Annual Premium vs Premium Collected

These indicators must not be confused.

- Active Annual Premium measures the annual premium value associated with active contracts.
- Premium Collected measures actual completed premium payment transactions.

The values may differ because of:
- Payment frequency
- Payment timing
- Contract duration
- Outstanding balances
- Failed or pending payments

### Submitted vs Approved vs Paid Claims

- Submitted Claim Amount: original amount requested.
- Approved Claim Amount: amount approved for claims in approved or paid status.
- Paid Claim Amount: approved amount for claims in paid status.

These metrics are not interchangeable.

### Claim Payment Reconciliation

The current model does not enforce a reconciliation between:
- `bi.claim.approved_amount`
- `bi.payment.amount` where `payment_type = 'claim'`

Therefore, paid claim amounts should not be assumed to equal completed claim payment transactions.

## 8. Currency rules

Monetary metrics must be grouped by currency.

The model does not provide:
- Exchange rates
- Currency conversion dates
- Base currency normalization

Do not aggregate different currencies into one financial total without a documented conversion policy.

The initial demonstration dataset is expected to use CAD.

## 9. Metrics not currently supported

The following metrics should not be calculated from the current model without additional business definitions and data:

- Loss Ratio
- Earned Premium
- Customer Lifetime Value
- Claim Frequency per Earned Contract Year
- Claim Settlement Time
- Profitability by Product
- Outstanding Claim Liability
- Payment Collection Rate

In particular, Loss Ratio requires a clearly defined incurred-claims numerator and earned-premium denominator. The current schema does not provide all the required information.

## 10. Data quality and governance

Before using a metric in a business decision:

1. Verify the source view or table.
2. Verify the reporting period.
3. Confirm the currency.
4. Confirm the status filters.
5. Check whether the metric represents a count, amount, annualized value or cash transaction.
6. Record the definition and query version.

All generated SQL must use approved data sources and must respect the user's BI permissions.

