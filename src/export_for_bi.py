"""
Export the reporting marts to CSV for Power BI, Tableau or Looker Studio (Task 8).

Run from the project root, after the ELT pipeline has built the marts:
    python src/export_for_bi.py

Writes reports/bi_exports/<mart>.csv. These files hold pseudonymised and suppressed data only.
"""

from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "bi_exports"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(ROOT / "warehouse" / "northbridge.duckdb"), read_only=True)
    # learner_year_progress is learner-level (advising) data: it stays in the warehouse, not in BI files.
    marts = [r[0] for r in con.execute(
        "SELECT table_name FROM information_schema.tables WHERE table_schema = 'mart' "
        "AND table_name <> 'learner_year_progress' ORDER BY 1").fetchall()]
    if not marts:
        raise SystemExit("No tables in schema mart. Build the marts first (python src/elt_pipeline.py).")
    for name in marts:
        path = OUT / f"{name}.csv"
        con.execute(f"COPY mart.{name} TO '{path.as_posix()}' (HEADER, DELIMITER ',')")
        print(f"  mart.{name:<28} -> {path.relative_to(ROOT)}")
    con.close()


if __name__ == "__main__":
    main()
