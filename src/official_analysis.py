
import json
from pathlib import Path

import numpy as np
import pandas as pd


# ============================================================
# ZIPPTO NIGHT OWL - OFFICIAL BUSINESS ANALYSIS
# ============================================================

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
DATA = ROOT / "data" / "processed"
OUTPUT = ROOT / "reports" / "analysis"

OUTPUT.mkdir(parents=True, exist_ok=True)

LAUNCH_DATE = pd.Timestamp("2026-09-28")
NIGHT_HOURS = {0, 1, 2, 3, 4}

# ============================================================
# 1. LOAD DATA
# ============================================================

orders = pd.read_csv(DATA / "orders_clean.csv")
delivered_all = pd.read_csv(DATA / "delivered_orders.csv")
refunds = pd.read_csv(DATA / "refunds.csv")
stores = pd.read_csv(DATA / "stores_clean.csv")
assignments = pd.read_csv(
    DATA / "experiment_assignment_clean.csv"
)

raw_orders = pd.read_csv(RAW / "orders.csv")

with open(RAW / "cost_sheet.json", "r") as f:
    costs = json.load(f)

rider_costs = pd.read_csv(RAW / "cost_rider_by_hour.csv")

# Parse timestamps
for df in [orders, delivered_all, refunds]:
    df["created_at_ist"] = pd.to_datetime(
        df["created_at_ist"]
    )

# ============================================================
# 2. COST ASSUMPTIONS
# ============================================================

GROSS_MARGIN = float(costs["gross_margin_on_goods"])
PACKAGING_COST = float(costs["packaging_cost_per_order"])
NIGHT_STORE_COST = float(
    costs["night_store_cost_per_store_per_night_inr"]
)

rider_cost_map = dict(
    zip(
        rider_costs["hour"].astype(int),
        rider_costs["rider_cost_per_order"].astype(float)
    )
)

# ============================================================
# 3. ORIGINAL ORDERS AND LAUNCH PERIOD
# ============================================================

base = orders[
    orders["status"].isin(["DELIVERED", "CANCELLED"])
].copy()

base["hour"] = base["created_at_ist"].dt.hour
base["order_date"] = base["created_at_ist"].dt.normalize()

base["period"] = np.where(
    base["hour"].isin(NIGHT_HOURS),
    "Night",
    "Day"
)

launch_base = base[
    base["created_at_ist"] >= LAUNCH_DATE
].copy()

delivered = launch_base[
    launch_base["status"] == "DELIVERED"
].copy()

delivered["rider_cost"] = delivered["hour"].map(
    rider_cost_map
)

if delivered["rider_cost"].isna().any():
    raise ValueError("Missing rider cost for one or more hours.")

# ============================================================
# 4. REFUND RECONCILIATION
# ============================================================

original_lookup = launch_base[
    [
        "order_id",
        "created_at_ist",
        "city_clean",
        "store_id",
        "status"
    ]
].copy()

original_lookup = original_lookup.rename(
    columns={
        "order_id": "original_order_key",
        "created_at_ist": "original_created_at",
        "city_clean": "original_city",
        "store_id": "original_store_id",
        "status": "original_status"
    }
)

refunds_linked = refunds.merge(
    original_lookup,
    left_on="original_order_id",
    right_on="original_order_key",
    how="inner",
    validate="one_to_one"
)

refunds_linked = refunds_linked[
    refunds_linked["original_status"] == "DELIVERED"
].copy()

refunds_linked["original_hour"] = (
    refunds_linked["original_created_at"].dt.hour
)

refunds_linked["period"] = np.where(
    refunds_linked["original_hour"].isin(NIGHT_HOURS),
    "Night",
    "Day"
)

# Only refunds whose original order was placed since launch.
# Refund GMV is negative in the source dataset.

# ============================================================
# 5. NIGHT STORE COST - INCLUDING ZERO-ORDER NIGHTS
# ============================================================

night_stores = stores[
    stores["night_enabled"].astype(bool)
].copy()

if launch_base.empty:
    raise ValueError("No orders found after launch date.")

last_order_date = launch_base["created_at_ist"].max().normalize()

calendar_nights = pd.date_range(
    start=LAUNCH_DATE,
    end=last_order_date,
    freq="D"
)

number_of_nights = len(calendar_nights)

# Every night-enabled store incurs the cost every calendar night.
total_night_store_cost = (
    len(night_stores)
    * number_of_nights
    * NIGHT_STORE_COST
)

# City-level store cost, including zero-order store-nights.
city_store_counts = (
    night_stores.groupby("city_clean")["store_id"]
    .nunique()
)

city_store_cost = (
    city_store_counts
    * number_of_nights
    * NIGHT_STORE_COST
)

print("=" * 75)
print("ZIPPTO NIGHT OWL - OFFICIAL ANALYSIS")
print("=" * 75)

print("\nLAUNCH PERIOD")
print("Launch date:", LAUNCH_DATE.date())
print("Last order date:", last_order_date.date())
print("Calendar nights charged:", number_of_nights)
print("Night-enabled stores:", len(night_stores))
print("Total night store cost: ₹{:,.2f}".format(
    total_night_store_cost
))

# ============================================================
# 6. QUESTION 1 - DELIVERED ORDERS ALL 16 WEEKS
# ============================================================

q1_delivered = len(delivered_all)

# ============================================================
# 7. QUESTION 2 - NET GMV BY CITY
# ============================================================

city_gmv = delivered.groupby("city_clean").agg(
    delivered_gmv=("gmv", "sum"),
    delivered_orders=("order_id", "nunique")
)

city_refunds = refunds_linked.groupby(
    "original_city"
)["gmv"].sum()

city_gmv["refund_gmv"] = city_refunds
city_gmv["refund_gmv"] = city_gmv["refund_gmv"].fillna(0)

city_gmv["net_gmv"] = (
    city_gmv["delivered_gmv"] +
    city_gmv["refund_gmv"]
)

city_gmv = city_gmv.sort_values(
    "net_gmv",
    ascending=False
)

city_gmv.to_csv(OUTPUT / "official_net_gmv_by_city.csv")

# ============================================================
# 8. QUESTION 3 - NIGHT ORDER SHARE
# ============================================================

night_delivered = delivered[
    delivered["period"] == "Night"
].copy()

day_delivered = delivered[
    delivered["period"] == "Day"
].copy()

total_delivered_launch = len(delivered)

night_order_share = (
    len(night_delivered) / total_delivered_launch * 100
    if total_delivered_launch else 0
)

# ============================================================
# 9. QUESTION 4 - AVERAGE ORDER VALUE
# ============================================================

aov = delivered.groupby("period")["gmv"].mean()

# ============================================================
# 10. QUESTION 5 - ON-TIME DELIVERY
# ============================================================

delivered["on_time"] = (
    delivered["delivered_minutes"] <=
    delivered["promised_minutes"]
)

on_time = (
    delivered.groupby("period")["on_time"].mean() * 100
)

# ============================================================
# 11. QUESTION 6 - CONTRIBUTION MARGIN
# ============================================================

# Net revenue on delivered orders:
# Gross margin on goods after discounts + delivery fee.

delivered["net_revenue"] = (
    GROSS_MARGIN *
    (delivered["gmv"] - delivered["discount"])
    + delivered["delivery_fee"]
)

# night_delivered was created before net_revenue.
# Add the same calculated revenue to that earlier copy.
night_delivered["net_revenue"] = (
    GROSS_MARGIN *
    (night_delivered["gmv"] - night_delivered["discount"])
    + night_delivered["delivery_fee"]
)

# Refund adjustment:
# Refund GMV is negative. Its gross-margin impact is negative too.
refunds_linked["refund_revenue_adjustment"] = (
    GROSS_MARGIN * refunds_linked["gmv"]
)

refund_adjustments = refunds_linked.groupby(
    "period"
)["refund_revenue_adjustment"].sum()

# Aggregate delivered-order financials by period.
cm = delivered.groupby("period").agg(
    delivered_orders=("order_id", "nunique"),
    net_revenue=("net_revenue", "sum"),
    rider_cost=("rider_cost", "sum")
)

cm["refund_adjustment"] = refund_adjustments
cm["refund_adjustment"] = cm["refund_adjustment"].fillna(0)

cm["packaging_cost"] = (
    cm["delivered_orders"] * PACKAGING_COST
)

# All night-enabled store-night costs are included,
# even if a store had zero delivered orders.
cm["night_store_cost"] = 0.0

if "Night" in cm.index:
    cm.loc["Night", "night_store_cost"] = (
        total_night_store_cost
    )

cm["total_contribution"] = (
    cm["net_revenue"]
    + cm["refund_adjustment"]
    - cm["rider_cost"]
    - cm["packaging_cost"]
    - cm["night_store_cost"]
)

cm["contribution_margin_per_order"] = (
    cm["total_contribution"] /
    cm["delivered_orders"]
)

cm.to_csv(OUTPUT / "official_contribution_margin.csv")

# ============================================================
# 12. QUESTION 7 - CITY WITH WORST NIGHT CM
# ============================================================

city_night = night_delivered.groupby("city_clean").agg(
    night_orders=("order_id", "nunique"),
    net_revenue=("net_revenue", "sum")
)

# Rider and packaging costs by city.
city_night["rider_cost"] = (
    night_delivered.groupby("city_clean")["rider_cost"].sum()
)

city_night["packaging_cost"] = (
    city_night["night_orders"] * PACKAGING_COST
)

# Refund impact by original city.
city_refund_adjustments = (
    refunds_linked[
        refunds_linked["period"] == "Night"
    ].groupby("original_city")[
        "refund_revenue_adjustment"
    ].sum()
)

city_night["refund_adjustment"] = (
    city_refund_adjustments
)

city_night["refund_adjustment"] = (
    city_night["refund_adjustment"].fillna(0)
)

city_night["night_store_cost"] = (
    city_store_cost.reindex(city_night.index).fillna(0)
)

city_night["total_contribution"] = (
    city_night["net_revenue"]
    + city_night["refund_adjustment"]
    - city_night["rider_cost"]
    - city_night["packaging_cost"]
    - city_night["night_store_cost"]
)

city_night["contribution_margin_per_order"] = (
    city_night["total_contribution"] /
    city_night["night_orders"]
)

city_night = city_night.sort_values(
    "contribution_margin_per_order"
)

city_night.to_csv(
    OUTPUT / "official_night_city_contribution.csv"
)

# ============================================================
# 13. QUESTION 8 - NIGHT REPEAT RATE
# ============================================================

night_customer_orders = (
    night_delivered.groupby("customer_id")["order_id"]
    .nunique()
)

customers_with_night_orders = len(night_customer_orders)

repeat_customers = int(
    (night_customer_orders >= 2).sum()
)

night_repeat_rate = (
    repeat_customers / customers_with_night_orders * 100
    if customers_with_night_orders else 0
)

# ============================================================
# 14. QUESTION 9 - REFUNDED GMV AS % OF GMV
# ============================================================

period_gmv = delivered.groupby("period")["gmv"].sum()

period_refund_gmv = (
    refunds_linked.groupby("period")["gmv"].sum()
)

refund_rate = (
    period_refund_gmv.abs() / period_gmv * 100
)

# ============================================================
# 15. QUESTION 10 - DUPLICATE ROWS REMOVED
# ============================================================

summary_file = DATA / "cleaning_summary.json"

with open(summary_file, "r") as f:
    cleaning_summary = json.load(f)

duplicate_rows_removed = cleaning_summary[
    "duplicate_rows_removed"
]

# ============================================================
# 16. QUESTION 11 - RAW UTC-STAMPED ROWS
# ============================================================

raw_timestamps = raw_orders["created_at"].astype("string")

utc_mask = raw_timestamps.str.contains(
    r"Z$",
    case=False,
    na=False
)

utc_rows = int(utc_mask.sum())

# ============================================================
# 17. QUESTION 12 - FREE DELIVERY EXPERIMENT
# ============================================================

assignments["experiment_group"] = (
    assignments["experiment_group"].astype(str)
)

night_orders_per_customer = (
    night_delivered.groupby("customer_id")["order_id"]
    .nunique()
    .rename("night_orders")
)

experiment = assignments.merge(
    night_orders_per_customer,
    left_on="customer_id",
    right_index=True,
    how="left"
)

experiment["night_orders"] = (
    experiment["night_orders"].fillna(0)
)

experiment_summary = experiment.groupby(
    "experiment_group"
).agg(
    assigned_users=("customer_id", "nunique"),
    night_orders=("night_orders", "sum")
)

experiment_summary["orders_per_assigned_user"] = (
    experiment_summary["night_orders"] /
    experiment_summary["assigned_users"]
)

treatment_rate = experiment_summary.loc[
    "free_delivery", "orders_per_assigned_user"
]

control_rate = experiment_summary.loc[
    "control", "orders_per_assigned_user"
]

experiment_lift = (
    (treatment_rate / control_rate - 1) * 100
    if control_rate else np.nan
)

experiment_summary.to_csv(
    OUTPUT / "official_experiment_results.csv"
)

# ============================================================
# 18. PRINT ALL 12 ANSWERS
# ============================================================

print("\n" + "=" * 75)
print("OFFICIAL ANSWERS - 12 BUSINESS QUESTIONS")
print("=" * 75)

print("\nQ1. Delivered orders, all 16 weeks:")
print(f"{q1_delivered:,}")

print("\nQ2. Net GMV by city since launch:")
print(city_gmv.round(2).to_string())

print("\nQ3. Night share of delivered orders since launch:")
print(f"{night_order_share:.2f}%")

print("\nQ4. Average order value since launch:")
print(aov.round(2).to_string())

print("\nQ5. On-time delivery percentage:")
print(on_time.round(2).to_string())

print("\nQ6. Contribution margin per delivered order:")
print(cm[[
    "delivered_orders",
    "net_revenue",
    "refund_adjustment",
    "rider_cost",
    "packaging_cost",
    "night_store_cost",
    "total_contribution",
    "contribution_margin_per_order"
]].round(2).to_string())

print("\nQ7. City with worst night contribution margin:")
print(city_night[[
    "night_orders",
    "night_store_cost",
    "total_contribution",
    "contribution_margin_per_order"
]].round(2).to_string())

if not city_night.empty:
    print(
        "Worst city:",
        city_night.index[0],
        "₹",
        round(
            city_night.iloc[0]["contribution_margin_per_order"],
            2
        ),
        "per night order"
    )

print("\nQ8. Night repeat rate:")
print("Customers with night orders:", customers_with_night_orders)
print("Repeat customers:", repeat_customers)
print(f"Repeat rate: {night_repeat_rate:.2f}%")

print("\nQ9. Refunded GMV as percentage of delivered GMV:")
print(refund_rate.round(2).to_string())

print("\nQ10. Duplicate rows removed:")
print(f"{duplicate_rows_removed:,}")

print("\nQ11. Raw UTC-stamped rows:")
print(f"{utc_rows:,}")

print("\nQ12. Night orders per assigned user:")
print(experiment_summary.round(4).to_string())
print(f"Free-delivery lift: {experiment_lift:.2f}%")

# ============================================================
# 19. SAVE ANSWER TABLE WITH QUERY DESCRIPTIONS
# ============================================================

answers = [
    {
        "question": 1,
        "answer": f"{q1_delivered:,} delivered orders",
        "query": "Count unique delivered order IDs in delivered_orders.csv across all 16 weeks."
    },
    {
        "question": 2,
        "answer": city_gmv["net_gmv"].round(2).to_dict(),
        "query": "Delivered GMV plus linked negative refund GMV by original order city since launch; rank descending."
    },
    {
        "question": 3,
        "answer": f"{night_order_share:.2f}%",
        "query": "Delivered orders placed from 00:00 through 04:59 IST divided by all delivered orders since launch."
    },
    {
        "question": 4,
        "answer": aov.round(2).to_dict(),
        "query": "Mean delivered-order GMV by official day/night period since launch."
    },
    {
        "question": 5,
        "answer": on_time.round(2).to_dict(),
        "query": "Delivered orders with delivered_minutes <= promised_minutes divided by delivered orders, by period."
    },
    {
        "question": 6,
        "answer": cm["contribution_margin_per_order"].round(2).to_dict(),
        "query": "Gross margin on discounted goods plus delivery fees, less refund gross-margin adjustments, rider costs, packaging, and all night-enabled store-night costs; divided by delivered orders."
    },
    {
        "question": 7,
        "answer": city_night.index[0] if not city_night.empty else "No night orders",
        "query": "Calculate night contribution per delivered order by city, including each city's night-enabled store costs; select the lowest."
    },
    {
        "question": 8,
        "answer": f"{night_repeat_rate:.2f}%",
        "query": "Customers with at least two delivered night orders divided by customers with at least one delivered night order since launch."
    },
    {
        "question": 9,
        "answer": refund_rate.round(2).to_dict(),
        "query": "Absolute linked refunded GMV divided by delivered GMV, grouped by original order period."
    },
    {
        "question": 10,
        "answer": duplicate_rows_removed,
        "query": "Read duplicate_rows_removed from the cleaning summary."
    },
    {
        "question": 11,
        "answer": utc_rows,
        "query": "Count raw created_at timestamps ending in Z, indicating UTC timestamps."
    },
    {
        "question": 12,
        "answer": {
            "free_delivery_orders_per_user": round(float(treatment_rate), 4),
            "control_orders_per_user": round(float(control_rate), 4),
            "lift_pct": round(float(experiment_lift), 2)
        },
        "query": "Delivered night orders since launch divided by all assigned users in each experiment group; calculate relative treatment-versus-control lift."
    }
]

answer_table = pd.DataFrame(answers)

answer_table["answer"] = answer_table["answer"].apply(
    lambda x: json.dumps(x, default=str)
    if isinstance(x, dict) else str(x)
)

answer_table.to_csv(
    OUTPUT / "official_12_answers.csv",
    index=False
)

print("\n" + "=" * 75)
print("ALL REPORTS SAVED")
print("=" * 75)

print("reports/analysis/official_12_answers.csv")
print("reports/analysis/official_net_gmv_by_city.csv")
print("reports/analysis/official_contribution_margin.csv")
print("reports/analysis/official_night_city_contribution.csv")
print("reports/analysis/official_experiment_results.csv")

print("\nOFFICIAL ANALYSIS COMPLETED!")
