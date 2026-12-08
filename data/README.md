# Data Documentation, Lineage & Ethics Statement (Phase 2 — Prepare)

## 1. Data Source, Licence & Grain
- **Source:** Synthetic deterministic generator `data/generate_data.py` (`SEED = 42`, cutoff `AS_OF_DATE = 2026-09-30`), creating `data/raw/*.csv` which `src/cleaning.py` / `notebooks/01_cleaning.ipynb` clean and load into `data/capstone.db`.
- **Licence:** CC0 1.0 Universal (Public Domain Dedication — synthetic educational portfolio dataset).
- **Date Accessed:** `2026-12-07`.

| Table | Raw Rows | Clean Rows | Grain | Key Fields |
| :--- | :---: | :---: | :--- | :--- |
| `customers` | 2,448 | 2,400 | Pseudonymised borrower (`customer_key`) | `customer_key`, `region`, `age_band`, `signup_date`, `preferred_channel`, `monthly_income_kes`, `kyc_verified`, `risk_tier` |
| `loans` | 4,887 | 4,800 | Disbursed loan (`loan_id`) | `loan_id`, `customer_key`, `disbursement_date`, `disbursement_month`, `product_type`, `channel`, `principal_kes`, `interest_rate`, `origination_fee_kes`, `term_months`, `loan_sequence`, `is_repeat_borrower`, `loan_status`, `is_default` |
| `repayments` | 16,223 | 16,128 | Scheduled installment (`repayment_id`) | `repayment_id`, `loan_id`, `installment_number`, `due_date`, `payment_date`, `amount_due_kes`, `amount_paid_kes`, `late_fee_kes`, `days_past_due`, `is_dpd_30_plus`, `is_on_time` |

## 2. Ethics & Privacy Statement (Section 3.23)
1. **Sensitive Fields Identified:** Direct PII (`full_name`, `national_id`, `phone_number`, `email`, raw `customer_id`), high-precision quasi-identifiers (`date_of_birth`, `gps_lat`, `gps_lon`), and sensitive bureau attributes (`credit_score_raw`).
2. **Removals & Pseudonymisation (`src/cleaning.py`):** Raw `customer_id` is replaced with salted SHA-256 `customer_key` (`PS-<12-hex>`); all direct PII, GPS coordinates, and `credit_score_raw` are dropped; `date_of_birth` is generalised to `age_band` (`18-24` to `55+`) and macro `region`.
3. **Why Outputs Cannot Re-Identify Individuals:** Published reports (`executive_summary.pdf`, `visual_report.pdf`, `slides.pdf`, `stakeholder_summary.xlsx`, `dashboard.png`) contain only group-level aggregates ($k \ge 15$; SQL Q2 enforces `HAVING COUNT >= 35`). No row-level PII leaves the raw layer.
