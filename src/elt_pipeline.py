"""
ELT pipeline runner (done for you). Write the SQL it runs: TASK 3 (Extract -> Load raw -> Transform with SQL inside the warehouse)

Runs the SQL files in sql/elt in order against warehouse/northbridge.duckdb:
    01_load_raw.sql            land the files unchanged in schema raw
    02_staging.sql             clean and type them with SQL views in schema stg
    schema_star.sql + 03_core  build the star schema in schema elt
    04_reconcile_etl_vs_elt    compare with the Python ETL output (schema etl), if it exists
    ../marts/05_marts.sql      reporting marts in schema mart (built from elt)

Run from the project root (run the ETL first if you want the reconciliation):
    python src/elt_pipeline.py
"""

import os
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
SQL = ROOT / "sql"
WAREHOUSE = Path(os.getenv("WAREHOUSE_PATH", ROOT / "warehouse" / "northbridge.duckdb"))

try:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
except ImportError:
    pass


def run_sql(con, path: Path, **params) -> None:
    text = path.read_text(encoding="utf-8")
    for k, v in params.items():
        text = text.replace("{" + k + "}", v)
    print(f"  running {path.relative_to(SQL)}")
    con.execute(text).fetchall()   # fetch so DuckDB closes the result before the next statement


def main() -> None:
    salt = os.getenv("PSEUDONYM_SALT", "")
    if not salt:
        raise SystemExit("PSEUDONYM_SALT is not set. Copy .env.example to .env and set a long random value.")
    WAREHOUSE.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(WAREHOUSE))
    con.execute("SET VARIABLE pseudonym_salt = ?", [salt])

    print("ELT")
    run_sql(con, SQL / "elt" / "01_load_raw.sql", raw_dir=(ROOT / "data" / "raw").as_posix())
    run_sql(con, SQL / "elt" / "02_staging.sql")
    con.execute("DROP SCHEMA IF EXISTS elt CASCADE")
    run_sql(con, SQL / "schema_star.sql", schema="elt")
    run_sql(con, SQL / "elt" / "03_core.sql")

    has_etl = con.execute("SELECT count(*) FROM information_schema.schemata WHERE schema_name = 'etl'").fetchone()[0]
    if has_etl:
        run_sql(con, SQL / "elt" / "04_reconcile_etl_vs_elt.sql")
        print("\nReconciliation, Python ETL vs SQL ELT:")
        print(con.sql("SELECT * FROM main.reconciliation_etl_vs_elt").df().to_string(index=False))
    else:
        print("\n(schema etl not found: run the ETL first to reconcile the two pipelines)")

    marts = SQL / "marts" / "05_marts.sql"
    if marts.exists():
        run_sql(con, marts, core="elt")
        print("\nAccreditation scorecard:")
        print(con.sql("SELECT * FROM mart.accreditation_scorecard").df().to_string(index=False))
    con.close()


if __name__ == "__main__":
    main()
