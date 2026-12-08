# Executive Summary — KopaFlow Digital Finance Portfolio Audit (Track B)

**Prepared for:** Head of Credit & Portfolio Growth | **Author:** Elijah Agoiwelim & Owen Sichere (`plp-capstone-b-elijah-agoiwelim`)
**Scope:** 4,800 loans (KES 202.66M principal) · 2,400 borrowers · 16,128 installments (Jan 2025 – Sep 2026)

## 1. The Big Idea
KopaFlow's **4.69% net portfolio yield** masks a sharp split: **Mobile App (+7.15% yield)** and **Agent Network (+5.57%)** earn **KES 10.12M** net margin, while **USSD (-1.17% yield, -KES 0.61M)** and **Tier C Emergency Personal loans (36.92% default)** erode capital. Enforcing pre-disbursement KYC and capping Tier C Emergency exposure can recover **KES 3.6M–4.6M** in net margin without slowing prime SME growth.

## 2. Key Analytical Findings
1. **Channel Divergence ($\chi^2 = 189.85, p = 5.95 \times 10^{-42}$):** Mobile App (2,281 loans; 98.73% KYC) delivers **11.97% default** and **+7.15% net yield**; Agent Network (938 loans; 99.25% KYC) delivers **14.07% default** and **+5.57%**; USSD (1,581 loans; 73.81% KYC) suffers **28.72% default** and **-1.17% yield**.
2. **Product × Risk Hotspots:** **Emergency Personal Tier C** defaults at **36.92%** (**49.23% PAR 30+**), vs. **Asset Finance Tier A (5.63%)** and **Working Capital Tier A (6.34%)**. Mombasa (36.31%), Kisumu (36.05%), and Eldoret (33.33%) USSD Emergency loans lead high-risk cells (`HAVING COUNT >= 35 AND default > 15%`).
3. **Unverified KYC Doubles Default:** Across all 5 regions, unverified KYC defaults at **30.36%–36.11%** vs. **14.00%–17.99%** verified.
4. **Repeat Borrowing & Income:** Repeat borrowers default at **15.25%** vs. **20.54%** first-time ($\chi^2 = 22.87, p = 1.73 \times 10^{-6}$). Performing borrowers earn **KES 42,814/mo** vs. **KES 38,403/mo** defaulted (Welch $t = 7.24, p = 4.48 \times 10^{-13}$).

## 3. Quantified Recommendations & Impact
| Priority | Action | Target Segment | Expected Impact |
| :--- | :--- | :--- | :--- |
| **1. Mandatory KYC Gate** | Block instant USSD disbursement until KYC is verified. | Unverified USSD & Loan #1 (450 loans; KES 15.01M) | Cuts segment default ~32.3% → ~16.5%, saving **~KES 1.54M**. |
| **2. Cap Tier C Emergency** | Cap Tier C Emergency tickets at KES 10K; limit USSD Emergency to Tier A/B repeats. | Tier C & USSD Emergency (KES 15.16M+) | Cuts high-risk losses 35%–45% (**+110 to +160 bps** yield). |
| **3. Graduate Repeat Borrowers** | Offer +25% credit step-ups & 100 bps discount on App migration. | 2,400 first-time & Mobile App SMEs | Lifts repeat share 50% → 62%; lifts net yield **4.69% → 6.5%–7.0%**. |

## 4. Limitations
1. Calibrated synthetic dataset (`SEED = 42`); validate thresholds on live ledger data.
2. Uniform 65% Loss Given Default (LGD) assumption excludes recovery fees and cost of capital.
3. Jul–Aug 2026 vintages have shorter seasoning as of `2026-09-30` (right-censoring).
