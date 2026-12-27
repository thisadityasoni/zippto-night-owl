from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "raw"
QUERIES = ROOT / "queries"
OUTPUT = ROOT / "outputs"


def main() -> None:
    connection = sqlite3.connect(":memory:")
    connection.executescript((QUERIES / "00_setup.sql").read_text(encoding="utf-8"))

    pd.read_csv(DATA / "orders.csv").to_sql(
        "orders", connection, if_exists="replace", index=False
    )
    pd.read_csv(DATA / "cost_rider_by_hour.csv").to_sql(
        "rider_cost", connection, if_exists="replace", index=False
    )
    pd.read_csv(DATA / "stores.csv").to_sql(
        "stores", connection, if_exists="replace", index=False
    )
    pd.read_csv(DATA / "experiment_assignment.csv").to_sql(
        "experiment_assignment", connection, if_exists="replace", index=False
    )

    # Views in 00_setup.sql must be created after source tables exist.
    connection.executescript((QUERIES / "00_setup.sql").read_text(encoding="utf-8"))

    answers = {}
    for number in range(1, 13):
        sql = (QUERIES / f"q{number:02d}.sql").read_text(encoding="utf-8")
        frame = pd.read_sql_query(sql, connection)
        answers[f"Q{number}"] = frame.to_dict("records")

    (OUTPUT / "sql_answers.json").write_text(
        json.dumps(answers, indent=2, default=str) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(answers, indent=2, default=str))


if __name__ == "__main__":
    main()
