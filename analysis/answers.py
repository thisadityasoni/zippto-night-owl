from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from analysis.prepare import label_orders, load_orders
from analysis.clean import clean_delivered_orders


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "raw"
OUTPUT = ROOT / "outputs"

CITY_CANONICAL = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad",
}


def canonical_city(series: pd.Series) -> pd.Series:
    return series.str.strip().str.lower().map(CITY_CANONICAL).astype("string")


def main() -> None:
    labeled = label_orders(load_orders())
    delivered = clean_delivered_orders(labeled)
    delivered["city"] = canonical_city(delivered["city_raw"])

    since_launch = delivered[delivered["since_launch"]].copy()
    refunds = labeled[
        labeled["is_refund"]
        & ~labeled["is_test"].fillna(False)
        & labeled["since_launch"]
    ].copy()
    refunds["city"] = canonical_city(refunds["city_raw"])

    rider_costs = pd.read_csv(DATA / "cost_rider_by_hour.csv").set_index("hour")[
        "rider_cost_per_order"
    ]
    hour = delivered["created_at_ist"].dt.hour
    delivered["rider_cost"] = hour.map(rider_costs)

    with open(DATA / "cost_sheet.json", encoding="utf-8") as file:
        costs = json.load(file)

    margin_rate = costs["gross_margin_on_goods"]
    packaging_cost = costs["packaging_cost_per_order"]
    night_store_cost = costs["night_store_cost_per_store_per_night_inr"]

    # Refund GMV is stored as negative in the source. Net GMV is therefore
    # delivered GMV plus refund GMV.
    net_gmv_by_city = (
        since_launch.groupby("city", as_index=False)["gmv"].sum()
        .rename(columns={"gmv": "delivered_gmv"})
    )
    refund_gmv_by_city = (
        refunds.groupby("city", as_index=False)["gmv"].sum()
        .rename(columns={"gmv": "refund_gmv"})
    )
    net_gmv_by_city = net_gmv_by_city.merge(
        refund_gmv_by_city, on="city", how="left"
    ).fillna({"refund_gmv": 0})
    net_gmv_by_city["net_gmv"] = (
        net_gmv_by_city["delivered_gmv"] + net_gmv_by_city["refund_gmv"]
    )
    net_gmv_by_city["rank"] = net_gmv_by_city["net_gmv"].rank(
        method="min", ascending=False
    ).astype(int)
    net_gmv_by_city = net_gmv_by_city.sort_values("rank")

    night_share = (
        since_launch["is_night"].mean() * 100 if len(since_launch) else 0
    )

    aov = since_launch.groupby("is_night")["gmv"].mean()
    on_time = since_launch.assign(
        on_time=since_launch["delivered_minutes"].le(
            since_launch["promised_minutes"]
        ).fillna(False)
    ).groupby("is_night")["on_time"].mean() * 100

    launch_date = since_launch["created_at_ist"].dt.tz_localize(None).dt.normalize().min()
    end_date = since_launch["created_at_ist"].dt.tz_localize(None).dt.normalize().max()
    nights = pd.date_range(launch_date, end_date, freq="D")
    stores = pd.read_csv(DATA / "stores.csv")
    night_stores = stores[stores["night_enabled"].fillna(False)].copy()
    store_nights = len(nights) * len(night_stores)

    since_launch["rider_cost"] = since_launch["created_at_ist"].dt.hour.map(
        rider_costs
    )
    since_launch["net_revenue"] = (
        margin_rate * (since_launch["gmv"] - since_launch["discount"].fillna(0))
        + since_launch["delivery_fee"].fillna(0)
    )
    since_launch["contribution_before_store"] = (
        since_launch["net_revenue"]
        - since_launch["rider_cost"].fillna(0)
        - packaging_cost
    )

    night_orders = since_launch[since_launch["is_night"]]
    night_store_cost_per_order = (
        store_nights * night_store_cost / len(night_orders)
        if len(night_orders)
        else 0
    )
    contribution_by_period = {}
    for label, frame in (
        ("night", night_orders),
        ("day", since_launch[~since_launch["is_night"]]),
    ):
        store_cost_per_order = (
            night_store_cost_per_order if label == "night" else 0
        )
        contribution_by_period[label] = (
            frame["contribution_before_store"].mean() - store_cost_per_order
            if len(frame)
            else None
        )

    city_contribution = []
    for city, frame in night_orders.groupby("city"):
        city_night_stores = night_stores[
            night_stores["city"].str.lower().map(CITY_CANONICAL).eq(city)
        ]
        city_store_nights = len(nights) * len(city_night_stores)
        city_store_cost_per_order = (
            city_store_nights * night_store_cost / len(frame) if len(frame) else 0
        )
        city_contribution.append(
            {
                "city": city,
                "contribution_per_night_order": (
                    frame["contribution_before_store"].mean()
                    - city_store_cost_per_order
                    if len(frame)
                    else None
                ),
            }
        )
    city_contribution_df = pd.DataFrame(city_contribution).sort_values(
        "contribution_per_night_order"
    )

    night_customers = night_orders.groupby("customer_id").size()
    repeat_eligible = len(night_customers)
    night_repeat_rate = (
        night_customers.ge(2).sum() / repeat_eligible * 100
        if repeat_eligible
        else 0
    )

    refund_gmv = refunds.assign(
        period=refunds["is_night"].map({True: "night", False: "day"})
    ).groupby("period")["gmv"].sum()
    delivered_gmv = since_launch.assign(
        period=since_launch["is_night"].map({True: "night", False: "day"})
    ).groupby("period")["gmv"].sum()
    refund_rate = {
        period: (
            abs(refund_gmv.get(period, 0)) / delivered_gmv.get(period, 0) * 100
            if delivered_gmv.get(period, 0)
            else 0
        )
        for period in ("night", "day")
    }

    assignments = pd.read_csv(DATA / "experiment_assignment.csv")
    experiment_night_orders = (
        night_orders.groupby("customer_id").size().rename("night_orders")
    )
    experiment = assignments.merge(
        experiment_night_orders,
        left_on="customer_id",
        right_index=True,
        how="left",
    ).fillna({"night_orders": 0})
    experiment_per_group = (
        experiment.groupby("experiment_group")
        .agg(night_orders=("night_orders", "sum"), assigned_users=("customer_id", "size"))
        .assign(night_orders_per_assigned_user=lambda frame: frame["night_orders"] / frame["assigned_users"])
    )
    free = experiment_per_group.loc[
        "free_delivery", "night_orders_per_assigned_user"
    ]
    control = experiment_per_group.loc["control", "night_orders_per_assigned_user"]
    lift = (free / control - 1) * 100 if control else 0

    answers = [
        ("Q1", "Delivered orders after cleaning (all 16 weeks)", len(delivered)),
        ("Q2", "Net GMV by city since launch", net_gmv_by_city.to_dict("records")),
        ("Q3", "Night order share since launch (%)", night_share),
        ("Q4_night", "Average GMV of night orders since launch", aov.get(True)),
        ("Q4_day", "Average GMV of day orders since launch", aov.get(False)),
        ("Q5_night", "On-time % for night orders since launch", on_time.get(True)),
        ("Q5_day", "On-time % for day orders since launch", on_time.get(False)),
        ("Q6_night", "Contribution margin per night order since launch", contribution_by_period["night"]),
        ("Q6_day", "Contribution margin per day order since launch", contribution_by_period["day"]),
        ("Q7", "City with most negative contribution per night order", city_contribution_df.iloc[0].to_dict()),
        ("Q8", "Night repeat rate (%)", night_repeat_rate),
        ("Q9_night", "Refund rate for night orders (%)", refund_rate["night"]),
        ("Q9_day", "Refund rate for day orders (%)", refund_rate["day"]),
        ("Q10", "Duplicate order rows removed", int(labeled["is_duplicate_row"].sum())),
        ("Q11", "Raw rows stamped UTC", int(labeled["stamped_utc"].sum())),
        (
            "Q12",
            "Experiment night orders per assigned user and lift",
            {
                "groups": experiment_per_group.reset_index().to_dict("records"),
                "lift_pct": lift,
            },
        ),
    ]

    def json_value(value):
        if hasattr(value, "item"):
            return value.item()
        if isinstance(value, pd.Timestamp):
            return value.isoformat()
        return value

    normalized = []
    for question, description, value in answers:
        normalized.append(
            {
                "question": question,
                "description": description,
                "value": json_value(value),
            }
        )

    pd.DataFrame(normalized).to_csv(OUTPUT / "answers.csv", index=False)
    (OUTPUT / "answers.json").write_text(
        json.dumps(normalized, indent=2, default=str) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(normalized, indent=2, default=str))


if __name__ == "__main__":
    main()
