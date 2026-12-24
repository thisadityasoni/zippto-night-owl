"""Second step: build the cleaned delivered-orders table.

Step 1 (analysis/prepare.py) labelled every raw row. This step applies the
filtering rule from docs/questions.md:

- drop test orders
- drop duplicate order_id rows (keeping the first copy)
- keep DELIVERED orders only

Refunds are separate negative rows linked by order_id; they are not part of
the delivered-orders base and are kept on the labelled frame for the refund
question. This step also answers Q1, Q10 and Q11.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from analysis.prepare import label_orders, load_orders

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "outputs"


def clean_delivered_orders(labeled: pd.DataFrame) -> pd.DataFrame:
    """Return the cleaned delivered-orders base, one row per order_id."""
    is_test = labeled["is_test"].fillna(False)
    keep = (
        ~is_test
        & ~labeled["is_duplicate_row"]
        & labeled["status"].eq("DELIVERED")
    )
    clean = labeled.loc[keep].copy()
    clean = clean.sort_values("created_at_ist").reset_index(drop=True)
    return clean


def summary(labeled: pd.DataFrame, clean: pd.DataFrame) -> dict:
    is_test = labeled["is_test"].fillna(False)
    delivered_raw = labeled["status"].eq("DELIVERED")
    return {
        "answers": {
            "Q1_delivered_orders_cleaned": int(len(clean)),
            "Q10_duplicate_rows_removed": int(labeled["is_duplicate_row"].sum()),
            "Q11_raw_rows_stamped_utc": int(labeled["stamped_utc"].sum()),
        },
        "row_accounting": {
            "raw_rows": int(len(labeled)),
            "raw_delivered_rows": int(delivered_raw.sum()),
            "dropped_test_delivered_rows": int((is_test & delivered_raw).sum()),
            "dropped_duplicate_delivered_rows": int(
                (~is_test & labeled["is_duplicate_row"] & delivered_raw).sum()
            ),
            "cleaned_delivered_rows": int(len(clean)),
            "cleaned_other_status_rows_retained_separately": int(
                (~is_test & ~labeled["is_duplicate_row"] & ~delivered_raw).sum()
            ),
        },
        "checks": {
            "order_id_unique": bool(clean["order_id"].is_unique),
            "city_unmapped_rows": int(clean["city_unmapped"].sum()),
            "null_timestamp_rows": int(clean["created_at_ist"].isna().sum()),
            "min_created_at_ist": clean["created_at_ist"].min().isoformat(),
            "max_created_at_ist": clean["created_at_ist"].max().isoformat(),
            "weeks_covered": int(clean["created_at_ist"].dt.tz_localize(None).dt.to_period("W").nunique()),
            "since_launch_rows": int(clean["since_launch"].sum()),
            "night_rows": int(clean["is_night"].sum()),
        },
    }


def write_summary(report: dict, path: Path | None = None) -> Path:
    path = path or OUTPUT / "step2_clean.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return path


def main() -> None:
    labeled = label_orders(load_orders())
    clean = clean_delivered_orders(labeled)
    report = summary(labeled, clean)
    path = write_summary(report)
    print(json.dumps(report, indent=2))
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
