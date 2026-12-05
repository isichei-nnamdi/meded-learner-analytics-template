# Technical interview preparation

Use this after (or while) you build the project. For each question, answer **out loud**, in under two minutes, using an example from this project. The notes under each question are the points a strong answer covers; they are not a script.

> **Spoiler warning:** section 1 and parts of section 5 quote the project's findings. Do Tasks 0 to 9 first if you want to discover them yourself. Then come back and check that your numbers match.

---

## 1. Your 60-second project story

Practise until you can say it without notes:

> "I built a learner-outcomes warehouse for a (simulated) medical school from four systems: the student information system, the LMS gradebook, an OSCE platform's JSON export and an anonymous evaluation survey. I built it twice, as a Python ETL and as a SQL ELT inside DuckDB, and reconciled them row for row, which caught bugs in both. Along the way I quarantined 44 bad records with reasons, rescaled 145 legacy scores from a system migration, and found 5 OSCE marks that disagreed between systems. I pseudonymised learners with a salted hash, kept the re-identification crosswalk separate, and applied small-cell suppression and consent rules for Indigenous learners. The analysis showed a 5-point OSCE gap at one campus that persisted after controlling for written-exam performance, one examiner rating almost a full point below peers at the same stations, and a feedback-timeliness problem in one course confirmed by both the survey scores and the comments. I presented it as an accreditation scorecard, a dashboard and a one-page brief."

Then be ready to go one level deeper on **any** sentence of that story.

---

## 2. Data engineering: ETL, ELT, warehousing

**What is the difference between ETL and ELT? When would you use each?**
- ETL transforms *before* loading, in Python or a tool. It suits complex logic, sensitive data that should be cleaned or removed before it lands, and small-to-medium volumes.
- ELT lands raw data first and transforms with SQL inside the warehouse. It suits cloud warehouses (BigQuery, Snowflake): raw data stays available for re-processing, the rules are visible in SQL, and it scales with the warehouse.
- In this project: ETL kept identifiers out of the warehouse entirely. ELT kept a raw copy, so I could re-run new rules without re-extracting. Trade-off: ELT puts raw personal data in the warehouse, so it needs access controls on the `raw` schema.

**Explain a star schema. Why not one big table?**
- Facts hold measurements at a declared **grain** (one row per learner × assessment × attempt). Dimensions describe them (learner, assessment).
- Benefits: no duplicated descriptive data, simple joins for BI tools, consistent definitions.
- **Surrogate keys** protect the warehouse from changes in source IDs and let you join on small integers.
- A **bridge table** resolves many-to-many relationships (one comment, several themes).

**How would you handle a learner changing campus?** (slowly changing dimensions)
- Type 1 overwrites the value (history is lost). Type 2 adds a new row with `valid_from`, `valid_to` and `is_current` columns, so results stay attributed to the campus at the time of the assessment. For accreditation comparability, **Type 2** is right.

**How do you make a pipeline safe to re-run?** (idempotency)
- Full refresh (`CREATE OR REPLACE` / `WRITE_TRUNCATE`), or `MERGE` on a business key for incremental loads.
- Keep a run log (row counts per table per run), which this project does in `etl_run_log`.

**What is a stored procedure, and when would you use one?**
- Saved SQL logic with parameters that runs inside the database. Good for repeatable refreshes and logic shared by many tools. In BigQuery it is `CREATE PROCEDURE ... BEGIN ... END` plus `CALL`.
- Weakness: harder to version-control and test than code in a repository, unless the procedure's source is kept in Git (as here).

**How would you integrate on-premises and cloud data?**
- Extract from the on-premises database, pseudonymise and minimise, then load to cloud storage or the warehouse over an authenticated, encrypted connection.
- Use identity-based credentials (no key files), least-privilege roles, and keep identifiable data on-premises.
- In this project: DuckDB is the on-premises warehouse, `load_to_bigquery.py` publishes only pseudonymised tables, and the crosswalk never leaves.

---

## 3. Data quality and validation

**A new dataset arrives. Walk me through what you do.**
1. Profile it: row counts, data types, nulls, distinct values, ranges and duplicates.
2. Check each field against its business rules (scores between 0 and 100; dates within the term; IDs exist in the master list).
3. Check consistency **across** systems: here, LMS OSCE scores against the OSCE platform.
4. Quarantine bad rows with a reason rather than deleting them silently, tell the data owner, and track the problem to resolution.

**Give an example of a data migration issue you found.** The Fall 2022 scores were stored as fractions (0.617) with a blank maximum score. They would have looked like a mass failure. The rule: if the max score is blank and the score is between 0 and 1, multiply by 100, and flag the row `migrated_score` so it can be audited.

**How did you know your pipeline was right?** Two independent implementations (Python and SQL) reconciled on counts, sums and pass counts. Expected-value checks, primary-key and foreign-key constraints, and a cross-system reconciliation added further protection.

**`EXC` vs a missing score: why treat them differently?** Excused means an approved absence: keep the row and exclude it from pass-rate denominators. A missing score is a data error: quarantine it and ask the LMS team. Treating excused as a fail would understate pass rates and could unfairly flag a learner.

---

## 4. SQL (expect live coding)

Master these; every one is in `sql/analysis/interview_drills.sql`:
- `GROUP BY` / `HAVING`, and conditional aggregation (`SUM(CASE WHEN ...)`, `FILTER`)
- `JOIN` types; anti-joins (`LEFT JOIN ... WHERE right.key IS NULL`, `NOT EXISTS`). Why `NOT IN` with NULLs returns nothing.
- Window functions: `ROW_NUMBER` / `RANK` / `DENSE_RANK`, `LAG` / `LEAD`, running totals, `PARTITION BY`
- CTEs vs subqueries; de-duplication with `ROW_NUMBER() ... = 1`
- Pivoting; percentiles (`PERCENTILE_CONT`)
- NULL behaviour: `COUNT(*)` vs `COUNT(col)`, `AVG` ignores NULLs, `NULL = NULL` is not true, `COALESCE`

**Talk while you type:** state the grain of the result first ("one row per assessment per year"), then the filters, then the edge cases.

---

## 5. Statistics and research methods

**How did you decide whether the campus OSCE gap was real?**
- One-way ANOVA across three campuses, then Tukey HSD to find *which* pairs differ (it controls the error rate across multiple comparisons).
- Report the **effect size** (eta-squared; the mean difference in points), not just p.
- Then regression with MCQ score as a **covariate**. The gap stayed at about 5 points, so it is not explained by weaker learners. It points to the teaching or delivery at that site. That is a confounding argument, and interviewers love it.

**Why a Mann-Whitney test and not a t-test for Likert items?** Likert responses are **ordinal**: the distance between "Agree" and "Strongly agree" is not known to be equal. Use rank-based tests, medians, or "% agree". (Many people do average Likert items; say you know the trade-off.)

**The lowest pass rate was below target but p = 0.24. What do you tell the committee?** "Below target, but with 125 learners it is not distinguishable from 85%. We'll monitor it and run an item analysis." Not significant does **not** mean "no problem": it means not enough evidence yet.

**Did the MED201 curriculum change work?** Scores rose by about 4 points (d ≈ 0.4, p < 0.001). But it is a **before/after comparison of different cohorts**, not an experiment, so other explanations remain: exam difficulty, staffing, cohort differences. Next steps: compare item difficulty, check whether other courses also rose (as a control), and consider an interrupted time series.

**What are p-values, confidence intervals and effect sizes, in plain language?**
- p-value: how surprising this difference would be if there were truly none.
- CI: a range of plausible values for the true difference.
- Effect size: how big the difference is, which is what decision-makers need.

**Outliers: how did you find examiner outliers, and why was it fair?** z-scores of each examiner's mean, using the standard error, plus a Kruskal-Wallis test across examiners. The fairness check was comparing each examiner with others **at the same station**, which rules out "they examine the hard stations" (data request D).

**Qualitative analysis: how did you analyse free-text comments?** A coding frame (themes plus keywords) agreed with the evaluation team, applied consistently. Then a person read a sample of comments to check the coding, counted themes per course, and **triangulated** them with the Likert scores. Limitations: keyword coding misses sarcasm and negation, so treat it as a first pass. Mention thematic analysis (Braun & Clarke) as the manual gold standard.

---

## 6. Visualisation and communication

- **"Design a dashboard for the Program Committee."** Start from the decisions they make. Put the scorecard first, then drill-down pages. Titles state the finding. Show targets as reference lines and denominators in tooltips.
- **"Explain a statistical result to a non-specialist."** Practise this aloud: *"North campus learners score about 5 points lower on clinical exams, even when they do just as well on written exams. That's too big to be chance, so we think it's about how clinical skills are taught or examined there."*
- **"A chart you would never use?"** A 3-D pie; a bar chart whose axis doesn't start at zero; dual axes that imply a false relationship. In this project, MED201 pass rates hid a real improvement that mean scores showed: choose the measure that answers the question.

---

## 7. Privacy, ethics and Indigenous data governance

- **Pseudonymisation vs anonymisation:** pseudonymised data can be re-linked with the key (here, the crosswalk), so it is still personal data. Anonymised data cannot be re-linked, and true anonymisation is hard because of combinations of attributes.
- **Why a salt?** Learner IDs are predictable, so an unsalted hash can be reversed by hashing every possible ID.
- **Small-cell suppression:** do not report groups with n < 10, and watch for disclosure by subtraction.
- **Indigenous data sovereignty:** the CARE principles and OCAP®. Indigenous identity is used only with consent, analyses are reviewed with the Indigenous Health Stewardship team before release, and findings are framed in a strengths-based way. Be ready to explain why a "deficit" framing causes harm.
- **Privacy law:** know that public bodies are covered by provincial or state privacy law (in British Columbia, FIPPA), and that health information has extra protections. Know the principles: collect the minimum, use data only for its stated purpose, keep it secure, and keep it only as long as needed.

---

## 8. Behavioural questions (STAR: Situation, Task, Action, Result)

Prepare one story for each, from this project or your own work:
1. You found a discrepancy between two systems. *(The OSCE reconciliation: you reported it to both owners rather than "fixing" it yourself.)*
2. A request you declined or reshaped. *(Data request B.)*
3. Competing deadlines. *(Data request C: renegotiate, communicate, deliver a minimum viable scorecard.)*
4. Explaining something technical to a non-technical audience. *(The executive brief.)*
5. A time your analysis was challenged. *(Data request D: you tested the objection with data.)*
6. A mistake you caught in your own work. *(An ETL-vs-ELT mismatch you debugged.)*

---

## 9. Domain vocabulary to be comfortable with

**OSCE** (Objective Structured Clinical Examination) · **WBA / EPA** (workplace-based assessment; entrustable professional activity) · **competency-based medical education** · **CanMEDS roles** (Medical Expert, Communicator, Collaborator, Leader, Health Advocate, Scholar, Professional) · **remediation** · **progress test** · **standard setting** (Angoff, borderline regression) · **item analysis** (difficulty, discrimination) · **examiner calibration** (hawks and doves) · **CQI** (continuous quality improvement) · **program evaluation** (logic models, the Kirkpatrick levels) · **accreditation** (in Canada, CACMS).

You do not need to be an expert; you need to show you understand why the office measures what it measures.

---

## 10. Questions to ask the panel

- What are the main data systems the office works with, and how integrated are they today?
- Which decisions will this role's reports support in the first six months?
- How does the office work with the Indigenous Health Stewardship team on data requests?
- What does the accreditation reporting cycle look like, and when are the busiest periods?
- Which tools does the team use (Power BI, SQL Server, cloud), and is there a data warehouse yet?
