
import pandas as pd
from pathlib import Path

DATA = Path("data/processed")

orders = pd.read_csv(DATA / "orders_clean.csv")
refunds = pd.read_csv(DATA / "refunds.csv")

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"]
)

refunds["created_at_ist"] = pd.to_datetime(
    refunds["created_at_ist"]
)

# Merge refunds with original orders
originals = orders[
    ["order_id", "customer_id", "created_at_ist",
     "gmv", "status", "city_clean"]
].copy()

audit = refunds.merge(
    originals,
    left_on="original_order_id",
    right_on="order_id",
    how="left",
    suffixes=("_refund", "_original"),
    validate="many_to_one"
)

audit["original_hour"] = (
    audit["created_at_ist_original"].dt.hour
)

audit["refund_hour"] = (
    audit["created_at_ist_refund"].dt.hour
)

audit["original_period"] = audit["original_hour"].apply(
    lambda h: "Night" if h >= 22 or h < 6 else "Day"
)

audit["refund_period"] = audit["refund_hour"].apply(
    lambda h: "Night" if h >= 22 or h < 6 else "Day"
)

print("=" * 65)
print("ZIPPTO NIGHT OWL - REFUND RECONCILIATION")
print("=" * 65)

print("\n1. MATCHING")
print("Total refunds:", len(audit))
print("Matched originals:", audit["created_at_ist_original"].notna().sum())

print("\n2. ORIGINAL ORDER STATUS")
print(audit["status_original"].value_counts(dropna=False))

print("\n3. ORIGINAL ORDER TIME PERIOD")
print(audit["original_period"].value_counts())

print("\n4. REFUND PROCESSING TIME PERIOD")
print(audit["refund_period"].value_counts())

print("\n5. ORIGINAL VS REFUND TIME")
print(pd.crosstab(
    audit["original_period"],
    audit["refund_period"]
))

print("\n6. REFUND AMOUNTS BY ORIGINAL ORDER PERIOD")
print(
    audit.groupby("original_period")["gmv_refund"]
    .agg(["count", "sum", "mean"])
)

print("\n7. REFUND AMOUNTS BY ORIGINAL ORDER CITY")
print(
    audit.groupby("city_clean_original")["gmv_refund"]
    .agg(["count", "sum", "mean"])
)

print("\n8. REFUND RATE AMONG DELIVERED ORDERS")

delivered = orders[orders["status"] == "DELIVERED"].copy()

delivered["original_period"] = (
    delivered["created_at_ist"].dt.hour.apply(
        lambda h: "Night" if h >= 22 or h < 6 else "Day"
    )
)

delivered_counts = delivered.groupby(
    "original_period"
)["order_id"].nunique()

refund_counts = audit.groupby(
    "original_period"
)["original_order_id"].nunique()

refund_rate = (
    refund_counts / delivered_counts * 100
).rename("refund_rate_pct")

print(pd.DataFrame({
    "delivered_orders": delivered_counts,
    "refunded_orders": refund_counts,
    "refund_rate_pct": refund_rate
}).round(2))

