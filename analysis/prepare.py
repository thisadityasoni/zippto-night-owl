"""First step: load the raw orders and label them.

This does not drop rows and does not answer the 12 business questions.
It only makes the mess explicit so the next step can filter with a rule:

- timestamps converted to IST (rows ending in Z are UTC; naive timestamps are IST)
- city spellings folded onto Bengaluru, Mumbai, Gurugram, Hyderabad
- test rows flagged
- refund rows keep their own id with an "-R" suffix; parent_order_id strips it
- a repeated order_id is a duplicate; the later row is flagged
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from analysis.definitions import CITY_CANONICAL, IST, LAUNCH_AT_IST, NIGHT_HOURS, UTC

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "raw"
OUTPUT = ROOT / "outputs"


def load_orders(path: Path | None = None) -> pd.DataFrame:
    path = path or DATA / "orders.csv"
    orders = pd.read_csv(
        path,
        dtype={
            "order_id": "string",
            "customer_id": "string",
            "store_id": "string",
            "rider_id": "string",
            "city": "string",
            "created_at": "string",
            "source_system": "string",
            "status": "string",
            "promo_code": "string",
        },
    )
    orders["is_test"] = orders["is_test"].astype("boolean")
    return orders


def label_orders(orders: pd.DataFrame) -> pd.DataFrame:
    """Return a copy with cleaning labels. Every raw row is kept."""
    labeled = orders.copy()
    labeled["city_raw"] = labeled["city"]
    labeled["stamped_utc"] = labeled["created_at"].str.endswith("Z", na=False)

    created = pd.Series(pd.NaT, index=labeled.index, dtype="datetime64[ns, UTC]")
    utc_rows = labeled["stamped_utc"]
    created.loc[utc_rows] = pd.to_datetime(labeled.loc[utc_rows, "created_at"], utc=True)
    # App rows have no timezone. questions.md treats those as IST.
    created.loc[~utc_rows] = (
        pd.to_datetime(labeled.loc[~utc_rows, "created_at"], utc=False)
        .dt.tz_localize(IST)
        .dt.tz_convert(UTC)
    )
    labeled["created_at_ist"] = created.dt.tz_convert(IST)
    labeled["hour_ist"] = labeled["created_at_ist"].dt.hour
    labeled["is_night"] = labeled["hour_ist"].isin(NIGHT_HOURS)
    labeled["since_launch"] = labeled["created_at_ist"] >= LAUNCH_AT_IST

    city_key = labeled["city"].str.strip().str.lower()
    labeled["city"] = city_key.map(CITY_CANONICAL).astype("string")
    labeled["city_unmapped"] = labeled["city"].isna()

    labeled["is_refund"] = labeled["status"].eq("REFUNDED")
    labeled["parent_order_id"] = labeled["order_id"].str.removesuffix("-R")
    # The later copy of a repeated order_id is the duplicate. Refunds are not
    # duplicates of the original order; they carry a distinct "...-R" id.
    labeled["is_duplicate_row"] = labeled.groupby("order_id").cumcount() > 0
    return labeled


def profile(labeled: pd.DataFrame) -> dict:
    """Counts a reviewer can check before any row is dropped."""
    return {
        "raw_rows": int(len(labeled)),
        "rows_stamped_utc": int(labeled["stamped_utc"].sum()),
        "rows_naive_timestamp": int((~labeled["stamped_utc"]).sum()),
        "test_rows": int(labeled["is_test"].fillna(False).sum()),
        "status_counts": {
            str(status): int(count)
            for status, count in labeled["status"].value_counts().items()
        },
        "city_raw_counts": {
            str(city): int(count)
            for city, count in labeled["city_raw"].value_counts().items()
        },
        "unmapped_city_rows": int(labeled["city_unmapped"].sum()),
        "duplicate_rows_flagged": int(labeled["is_duplicate_row"].sum()),
        "refund_rows": int(labeled["is_refund"].sum()),
        "refund_rows_with_parent_present": int(
            (
                labeled["is_refund"]
                & labeled["parent_order_id"].isin(
                    set(labeled.loc[~labeled["is_refund"], "order_id"])
                )
            ).sum()
        ),
    }


def write_profile(report: dict, path: Path | None = None) -> Path:
    path = path or OUTPUT / "step1_profile.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return path


def main() -> None:
    labeled = label_orders(load_orders())
    report = profile(labeled)
    path = write_profile(report)
    print(json.dumps(report, indent=2))
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
