# KopaFlow Digital Finance — Credit Risk & Channel Portfolio Analytics (Track B Capstone)

**Repository:** `plp-capstone-b-elijah-agoiwelim` | **Author:** Elijah Agoiwelim (`agoiwelimelijah@gmail.com`) · Group Partner: Owen Sichere | **Window:** Jan 2025 – Sep 2026 (`2026-09-30`)

## 1. Business Problem
- **Stakeholder:** Head of Credit & Portfolio Growth, KopaFlow Digital Finance (Kenya).
- **Problem:** Disbursements grew 22× to **KES 202.66M** across **4,800 loans**, but **17.90% default** (**23.52% PAR 30+**) compresses net portfolio yield to **4.69%**. Leadership needs segment-level clarity on where losses originate and how to protect yield in Q4 2026–2027.
- **Analytical Questions:** (1) Worst Product × Risk Tier cells; (2) Region × Channel × Product segments with $\ge 35$ loans & $>15\%$ default; (3) Monthly growth & default trend; (4) Channel ranking by KYC & net yield; (5) Repeat vs. first-time cohort & income significance.

## 2. Key Findings
- **Channel Divergence:** **Mobile App** delivers **+7.15% net yield** (11.97% default, 98.73% KYC) and **Agent Network** delivers **+5.57%** (14.07% default), while **USSD** loses money at **-1.17% net yield** (-KES 605K margin, 28.72% default, 73.81% KYC; $\chi^2 = 189.85, p < 0.001$).
- **Product × Risk Hotspots:** **Emergency Personal Tier C** defaults at **36.92%** (PAR 30+ **49.23%**) vs. **Asset Finance Tier A (5.63%)** and **Working Capital Tier A (6.34%)**.
- **KYC & Repeat Effects:** Unverified KYC borrowers default at **30.36%–36.11%** across all 5 regions vs. **14.00%–17.99%** verified. Repeat borrowers default less (**15.25%** vs. **20.54%**, $p = 1.73\times 10^{-6}$), and performing borrowers earn more (**KES 42,814** vs. **KES 38,403**, Welch $t = 7.24$).

## 3. Tools
Python (`pandas`, `numpy`, `scipy`, `matplotlib`, `seaborn`, `openpyxl`) · SQLite · Jupyter · Looker Studio

## 4. Repository Structure
```text
plp-capstone-b-elijah-agoiwelim/
├── README.md
├── requirements.txt
├── data/          README.md, generate_data.py
├── src/           cleaning.py
├── notebooks/     01_cleaning.ipynb, 02_eda.ipynb, 03_analysis.ipynb
├── sql/           queries.sql
└── reports/       executive_summary.md, executive_summary.pdf, visual_report.pdf,
                   dashboard.png, slides.pdf, stakeholder_summary.xlsx
```

## 5. How to Run
```bash
git clone https://github.com/agoiwelimelijah-cell/plp-capstone-b-elijah-agoiwelim.git
cd plp-capstone-b-elijah-agoiwelim
pip install -r requirements.txt
python data/generate_data.py
jupyter notebook notebooks/01_cleaning.ipynb
```

## 6. Dashboard
- **Live Looker Studio Dashboard:** [KopaFlow Portfolio Dashboard (Looker Studio)](https://datastudio.google.com/reporting/dcc53805-67fc-4459-bc1a-1d502b6251cc)
- **Visual Exports:** [`reports/dashboard.png`](reports/dashboard.png), [`reports/visual_report.pdf`](reports/visual_report.pdf), [`reports/stakeholder_summary.xlsx`](reports/stakeholder_summary.xlsx)

## 7. Author
Elijah Agoiwelim (`agoiwelimelijah@gmail.com`) · Group Partner: Owen Sichere (`owenjuniour@gmail.com`) · PLP Data Analytics Track B Capstone (Assignment 6A)
