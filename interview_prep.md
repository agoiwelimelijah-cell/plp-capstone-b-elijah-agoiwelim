# Interview Preparation — Elijah Welim

## Part 1: Five Core Technical Questions

### 1. How do you audit and clean a messy dataset with missing values, duplicates, and outliers before running analysis?
*Topic: Data Cleaning (Python / pandas)*

I start with a structured profiling pass (`df.info()`, `df.isna().mean()`, `df.duplicated().sum()`, and `.describe()`) so I never drop data blindly. For duplicates, I verify whether repeated keys represent true duplicate exports (`drop_duplicates(subset=["id"], keep="first")`) or legitimate repeat events (e.g., multiple transactions by one user). For missing values, I classify why data is missing: numeric metrics skewed by extremes get median imputation or an explicit missing flag, while critical identifiers with unrecoverable nulls are quarantined and logged. For outliers, I use domain bounds plus IQR/z-score inspection to separate data-entry errors (e.g., negative transaction fees) from genuine high-value customers, documenting every transformation in a reproducible script.

---

### 2. Explain the difference between WHERE and HAVING, and when you would use a LEFT JOIN instead of an INNER JOIN.
*Topic: SQL Querying & Aggregation*

`WHERE` filters individual rows before grouping takes place, whereas `HAVING` filters aggregated groups after `GROUP BY` has run (for example, `WHERE status = "completed"` filters raw transactions first, while `HAVING COUNT(*) >= 5` keeps only customers with at least 5 completed transactions). I use `INNER JOIN` when I only want records that match in both tables, and `LEFT JOIN` when I must preserve every row from the primary table even if no match exists in the secondary table—such as keeping all registered users in a retention table even if they have zero transactions (`COUNT(t.id) = 0`), preventing survivorship bias.

---

### 3. How do you choose the right chart type during Exploratory Data Analysis and when presenting to stakeholders?
*Topic: Exploratory Data Analysis & Visualisation*

I match the chart strictly to the question being asked: sorted horizontal bar charts for ranking categories or drop-off stages, line charts for continuous trends over time, histograms/boxplots during EDA to inspect skewness and outliers, and scatter plots to examine relationships between two continuous metrics. I avoid pie charts with more than 3–4 slices or dual-axis clutter. For stakeholder visuals, I keep one core takeaway in the title, add direct data labels on key bars, and highlight the focal category in a single accent color while keeping comparison bars neutral.

---

### 4. Suppose you find a strong correlation in your dataset. How do you verify it is reliable before recommending a business change?
*Topic: Statistical Thinking & Validation*

Correlation alone never proves causation. First, I check for data leakage, duplicate rows, or confounding variables (such as seasonality, regional mix, or Simpson’s Paradox where an aggregate trend reverses inside subgroups). Second, I verify sample size and check whether outliers are artificially inflating Pearson’s r (comparing Pearson vs Spearman rank correlation). Third, I segment the metric across cohorts and time windows to confirm consistency. Finally, when recommending an operational or product change, I frame the observational insight as a testable hypothesis and propose an A/B test or controlled pilot with clear success and guardrail metrics.

---

### 5. How do you explain technical analytical findings to a non-technical manager who only cares about business impact?
*Topic: Stakeholder Communication*

I invert the technical order and lead with the decision and quantified impact rather than the code. I structure my summary in four concise beats: (1) Business Question, (2) Headline Finding with exact scope and units (e.g., "38% of onboarding drop-offs happen at KYC upload across 12,000 sessions"), (3) Supporting Visual with annotated callouts, and (4) Concrete Next Action plus expected upside and caveats. I keep SQL queries and notebook details in an appendix so executives get clarity in 60 seconds while technical reviewers can still inspect every assumption.

---

## Part 2: Two STAR-Method Behavioural Stories

### Story 1: Systematic Root-Cause Analysis Reducing Repeat Faults by 40%
*Competency: Analytical Problem-Solving & Process Improvement*

- **Situation:** At TELUS International as a Maintenance Support Technician covering diagnostics, QA, and documentation, recurring operational system faults were causing repeated escalations and unplanned stoppages across weekly SLA queues.
- **Task:** I needed to move beyond one-off ticket fixes, uncover the hidden failure patterns driving repeat faults, and bring weekly issue resolution reliably within tight SLA targets.
- **Action:** I audited historical diagnostic logs and usage reports in our digital management system, categorized recurring fault codes by root cause rather than symptom, cross-checked manufacturer specs and SOP edge cases, and standardized a pre-handoff diagnostic verification checklist for the team.
- **Result:** Repeat errors dropped by 40%, unplanned operational stoppages fell by ~60%, and resolution downtime improved by ~20% while resolving 8–12 weekly operational issues with zero lost-time safety incidents.

---

### Story 2: Resolving Guideline Ambiguity & Ensuring 100% Data Traceability
*Competency: Attention to Detail, Ambiguity & Cross-Team Communication*

- **Situation:** During high-volume QA and documentation reviews, edge-case operational records frequently fell outside standard written SOP rules, creating a risk of inconsistent classification and downstream reporting errors.
- **Task:** Ensure every batch met strict acceptance criteria and full audit traceability without guessing on ambiguous cases or missing tight response deadlines.
- **Action:** Instead of making ad-hoc assumptions, I logged every edge case with supporting evidence, escalated uncovered scenarios to supervisors with proposed rubric clarifications, and maintained structured diagnostic records so cross-functional teams could trace every decision.
- **Result:** Maintained consistent batch quality compliance across handoffs, eliminated guesswork-driven rework, and established clear documentation standards that transferred directly into my Python and SQL data-cleaning workflows at PLP Academy.
