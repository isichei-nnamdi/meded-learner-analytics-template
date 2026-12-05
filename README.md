# Learner Outcomes & Accreditation Analytics: an ETL + ELT practice project

**Datafied · Advanced Data Analytics · Interview practice project**

You are the new **Data Analyst** in the Assessment, Evaluation & Accreditation Office of **Northbridge School of Medicine**, a *fictional* school. Learner data is spread across four systems that disagree with each other. Faculty want a dashboard, an accreditation scorecard, and answers to questions about fairness, examiners and a curriculum change. Accreditation is coming.

You will:
- build the data warehouse **twice**, once as **ETL** (Python) and once as **ELT** (SQL inside the warehouse), and prove the two agree;
- turn faculty criteria into metric definitions;
- run the statistics;
- handle sensitive data the way a medical school must;
- explain all of it to specialists and non-specialists.

All the data is **synthetic**. Everything runs **free on your laptop** with DuckDB. BigQuery is an optional cloud step.

---

## Getting started: make your own copy

This repository is a **template**. Don't fork it or push to it; make your own copy:

1. Click **Use this template → Create a new repository** (top right of this page).
2. Name it, for example `meded-learner-analytics`, under your own account. Choose **Private** while you work; make it public later if you want it in your portfolio.
3. Clone **your** copy and open it in VS Code:
   ```powershell
   git clone https://github.com/<your-username>/meded-learner-analytics.git
   cd meded-learner-analytics
   ```
4. Follow [Setup](#setup-15-minutes) below. Commit after every task, so your history shows how you worked.

---

## Why this project: skills map to a real Data Analyst JD

The project was designed against a real job description for a Data Analyst in a medical school's Assessment, Evaluation & Accreditation office. Every line of the JD's requirements is practised somewhere:

| The JD asks for | You practise it in |
|---|---|
| Highly proficient in Python | Task 2 ETL, Task 9 statistics |
| Highly proficient in SQL; SQL queries, **stored procedures**, database scripts | Task 3 ELT, Task 4 marts, Task 5 BigQuery procedure, Task 6 drills |
| **Designing databases**; data structures and relationships | Task 1 star schema |
| **Data warehouse** development and **ETL pipeline** implementation | Tasks 1 to 3 |
| Data integration across **on-premises and cloud** | Task 5: local DuckDB warehouse → BigQuery |
| Discrepancies across databases, data entry errors, data migration issues | Tasks 0, 2, 3: ID mismatches, a legacy migration, cross-system reconciliation |
| Implementing **data validation checks** | Tasks 2 and 3: quarantine table, ETL-vs-ELT reconciliation |
| Translating faculty criteria into metrics and data definitions | Task 4: `faculty_criteria_memo.md` → `metric_definitions.md` |
| Statistics: trends, patterns, outliers in learner performance | Task 9: ANOVA, regression, t-tests, examiner outliers |
| **Quantitative and qualitative** analysis | Task 9: Likert analysis plus coding of free-text comments |
| Dashboards and visualisation (Power BI, Tableau, Matplotlib) | Task 8 dashboard, Task 9 Matplotlib figures |
| Healthcare **data privacy**; **Indigenous data sovereignty** | `data_governance.md`: pseudonymisation, suppression, consent, CARE/OCAP® |
| Judgement and discretion when responding to requests; re-prioritising | Task 7 data requests |
| Technical and statistical **report writing**; presenting to non-specialists | Task 9 technical report and executive brief |
| Understanding of learner assessment in higher education | OSCEs, WBAs, remediation, CQI, accreditation throughout |

---

## What you will build

```mermaid
flowchart LR
    subgraph Sources["4 source systems (data/raw)"]
        SIS[SIS learners CSV]
        LMS[LMS gradebook CSV]
        OSCE[OSCE platform JSON]
        EVAL[Course evaluations CSV]
    end
    subgraph ETL["ETL: transform in Python"]
        PY[src/etl_pipeline.py]
    end
    subgraph WH["DuckDB warehouse (on-premises)"]
        RAW[(raw)] --> STG[(stg views)] --> ELTS[(elt star schema)]
        ETLS[(etl star schema)]
        ELTS --> MART[(mart)]
        ETLS <-. reconcile .-> ELTS
    end
    Sources --> PY --> ETLS
    Sources -- "ELT: load unchanged" --> RAW
    MART --> BI[Dashboard]
    MART --> RPT[Reports]
    ELTS --> BQ[(BigQuery, cloud)]
    MART --> BQ
```

---

## Project layout

```
data/raw/                  six source files (synthetic). Do not edit
docs/                      the brief: data guide, faculty memo, governance rules, requests, dashboard brief
sql/schema_star.sql        Task 1: your warehouse design
sql/elt/01_load_raw.sql    given: lands raw files unchanged
sql/elt/02_staging.sql     Task 3: cleaning rules in SQL
sql/elt/03_core.sql        Task 3: staging -> star schema
sql/elt/04_reconcile_...   given: proves your ETL and ELT agree
sql/marts/05_marts.sql     Task 4: reporting marts
sql/analysis/              Task 6: SQL interview drills
sql/bigquery/              Task 5: a BigQuery stored procedure
src/etl_pipeline.py        Task 2: the Python ETL (plumbing given, transforms are yours)
src/elt_pipeline.py        given: runs the SQL files in order
src/load_to_bigquery.py    given: publishes the warehouse to BigQuery
src/export_for_bi.py       given: exports marts to CSV for Power BI / Tableau / Looker Studio
reports/                   your outputs: figures, reports, replies
INTERVIEW_PREP.md          questions you should be able to answer after this project
```

---

## Setup (15 minutes)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1            # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
Copy-Item .env.example .env           # macOS/Linux: cp .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"
```

Paste the printed value after `PSEUDONYM_SALT=` in `.env`. To look at the warehouse while you work, install the **DuckDB** VS Code extension or the DuckDB CLI, or run queries from Python:

```powershell
python -c "import duckdb; duckdb.connect('warehouse/northbridge.duckdb').sql('SHOW ALL TABLES').show()"
```

> **Red underlines in `.sql` files?** If VS Code's SQL Server extension is installed, it checks every `.sql` file as T-SQL. The project's `.vscode/settings.json` turns that off. The SQL here is DuckDB (and GoogleSQL for BigQuery).

---

## The tasks

Work in order. Each task ends with a **Done when** check. Commit to Git after each one.

### Task 0: Profile the data before writing any pipeline (2 hours)
Open each file in `data/raw/` with pandas or DuckDB and read `docs/source_data_guide.md`. Write **`reports/data_quality_log.md`**: every problem you find, how many rows it affects, how you will handle it, and which data owner you would tell.
**Done when:** you have found at least 10 distinct issues across the files. Hints: IDs, dates, score scales, duplicates, categories, Likert formats, cross-file disagreements.

### Task 1: Design the warehouse (2 hours)
Complete **`sql/schema_star.sql`**: types, primary keys, `NOT NULL`, `UNIQUE` and foreign keys. Draw the ER diagram (a Mermaid `erDiagram` in `docs/warehouse_design.md` is fine) and write 5 to 10 lines on your design choices.
**Done when:** you can explain the grain of each fact table, why surrogate keys are used, why the evaluation fact has no learner key, and why the theme table is a bridge.

### Task 2: ETL in Python (1 day)
Complete the `TODO` functions in **`src/etl_pipeline.py`**, then run `python src/etl_pipeline.py`.
**Done when** your output matches:

| Table | Rows |
|---|---|
| dim_learner | 564 |
| dim_assessment | 14 |
| fact_assessment_attempt | 3,825 |
| fact_osce_station | 3,496 |
| fact_course_evaluation | 1,345 |
| bridge_evaluation_theme | 630 *(only once your coding frame matches the reference; close is fine)* |
| dq_rejects | 44 |
| dq_osce_reconciliation | 5 |

Within the fact table, 145 rows are rescaled legacy scores, 9 are excused, and 279 are retakes.

### Task 3: ELT in SQL (1 day)
Write **`sql/elt/02_staging.sql`** and **`sql/elt/03_core.sql`**, then run `python src/elt_pipeline.py`. Raw files are landed unchanged in schema `raw`, then cleaned **inside the warehouse**.
**Done when:** every row of the reconciliation printout says `MATCH`. If one says `MISMATCH`, one of your two pipelines has a bug: find it. This is exactly what you will do at work after a data migration.

### Task 4: Metric definitions and marts (half a day)
Read **`docs/faculty_criteria_memo.md`**. Write **`docs/metric_definitions.md`** (template in `docs/report_templates.md`), *then* build the eight marts in **`sql/marts/05_marts.sql`**. Rerun `python src/elt_pipeline.py`.
**Done when:** the scorecard prints. For 2024-25 you should see one target met (evaluation response rate) and five not met. Both pass-rate targets miss on the same single assessment, and attrition misses by a hair. Ask yourself which of the five are real problems and which are borderline.

### Task 5: Hybrid cloud integration (optional, 2 hours, needs a Google account)
Same sign-in as Phase 8 (`gcloud auth application-default login`). Set `GCP_PROJECT_ID` in `.env`, then:
```powershell
pip install -r requirements-cloud.txt
python src/load_to_bigquery.py
```
Before running it, write the stored procedure in **`sql/bigquery/sp_refresh_pass_rates.sql`**: the DuckDB-to-BigQuery translation is the exercise.
**Done when:** the procedure returns the assessments below target from BigQuery. Then look in the BigQuery console and confirm that **no names, emails or real IDs** are there.

### Task 6: SQL drills (ongoing, 30 minutes a day)
**`sql/analysis/interview_drills.sql`** has 14 questions with window functions, anti-joins, pivots and NULL traps. Time yourself at 10 minutes each and explain your answer out loud.

### Task 7: Data requests (2 hours)
Answer the four requests in **`docs/data_requests.md`** in `reports/data_request_replies.md`.

### Task 8: Dashboard (1 day)
Follow **`docs/dashboard_brief.md`**. Use Power BI if you can (the JD names it). Run `python src/export_for_bi.py` for the data.

### Task 9: Statistics and reports (1 day)
Answer each question in the faculty memo with the right test, and write the **technical report** and the **one-page executive brief** (`docs/report_templates.md`). At minimum:
1. Is the OSCE gap between campuses real? Is it explained by written-exam performance? (ANOVA, post-hoc test, regression with a covariate)
2. Did the 2024 curriculum change improve MED201? What can't you conclude? (Welch t-test, effect size)
3. Is the lowest pass rate significantly below target? (binomial test, and what "not significant" means here)
4. How strongly do MCQ and OSCE scores relate? (correlation)
5. Which examiners are outliers, and is that fair to them? (Kruskal-Wallis, z-scores, within-station comparison)
6. Do the evaluation numbers and the comments tell the same story? (Mann-Whitney on Likert data, theme counts)
7. Equity monitoring with suppression applied

Save figures to `reports/figures/` with Matplotlib.

---

## Suggested 7-day plan before a technical interview

| Day | Do | Interview payoff |
|---|---|---|
| 1 | Task 0 and Task 1 | "Walk me through how you'd assess a new dataset" / database design questions |
| 2 | Task 2 | Python and ETL questions |
| 3 | Task 3 | SQL, ELT, reconciliation, "how do you validate data?" |
| 4 | Task 4 and Task 7 | Metric definitions, stakeholder judgement, behavioural questions |
| 5 | Task 9 statistics | Research methods and statistics questions |
| 6 | Task 8 and the executive brief | Visualisation, presenting to non-specialists |
| 7 | `INTERVIEW_PREP.md`, SQL drills, mock interview | Everything, out loud |

Skip Task 5 if you are short of time, but read `src/load_to_bigquery.py` so you can talk about on-premises-to-cloud integration.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `PSEUDONYM_SALT is not set` | Create `.env` from `.env.example` and set the salt |
| `NotImplementedError` | That function is still a TODO |
| `NOT NULL constraint failed` | A rule left a missing value; check how empty CSV cells arrive (in SQL they are `NULL`, not `''`) |
| `Constraint Error: duplicate key` | Your fact rows break the grain; look for duplicates after ID cleaning |
| `Cannot mix aggregates with non-aggregated columns` | Replace `GROUP BY ALL` with an explicit column list |
| `IO Error: Could not set lock on file` | The warehouse is open elsewhere (DuckDB CLI, VS Code extension); close it |
| Reconciliation says `MISMATCH` | Compare the two schemas row by row: `SELECT ... FROM etl.x EXCEPT SELECT ... FROM elt.x` |
| Broke a file in `data/raw/` | Restore it from the original download; never edit raw data, fix it in the pipeline |
