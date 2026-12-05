"""
TASK 5 (done for you; your part is the stored procedure): hybrid integration — publish the local ("on-premises") warehouse to the cloud.

Copies the pseudonymised star schema (schema elt) and the reporting marts (schema mart) from
warehouse/northbridge.duckdb into a BigQuery dataset, then creates and calls a stored procedure
in BigQuery (sql/bigquery/sp_refresh_pass_rates.sql, which you write).

The restricted crosswalk (names, emails, real learner IDs) is NEVER uploaded.

Sign-in is the same as Phase 8: gcloud auth application-default login (no key files).
Settings in .env: GCP_PROJECT_ID (required), BQ_DATASET (default northbridge_analytics), BQ_LOCATION (default US)

Run from the project root, after the ETL, ELT and marts:
    pip install -r requirements-cloud.txt
    python src/load_to_bigquery.py
"""

import os
from pathlib import Path

import duckdb
from google.cloud import bigquery

ROOT = Path(__file__).resolve().parents[1]
SQL = ROOT / "sql" / "bigquery"

try:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
except ImportError:
    pass

TABLES = {  # duckdb table -> BigQuery table name
    "elt.dim_learner": "dim_learner",
    "elt.dim_assessment": "dim_assessment",
    "elt.fact_assessment_attempt": "fact_assessment_attempt",
    "elt.fact_osce_station": "fact_osce_station",
    "elt.fact_course_evaluation": "fact_course_evaluation",
    "elt.bridge_evaluation_theme": "bridge_evaluation_theme",
    "elt.ref_accreditation_target": "ref_accreditation_target",
    "mart.accreditation_scorecard": "mart_accreditation_scorecard",
    "mart.course_evaluation_summary": "mart_course_evaluation_summary",
    "mart.osce_campus_comparison": "mart_osce_campus_comparison",
    "mart.examiner_calibration": "mart_examiner_calibration",
    "mart.comment_themes": "mart_comment_themes",
    "mart.equity_first_attempt_pass": "mart_equity_first_attempt_pass",
    "mart.learner_year_progress": "mart_learner_year_progress",
}


def main() -> None:
    project = os.environ["GCP_PROJECT_ID"]
    dataset = os.getenv("BQ_DATASET", "northbridge_analytics")
    client = bigquery.Client(project=project)
    ds = bigquery.Dataset(f"{project}.{dataset}")
    ds.location = os.getenv("BQ_LOCATION", "US")
    client.create_dataset(ds, exists_ok=True)

    con = duckdb.connect(str(ROOT / "warehouse" / "northbridge.duckdb"), read_only=True)
    for src, dst in TABLES.items():
        df = con.sql(f"SELECT * FROM {src}").df()
        job = client.load_table_from_dataframe(
            df, f"{project}.{dataset}.{dst}",
            job_config=bigquery.LoadJobConfig(write_disposition="WRITE_TRUNCATE"))
        job.result()
        print(f"  {src:<34} -> {dataset}.{dst:<32} {len(df):>6} rows")
    con.close()

    # Create the stored procedure, then call it
    sp = (SQL / "sp_refresh_pass_rates.sql").read_text(encoding="utf-8")
    sp = sp.replace("PROJECT_ID", project).replace("DATASET", dataset)
    client.query(sp).result()
    rows = client.query(f"CALL `{project}.{dataset}.sp_refresh_pass_rates`(0.85)").result()
    print("\nAssessments below the 85% first-attempt target (from the BigQuery stored procedure):")
    for r in rows:
        print(f"  {r.academic_year}  {r.assessment_id:<16} {r.first_attempt_pass_rate:.3f}")


if __name__ == "__main__":
    main()
