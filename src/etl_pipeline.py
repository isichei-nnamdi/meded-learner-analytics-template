r"""
YOUR TASK 2: ETL pipeline (Extract -> Transform in Python -> Load to warehouse)

Sources (data/raw/)                      Warehouse (warehouse/northbridge.duckdb, schema etl)
  sis_learners.csv            ----\        dim_learner            (pseudonymised)
  lms_assessment_results.csv  -----\       dim_assessment
  osce_station_results.json   ------>----> fact_assessment_attempt
  course_evaluations.csv      -----/       fact_osce_station
  assessment_catalogue.csv    ----/        fact_course_evaluation + bridge_evaluation_theme
  accreditation_targets.csv  ---/          ref_accreditation_target, dq_rejects, dq_osce_reconciliation

The plumbing (extract, load, run log) is done for you. Your job is every function marked TODO.
Rules you must implement are in docs/source_data_guide.md, docs/faculty_criteria_memo.md and
docs/data_governance.md. Write each rule so you can defend it in an interview.

Run from the project root:
    python src/etl_pipeline.py
"""

import hashlib
import json
import os
import re
from datetime import datetime
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
WAREHOUSE = Path(os.getenv("WAREHOUSE_PATH", ROOT / "warehouse" / "northbridge.duckdb"))
CROSSWALK = WAREHOUSE.parent / "restricted_crosswalk.duckdb"
SCHEMA_SQL = ROOT / "sql" / "schema_star.sql"

try:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
except ImportError:
    pass

SALT = os.getenv("PSEUDONYM_SALT", "")

# Qualitative coding frame: theme -> keywords. Two themes are started for you.
# TODO: read a sample of comments in course_evaluations.csv and add the other themes you find.
THEMES = {
    "feedback": ["feedback", "marks", "waited"],
    "workload": ["workload", "too much content", "reading load", "overwhelming"],
}

rejects: list[dict] = []


def reject(source: str, reason: str, frame: pd.DataFrame) -> None:
    """Send bad rows to the quarantine list with a reason, instead of silently dropping them."""
    for rec in frame.to_dict("records"):
        rejects.append({"source": source, "reason": reason, "record": json.dumps(rec, default=str)})


# ---------------------------------------------------------------------- helpers
def normalise_learner_id(x) -> str | None:
    """Return the canonical SIS form 'NB-YYYY-NNNN', or None if x cannot be read as a learner ID.
    TODO: look at the different ways the LMS writes the same ID. A regular expression helps."""
    raise NotImplementedError


def parse_mixed_dates(s: pd.Series) -> pd.Series:
    """Parse a column that mixes several date formats.
    TODO: list every format you find in 'Date Submitted'. Why is '05/03/2024' dangerous?"""
    raise NotImplementedError


def academic_year(d: pd.Series) -> pd.Series:
    """'2024-25' style academic year. The academic year starts on 1 August."""
    start = np.where(d.dt.month >= 8, d.dt.year, d.dt.year - 1)
    return pd.Series([f"{y}-{str(y + 1)[-2:]}" for y in start], index=d.index)


def pseudonymise(learner_id: str) -> str:
    """Salted SHA-256, first 16 hex characters. Why salted? (interview question!)"""
    return hashlib.sha256((SALT + learner_id).encode()).hexdigest()[:16]


# ---------------------------------------------------------------------- extract
def extract() -> dict:
    with open(RAW / "osce_station_results.json", encoding="utf-8") as f:
        osce = json.load(f)
    return {
        "sis": pd.read_csv(RAW / "sis_learners.csv", dtype=str, keep_default_na=False),
        "lms": pd.read_csv(RAW / "lms_assessment_results.csv", dtype=str, keep_default_na=False),
        "evals": pd.read_csv(RAW / "course_evaluations.csv", dtype=str, keep_default_na=False),
        "catalogue": pd.read_csv(RAW / "assessment_catalogue.csv"),
        "targets": pd.read_csv(RAW / "accreditation_targets.csv"),
        "osce": osce,
    }


# ---------------------------------------------------------------------- transform
def transform_learners(sis: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (dim_learner, crosswalk).
    TODO:
      - canonical learner_id; standardise campus to Main | North | Rural
      - indigenous_identity = 'Indigenous' ONLY if self-identified AND consented, else 'Not available'
      - age_band_at_entry from date_of_birth at 1 September of the cohort year:
        'Under 23' (<=22), '23-25', '26-30', 'Over 30'   (then drop date_of_birth!)
      - learner_key = 1..n ordered by learner_id; learner_pid = pseudonymise(learner_id)
      - status_date as a date (blank -> missing)
      - crosswalk: learner_key, learner_pid, learner_id, first_name, last_name, email
      - dim_learner columns: learner_key, learner_pid, cohort_year, campus, admission_route,
        indigenous_identity, age_band_at_entry, enrolment_status, status_date
    """
    raise NotImplementedError


def transform_assessments(cat: pd.DataFrame) -> pd.DataFrame:
    """dim_assessment: the catalogue plus assessment_key = 1..n ordered by program_year, assessment_id."""
    dim = cat.sort_values(["program_year", "assessment_id"]).reset_index(drop=True)
    dim.insert(0, "assessment_key", np.arange(1, len(dim) + 1))
    return dim


def transform_lms(lms: pd.DataFrame, crosswalk: pd.DataFrame, dim_assess: pd.DataFrame,
                  dim_learner: pd.DataFrame) -> pd.DataFrame:
    """fact_assessment_attempt: one row per learner x assessment x attempt.
    TODO, in this order, calling reject(...) with a clear reason for every row you remove:
      1. exact duplicate rows
      2. learner IDs you cannot read, and learners not in the SIS
      3. assessments not in the catalogue; dates you cannot parse
      4. 'EXC' = excused (keep the row, score and passed are missing); blank/'N/A' = missing score (reject)
      5. legacy scores stored as fractions (look at Max Score!) -> convert to percent; flag migrated_score
      6. scores outside 0-100
      7. any assessment dated after the learner's withdrawal date
      8. the same learner/assessment/attempt twice after cleaning IDs
      passed = score_pct >= pass_mark (missing when excused)
    Output columns: learner_key, assessment_key, attempt, academic_year, assessed_on, score_pct,
                    is_excused, passed, migrated_score
    """
    raise NotImplementedError


def transform_osce(osce: dict, crosswalk: pd.DataFrame, dim_assess: pd.DataFrame) -> pd.DataFrame:
    """fact_osce_station: flatten exams -> stations -> results (one row per learner x sitting x station).
    checklist_pct = checklist_score / checklist_max * 100, rounded to 1 decimal.
    Output columns: learner_key, assessment_key, attempt, exam_date, station_no, station_title,
                    competency, examiner_id, checklist_pct, global_rating
    TODO"""
    raise NotImplementedError


def reconcile_osce(fact_attempt: pd.DataFrame, fact_osce: pd.DataFrame, tol: float = 1.0) -> pd.DataFrame:
    """Cross-system check: the LMS OSCE score should equal the mean station checklist % from the OSCE
    platform. Return the rows that differ by more than tol points (do NOT drop them: report them).
    Columns: learner_key, assessment_key, attempt, lms_score_pct, osce_platform_pct, difference
    TODO"""
    raise NotImplementedError


def transform_evaluations(ev: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (fact_course_evaluation, bridge_evaluation_theme).
    TODO:
      - Likert answers arrive as words AND digits; map both to 1-5, 'N/A' -> missing
      - rename q5_learning_environment_culturally_safe -> q5_culturally_safe
      - blank comment -> missing
      - bridge: one row per (response_id, theme) for each THEMES keyword found in the comment
    """
    raise NotImplementedError


# ---------------------------------------------------------------------- load (done for you)
def load(tables: dict, crosswalk: pd.DataFrame, schema: str = "etl") -> None:
    WAREHOUSE.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(WAREHOUSE))
    con.execute(f"DROP SCHEMA IF EXISTS {schema} CASCADE")
    con.execute(SCHEMA_SQL.read_text(encoding="utf-8").replace("{schema}", schema))
    for name in ["dim_learner", "dim_assessment", "fact_assessment_attempt", "fact_osce_station",
                 "fact_course_evaluation", "bridge_evaluation_theme", "ref_accreditation_target", "dq_rejects"]:
        df = tables[name]
        con.register("df_view", df)
        cols = ", ".join(df.columns)
        con.execute(f"INSERT INTO {schema}.{name} ({cols}) SELECT {cols} FROM df_view")
        con.unregister("df_view")
    con.register("rec", tables["dq_osce_reconciliation"])
    con.execute(f"CREATE OR REPLACE TABLE {schema}.dq_osce_reconciliation AS SELECT * FROM rec")
    con.execute("""CREATE TABLE IF NOT EXISTS main.etl_run_log (
                     run_at TIMESTAMP, target_schema VARCHAR, table_name VARCHAR, row_count BIGINT)""")
    now = datetime.now()
    for name, df in tables.items():
        con.execute("INSERT INTO main.etl_run_log VALUES (?, ?, ?, ?)", [now, schema, name, len(df)])
    con.close()

    xw = duckdb.connect(str(CROSSWALK))     # restricted: separate file, separate permissions
    xw.register("xw_df", crosswalk)
    xw.execute("CREATE OR REPLACE TABLE learner_crosswalk AS SELECT * FROM xw_df")
    xw.close()


def main() -> None:
    if not SALT:
        raise SystemExit("PSEUDONYM_SALT is not set. Copy .env.example to .env and set a long random value.")
    rejects.clear()
    src = extract()
    dim_learner, crosswalk = transform_learners(src["sis"])
    dim_assess = transform_assessments(src["catalogue"])
    fact_attempt = transform_lms(src["lms"], crosswalk, dim_assess, dim_learner)
    fact_osce = transform_osce(src["osce"], crosswalk, dim_assess)
    recon = reconcile_osce(fact_attempt, fact_osce)
    fact_eval, bridge = transform_evaluations(src["evals"])
    tables = {
        "dim_learner": dim_learner, "dim_assessment": dim_assess, "fact_assessment_attempt": fact_attempt,
        "fact_osce_station": fact_osce, "fact_course_evaluation": fact_eval, "bridge_evaluation_theme": bridge,
        "ref_accreditation_target": src["targets"],
        "dq_rejects": pd.DataFrame(rejects, columns=["source", "reason", "record"]),
        "dq_osce_reconciliation": recon,
    }
    load(tables, crosswalk)
    for k, v in tables.items():
        print(f"  {k:<26}{len(v):>6}")
    print(tables["dq_rejects"].groupby(["source", "reason"]).size().to_string())


if __name__ == "__main__":
    main()
