from pathlib import Path
import json

import pandas as pd
import plotly.express as px
import streamlit as st


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "raw"
IST = "Asia/Kolkata"
LAUNCH = pd.Timestamp("2026-09-28", tz=IST)
NIGHT_HOURS = set(range(0, 4))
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


@st.cache_data
def load_data():
    orders = pd.read_csv(DATA / "orders.csv")

    stamped_utc = orders["created_at"].str.endswith("Z", na=False)
    created = pd.Series(pd.NaT, index=orders.index, dtype="datetime64[ns, UTC]")
    created.loc[stamped_utc] = pd.to_datetime(
        orders.loc[stamped_utc, "created_at"], utc=True
    )
    created.loc[~stamped_utc] = pd.to_datetime(
        orders.loc[~stamped_utc, "created_at"], utc=False
    ).dt.tz_localize(IST).dt.tz_convert("UTC")
    orders["created_at_ist"] = created.dt.tz_convert(IST)
    orders["city"] = (
        orders["city"].str.strip().str.lower().map(CITY_CANONICAL).fillna("Unmapped")
    )
    orders["is_night"] = orders["created_at_ist"].dt.hour.isin(NIGHT_HOURS)
    orders["is_test"] = orders["is_test"].fillna(False).astype(bool)
    orders["is_refund"] = orders["status"].eq("REFUNDED")
    orders["parent_order_id"] = orders["order_id"].str.removesuffix("-R")
    orders["is_duplicate_row"] = orders.groupby("order_id").cumcount() > 0

    with open(DATA / "cost_sheet.json", encoding="utf-8") as file:
        costs = json.load(file)
    rider_costs = pd.read_csv(DATA / "cost_rider_by_hour.csv")

    return orders, costs, rider_costs


def cleaned_delivered(orders):
    return orders.loc[
        ~orders["is_test"]
        & ~orders["is_duplicate_row"]
        & orders["status"].eq("DELIVERED")
    ].copy()


st.set_page_config(
    page_title="Zippto Night Owl",
    page_icon="🦉",
    layout="wide",
)

st.title("Zippto Night Owl")
st.caption("Operational and commercial dashboard · timestamps normalized to IST")

orders, costs, rider_costs = load_data()
delivered = cleaned_delivered(orders)

cities = sorted(delivered["city"].dropna().unique())
date_min = delivered["created_at_ist"].dt.tz_localize(None).min().date()
date_max = delivered["created_at_ist"].dt.tz_localize(None).max().date()

with st.sidebar:
    st.header("Filters")
    selected_cities = st.multiselect("City", cities, default=cities)
    date_range = st.date_input(
        "Order date",
        value=(date_min, date_max),
        min_value=date_min,
        max_value=date_max,
    )
    period = st.radio("Period", ["All time", "Since launch"], index=1)
    day_type = st.segmented_control(
        "Day type",
        options=["All", "Night", "Day"],
        default="All",
    )
    st.divider()
    st.caption(
        "Night = 00:00–03:59 IST. Launch = 28 Sep 2026 00:00 IST."
    )

if len(date_range) != 2:
    st.stop()

start, end = date_range
filtered = delivered[
    delivered["city"].isin(selected_cities)
    & delivered["created_at_ist"].dt.tz_localize(None).dt.date.between(start, end)
].copy()

if period == "Since launch":
    filtered = filtered[filtered["created_at_ist"] >= LAUNCH]
if day_type == "Night":
    filtered = filtered[filtered["is_night"]]
elif day_type == "Day":
    filtered = filtered[~filtered["is_night"]]

refunds = orders[
    orders["is_refund"]
    & ~orders["is_test"]
    & orders["city"].isin(selected_cities)
    & orders["created_at_ist"].dt.tz_localize(None).dt.date.between(start, end)
].copy()
if period == "Since launch":
    refunds = refunds[refunds["created_at_ist"] >= LAUNCH]
if day_type == "Night":
    refunds = refunds[refunds["is_night"]]
elif day_type == "Day":
    refunds = refunds[~refunds["is_night"]]

gross_gmv = filtered["gmv"].sum()
refund_gmv = refunds["gmv"].sum()
net_gmv = gross_gmv + refund_gmv
night_share = (
    100 * filtered["is_night"].sum() / len(filtered) if len(filtered) else 0
)
on_time = (
    100
    * (
        filtered["delivered_minutes"].le(filtered["promised_minutes"]).fillna(False)
    ).sum()
    / filtered["delivered_minutes"].notna().sum()
    if filtered["delivered_minutes"].notna().any()
    else 0
)

kpi1, kpi2, kpi3, kpi4 = st.columns(4)
kpi1.metric("Clean delivered orders", f"{len(filtered):,.0f}")
kpi2.metric("Gross GMV", f"₹{gross_gmv:,.0f}")
kpi3.metric("Net GMV", f"₹{net_gmv:,.0f}")
kpi4.metric("Night orders", f"{night_share:.1f}%")

kpi5, kpi6, kpi7, kpi8 = st.columns(4)
kpi5.metric("Average order value", f"₹{filtered['gmv'].mean():,.2f}" if len(filtered) else "—")
kpi6.metric("On-time delivered", f"{on_time:.1f}%")
kpi7.metric("Refund GMV", f"₹{refund_gmv:,.0f}")
kpi8.metric("Unique customers", f"{filtered['customer_id'].nunique():,.0f}")

st.divider()
left, right = st.columns(2)

city_gmv = (
    filtered.groupby("city", as_index=False)
    .agg(gmv=("gmv", "sum"), orders=("order_id", "count"))
)
with left:
    st.subheader("GMV by city")
    if city_gmv.empty:
        st.info("No rows match the selected filters.")
    else:
        fig = px.bar(city_gmv, x="city", y="gmv", text_auto=".2s", color="city")
        fig.update_layout(showlegend=False, yaxis_title="Gross GMV (₹)")
        st.plotly_chart(fig, width="stretch")

period_orders = (
    filtered.assign(date=filtered["created_at_ist"].dt.tz_localize(None).dt.date)
    .groupby(["date", "is_night"], as_index=False)
    .agg(orders=("order_id", "count"))
)
period_orders["day_type"] = period_orders["is_night"].map({True: "Night", False: "Day"})
with right:
    st.subheader("Orders over time")
    if period_orders.empty:
        st.info("No rows match the selected filters.")
    else:
        fig = px.line(
            period_orders,
            x="date",
            y="orders",
            color="day_type",
            markers=True,
        )
        st.plotly_chart(fig, width="stretch")

st.subheader("City summary")
summary = (
    filtered.groupby("city", as_index=False)
    .agg(
        delivered_orders=("order_id", "count"),
        gross_gmv=("gmv", "sum"),
        avg_order_value=("gmv", "mean"),
    )
)
if not summary.empty:
    summary["gross_gmv"] = summary["gross_gmv"].round(2)
    summary["avg_order_value"] = summary["avg_order_value"].round(2)
st.dataframe(summary, width="stretch", hide_index=True)

with st.expander("Methodology & data checks"):
    st.markdown(
        """
- Delivered orders are de-duplicated by `order_id`, test rows are excluded, and
  city variants are canonicalized.
- UTC timestamps ending in `Z` are converted to IST; naive app timestamps are
  treated as IST.
- Net GMV = delivered gross GMV plus refund rows (refund GMV is negative).
- The dashboard is a filtering and operational view; final report answers should
  be reconciled against the repository's answer queries.
        """
    )
    st.write(
        {
            "raw_rows": len(orders),
            "clean_delivered_rows": len(delivered),
            "duplicate_rows_removed": int(orders["is_duplicate_row"].sum()),
            "UTC_stamped_rows": int(orders["created_at"].str.endswith("Z", na=False).sum()),
        }
    )
