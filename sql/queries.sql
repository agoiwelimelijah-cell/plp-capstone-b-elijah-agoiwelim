-- KopaFlow Digital Finance (Track B Capstone) — Analytical SQL Queries (SQLite)

-- Q1 (CTE + Multi-Table JOIN): Product Type x Risk Tier volume, default rate & PAR 30+
WITH loan_dpd AS (
    SELECT loan_id, MAX(is_dpd_30_plus) AS had_dpd_30_plus
    FROM repayments
    GROUP BY loan_id
)
SELECT
    l.product_type,
    c.risk_tier,
    COUNT(l.loan_id) AS total_loans,
    ROUND(SUM(l.principal_kes), 2) AS total_principal_kes,
    ROUND(AVG(l.principal_kes), 2) AS avg_ticket_kes,
    ROUND(100.0 * AVG(l.is_default), 2) AS default_rate_pct,
    ROUND(100.0 * AVG(COALESCE(ld.had_dpd_30_plus, 0)), 2) AS par_30_pct
FROM loans l
INNER JOIN customers c ON l.customer_key = c.customer_key
LEFT JOIN loan_dpd ld ON l.loan_id = ld.loan_id
GROUP BY l.product_type, c.risk_tier
ORDER BY default_rate_pct DESC, total_principal_kes DESC;

-- Q2 (GROUP BY with HAVING): High-risk Region x Channel x Product cells (>=35 loans, >15% default)
SELECT
    c.region,
    l.channel,
    l.product_type,
    COUNT(DISTINCT l.loan_id) AS loan_count,
    ROUND(SUM(l.principal_kes), 2) AS principal_exposed_kes,
    ROUND(100.0 * AVG(l.is_default), 2) AS default_rate_pct,
    ROUND(AVG(c.monthly_income_kes), 2) AS avg_borrower_income_kes
FROM loans l
INNER JOIN customers c ON l.customer_key = c.customer_key
GROUP BY c.region, l.channel, l.product_type
HAVING COUNT(DISTINCT l.loan_id) >= 35
   AND AVG(l.is_default) > 0.15
ORDER BY default_rate_pct DESC, principal_exposed_kes DESC;

-- Q3 (Window Functions LAG & Cumulative SUM): Monthly disbursement growth & exposure
WITH monthly_metrics AS (
    SELECT
        disbursement_month,
        COUNT(*) AS loans_disbursed,
        ROUND(SUM(principal_kes), 2) AS monthly_principal_kes,
        ROUND(100.0 * AVG(is_default), 2) AS default_rate_pct
    FROM loans
    GROUP BY disbursement_month
)
SELECT
    disbursement_month,
    loans_disbursed,
    monthly_principal_kes,
    default_rate_pct,
    ROUND(100.0 * (monthly_principal_kes - LAG(monthly_principal_kes) OVER (ORDER BY disbursement_month))
        / NULLIF(LAG(monthly_principal_kes) OVER (ORDER BY disbursement_month), 0), 2) AS mom_principal_growth_pct,
    ROUND(SUM(monthly_principal_kes) OVER (
        ORDER BY disbursement_month ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ), 2) AS cumulative_principal_kes
FROM monthly_metrics
ORDER BY disbursement_month;

-- Q4 (CTE + RANK Window Function): Acquisition channel quality & net risk-adjusted yield
WITH channel_perf AS (
    SELECT
        l.channel,
        COUNT(DISTINCT l.loan_id) AS total_loans,
        ROUND(SUM(l.principal_kes), 2) AS total_principal_kes,
        ROUND(100.0 * AVG(c.kyc_verified), 2) AS kyc_verified_pct,
        ROUND(100.0 * AVG(l.is_default), 2) AS default_rate_pct,
        ROUND(SUM(l.principal_kes * l.interest_rate + l.origination_fee_kes)
            - SUM(CASE WHEN l.is_default = 1 THEN l.principal_kes * 0.65 ELSE 0 END), 2) AS est_net_margin_kes
    FROM loans l
    INNER JOIN customers c ON l.customer_key = c.customer_key
    GROUP BY l.channel
)
SELECT
    channel, total_loans, total_principal_kes, kyc_verified_pct, default_rate_pct, est_net_margin_kes,
    ROUND(100.0 * est_net_margin_kes / NULLIF(total_principal_kes, 0), 2) AS net_yield_pct,
    RANK() OVER (ORDER BY (est_net_margin_kes / NULLIF(total_principal_kes, 0)) DESC) AS yield_rank
FROM channel_perf
ORDER BY yield_rank;

-- Q5 (JOIN + Cohort Comparison): First-time vs Repeat borrower repayment behaviour
WITH loan_repay_agg AS (
    SELECT
        loan_id,
        AVG(is_on_time) AS loan_on_time_ratio,
        MAX(is_dpd_30_plus) AS had_dpd_30_plus,
        SUM(amount_paid_kes) AS total_paid_kes,
        SUM(amount_due_kes) AS total_due_kes
    FROM repayments
    GROUP BY loan_id
)
SELECT
    CASE WHEN l.is_repeat_borrower = 1 THEN 'Repeat Borrower (Loan #2+)'
         ELSE 'First-Time Borrower (Loan #1)' END AS borrower_cohort,
    COUNT(l.loan_id) AS total_loans,
    ROUND(AVG(l.principal_kes), 2) AS avg_principal_kes,
    ROUND(100.0 * AVG(l.is_default), 2) AS default_rate_pct,
    ROUND(100.0 * AVG(COALESCE(ra.had_dpd_30_plus, 0)), 2) AS par_30_pct,
    ROUND(100.0 * AVG(COALESCE(ra.loan_on_time_ratio, 1.0)), 2) AS on_time_installment_pct,
    ROUND(100.0 * SUM(COALESCE(ra.total_paid_kes, 0)) / NULLIF(SUM(COALESCE(ra.total_due_kes, 0)), 0), 2) AS collection_efficiency_pct
FROM loans l
LEFT JOIN loan_repay_agg ra ON l.loan_id = ra.loan_id
GROUP BY l.is_repeat_borrower
ORDER BY l.is_repeat_borrower ASC;

-- Q6 (Regional KYC Gap): Verified vs Unverified KYC default rates across 5 regions
SELECT
    c.region,
    CASE WHEN c.kyc_verified = 1 THEN 'Verified KYC' ELSE 'Unverified KYC' END AS kyc_status,
    COUNT(l.loan_id) AS total_loans,
    ROUND(SUM(l.principal_kes), 2) AS total_principal_kes,
    ROUND(100.0 * AVG(l.is_default), 2) AS default_rate_pct
FROM loans l
INNER JOIN customers c ON l.customer_key = c.customer_key
GROUP BY c.region, c.kyc_verified
ORDER BY c.region ASC, c.kyc_verified DESC;
