"""Load the CSVs into SQLite, run every sql/*.sql file and write the result to results/sql/<name>.csv."""
import sqlite3
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
TABLES = ["aggregated_transaction", "aggregated_user", "aggregated_merchant",
          "map_transaction", "map_user", "map_merchant", "top_transaction", "top_user", "top_merchant"]


def connect() -> sqlite3.Connection:
    con = sqlite3.connect(":memory:")
    for name in TABLES:
        pd.read_csv(ROOT / "data" / f"{name}.csv").to_sql(name, con, index=False)
    return con


def run_all(out_dir: Path = ROOT / "results" / "sql") -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    con = connect()
    results = {}
    for f in sorted((ROOT / "sql").glob("*.sql")):
        df = pd.read_sql_query(f.read_text(), con)
        df.to_csv(out_dir / f"{f.stem}.csv", index=False)
        results[f.stem] = df
        print(f"{f.name}: {len(df)} rows")
    return results


if __name__ == "__main__":
    run_all()
    sys.exit(0)
