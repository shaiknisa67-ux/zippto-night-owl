
import pandas as pd
from pathlib import Path

# ==========================================
# ZIPPTO NIGHT OWL - BUSINESS ANALYSIS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data" / "processed"
REPORT_DIR = BASE_DIR / "reports" / "analysis"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Provisional business definition:
# Late night = 10 PM to 5:59 AM
NIGHT_START = 22
NIGHT_END = 6

print("=" * 65)
print("ZIPPTO NIGHT OWL - EXPLORATORY DATA ANALYSIS")
print("=" * 65)

# 1. LOAD DATA
orders = pd.read_csv(DATA_DIR / "orders_clean.csv")
stores = pd.read_csv(DATA_DIR / "stores_clean.csv")

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"],
    errors="coerce"
)

# 2. ADD TIME FEATURES
orders["order_hour"] = orders["created_at_ist"].dt.hour
orders["order_date"] = orders["created_at_ist"].dt.date

orders["time_period"] = orders["order_hour"].apply(
    lambda hour: (
        "Night"
        if hour >= NIGHT_START or hour < NIGHT_END
        else "Day"
    )
)

# 3. MERGE STORE INFORMATION
orders = orders.merge(
    stores[["store_id", "night_enabled"]],
    on="store_id",
    how="left",
    validate="many_to_one"
)

print("\n1. DATA OVERVIEW")
print("Total records:", len(orders))
print("Unique order IDs:", orders["order_id"].nunique())
print("Missing store mapping:", orders["night_enabled"].isna().sum())

# 4. ORDER STATUS ANALYSIS
print("\n2. ORDER STATUS DISTRIBUTION")

status_summary = (
    orders["status"]
    .value_counts()
    .rename_axis("status")
    .reset_index(name="orders")
)

print(status_summary.to_string(index=False))
status_summary.to_csv(
    REPORT_DIR / "order_status_summary.csv",
    index=False
)

# 5. NIGHT VS DAY ANALYSIS
print("\n3. NIGHT VS DAY PERFORMANCE")

time_summary = (
    orders.groupby("time_period")
    .agg(
        total_orders=("order_id", "nunique"),
        delivered_orders=("status", lambda x: (x == "DELIVERED").sum()),
        cancelled_orders=("status", lambda x: (x == "CANCELLED").sum()),
        refunded_orders=("status", lambda x: (x == "REFUNDED").sum()),
        average_gmv=("gmv", "mean"),
        average_delivery_minutes=("delivered_minutes", "mean")
    )
)

time_summary["cancellation_rate_pct"] = (
    time_summary["cancelled_orders"]
    / time_summary["total_orders"] * 100
)

print(time_summary.round(2).to_string())

time_summary.to_csv(
    REPORT_DIR / "night_vs_day_summary.csv"
)

# 6. HOURLY ORDER ANALYSIS
print("\n4. HOURLY ORDER DISTRIBUTION")

hourly = (
    orders.groupby("order_hour")
    .agg(
        total_orders=("order_id", "nunique"),
        delivered_orders=("status", lambda x: (x == "DELIVERED").sum())
    )
)

print(hourly.to_string())

hourly.to_csv(
    REPORT_DIR / "hourly_order_summary.csv"
)

# 7. CITY PERFORMANCE
print("\n5. CITY PERFORMANCE")

city_summary = (
    orders.groupby("city_clean")
    .agg(
        total_orders=("order_id", "nunique"),
        delivered_orders=("status", lambda x: (x == "DELIVERED").sum()),
        cancelled_orders=("status", lambda x: (x == "CANCELLED").sum()),
        refunded_orders=("status", lambda x: (x == "REFUNDED").sum()),
        total_gmv=("gmv", "sum")
    )
)

city_summary["cancellation_rate_pct"] = (
    city_summary["cancelled_orders"]
    / city_summary["total_orders"] * 100
)

print(city_summary.round(2).to_string())

city_summary.to_csv(
    REPORT_DIR / "city_performance.csv"
)

# 8. NIGHT-ENABLED VS NON-NIGHT-ENABLED STORES
print("\n6. STORE NIGHT ENABLEMENT ANALYSIS")

store_summary = (
    orders.groupby("night_enabled", dropna=False)
    .agg(
        total_orders=("order_id", "nunique"),
        delivered_orders=("status", lambda x: (x == "DELIVERED").sum()),
        cancelled_orders=("status", lambda x: (x == "CANCELLED").sum()),
        refunded_orders=("status", lambda x: (x == "REFUNDED").sum())
    )
)

store_summary["cancellation_rate_pct"] = (
    store_summary["cancelled_orders"]
    / store_summary["total_orders"] * 100
)

print(store_summary.round(2).to_string())

store_summary.to_csv(
    REPORT_DIR / "store_night_enablement_summary.csv"
)

# 9. DELIVERY PERFORMANCE
print("\n7. DELIVERY PERFORMANCE")

delivered = orders[orders["status"] == "DELIVERED"].copy()

delivered["delay_minutes"] = (
    delivered["delivered_minutes"]
    - delivered["promised_minutes"]
)

print("Delivered orders:", len(delivered))
print(
    "Average delivery time:",
    round(delivered["delivered_minutes"].mean(), 2)
)

print(
    "Average delay:",
    round(delivered["delay_minutes"].mean(), 2)
)

print(
    "Late delivery percentage:",
    round(
        (delivered["delay_minutes"] > 0).mean() * 100,
        2
    )
)

# 10. SAVE DELIVERY SUMMARY
delivery_summary = pd.DataFrame([{
    "delivered_orders": len(delivered),
    "average_delivery_minutes": delivered["delivered_minutes"].mean(),
    "average_delay_minutes": delivered["delay_minutes"].mean(),
    "late_delivery_pct": (
        delivered["delay_minutes"] > 0
    ).mean() * 100
}])

delivery_summary.to_csv(
    REPORT_DIR / "delivery_performance.csv",
    index=False
)

print("\n" + "=" * 65)
print("EDA COMPLETED SUCCESSFULLY!")
print("Reports saved in:", REPORT_DIR)
print("=" * 65)
