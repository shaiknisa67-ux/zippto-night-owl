
import pandas as pd
from pathlib import Path

# ==========================================
# 1. FILE PATHS
# ==========================================

DATA = Path("data/processed")
OUTPUT = Path("reports/analysis")
OUTPUT.mkdir(parents=True, exist_ok=True)

# ==========================================
# 2. LOAD DATA
# ==========================================

orders = pd.read_csv(DATA / "orders_clean.csv")
refunds = pd.read_csv(DATA / "refunds.csv")

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"]
)

# ==========================================
# 3. ORIGINAL ORDERS ONLY
# ==========================================

base = orders[
    orders["status"] != "REFUNDED"
].copy()

base["period"] = base["created_at_ist"].dt.hour.map(
    lambda h: "Night" if h >= 22 or h < 6 else "Day"
)

delivered = base[
    base["status"] == "DELIVERED"
].copy()

# ==========================================
# 4. MATCH REFUNDS TO ORIGINAL ORDERS
# ==========================================

original_lookup = base[
    ["order_id", "created_at_ist"]
].copy()

original_lookup = original_lookup.rename(
    columns={
        "created_at_ist": "original_created_at"
    }
)

# Remove any existing period column to avoid conflicts.
refunds = refunds.drop(
    columns=["period"],
    errors="ignore"
)

refunds = refunds.merge(
    original_lookup,
    left_on="original_order_id",
    right_on="order_id",
    how="left",
    validate="many_to_one"
)

matched_refunds = refunds[
    refunds["original_created_at"].notna()
].copy()

# Assign period using original order timestamp.
matched_refunds["period"] = (
    pd.to_datetime(matched_refunds["original_created_at"])
    .dt.hour
    .map(lambda h: "Night" if h >= 22 or h < 6 else "Day")
)

print("=" * 65)
print("ZIPPTO NIGHT OWL - UNIT ECONOMICS FOUNDATION")
print("=" * 65)

print("\nREFUND MATCHING")
print("Total refunds:", len(refunds))
print("Matched refunds:", len(matched_refunds))
print("Unmatched refunds:", len(refunds) - len(matched_refunds))

# ==========================================
# 5. DELIVERED ORDER ECONOMICS
# ==========================================

summary = delivered.groupby("period").agg(
    delivered_orders=("order_id", "nunique"),
    total_gmv=("gmv", "sum"),
    avg_gmv=("gmv", "mean"),
    median_gmv=("gmv", "median"),
    total_discount=("discount", "sum"),
    avg_discount=("discount", "mean"),
    total_delivery_fee=("delivery_fee", "sum"),
    avg_delivery_fee=("delivery_fee", "mean"),
    avg_delivery_minutes=("delivered_minutes", "mean")
)

# ==========================================
# 6. REFUND ECONOMICS
# ==========================================

refund_summary = matched_refunds.groupby("period").agg(
    refunded_orders=("original_order_id", "nunique"),
    refund_amount=("gmv", "sum")
)

summary = summary.join(refund_summary)

summary["refunded_orders"] = (
    summary["refunded_orders"].fillna(0)
)

summary["refund_amount"] = (
    summary["refund_amount"].fillna(0)
)

summary["refund_rate_pct"] = (
    summary["refunded_orders"] /
    summary["delivered_orders"] * 100
)

summary["avg_refund_amount"] = (
    summary["refund_amount"] /
    summary["refunded_orders"].replace(0, float("nan"))
)

# Per-order metrics.
summary["gmv_per_order"] = (
    summary["total_gmv"] /
    summary["delivered_orders"]
)

summary["discount_per_order"] = (
    summary["total_discount"] /
    summary["delivered_orders"]
)

summary["delivery_fee_per_order"] = (
    summary["total_delivery_fee"] /
    summary["delivered_orders"]
)

# ==========================================
# 7. CANCELLATION ANALYSIS
# ==========================================

status_summary = pd.crosstab(
    base["period"],
    base["status"]
)

for status in ["DELIVERED", "CANCELLED"]:
    if status not in status_summary.columns:
        status_summary[status] = 0

status_summary["placed_orders"] = (
    status_summary["DELIVERED"] +
    status_summary["CANCELLED"]
)

status_summary["cancellation_rate_pct"] = (
    status_summary["CANCELLED"] /
    status_summary["placed_orders"] * 100
)

# ==========================================
# 8. DISPLAY RESULTS
# ==========================================

print("\n1. DELIVERED ORDER ECONOMICS")
print(summary.round(2).to_string())

print("\n2. CANCELLATION METRICS")
print(status_summary.round(2).to_string())

# ==========================================
# 9. SAVE REPORTS
# ==========================================

summary.to_csv(
    OUTPUT / "unit_economics_foundation.csv"
)

status_summary.to_csv(
    OUTPUT / "cancellation_metrics.csv"
)

print("\nReports saved successfully:")
print(OUTPUT / "unit_economics_foundation.csv")
print(OUTPUT / "cancellation_metrics.csv")

print("\nUNIT ECONOMICS FOUNDATION COMPLETED!")
