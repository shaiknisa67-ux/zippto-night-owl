from pathlib import Path
import json
import pandas as pd


# Project paths
PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
PROCESSED_DIR = PROJECT_DIR / "data" / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


# Standard city names
CITY_MAP = {
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad",
}


def load_data():
    orders = pd.read_csv(RAW_DIR / "orders.csv")
    customers = pd.read_csv(RAW_DIR / "customers.csv")
    stores = pd.read_csv(RAW_DIR / "stores.csv")
    riders = pd.read_csv(RAW_DIR / "riders.csv")
    assignments = pd.read_csv(
        RAW_DIR / "experiment_assignment.csv"
    )

    print("RAW DATA LOADED")
    print("Orders:", len(orders))
    print("Customers:", len(customers))
    print("Stores:", len(stores))
    print("Riders:", len(riders))
    print("Assignments:", len(assignments))

    return orders, customers, stores, riders, assignments


def standardize_city(data):
    data = data.copy()
    data["city_clean"] = (
        data["city"].astype("string")
        .str.strip().str.lower().map(CITY_MAP)
    )

    if data["city_clean"].isna().any():
        raise ValueError("Unknown city spelling found.")

    return data


def clean_orders(orders):
    orders = orders.copy()

    # Standardize status
    orders["status"] = (
        orders["status"].astype("string").str.strip().str.upper()
    )

    # Standardize cities
    orders = standardize_city(orders)

    # Convert legacy POS UTC timestamps to IST.
    # App timestamps are already in IST.
    orders["created_at_ist"] = pd.NaT

    legacy = orders["source_system"].eq("legacy_pos")
    app = orders["source_system"].eq("app")

    legacy_time = pd.to_datetime(
        orders.loc[legacy, "created_at"],
        errors="coerce",
        utc=True
    )

    orders.loc[legacy, "created_at_ist"] = (
        legacy_time.dt.tz_convert("Asia/Kolkata")
        .dt.tz_localize(None)
    )

    app_time = pd.to_datetime(
        orders.loc[app, "created_at"],
        errors="coerce"
    )

    orders.loc[app, "created_at_ist"] = app_time

    if orders["created_at_ist"].isna().any():
        raise ValueError("Invalid or missing order timestamps found.")

    print("\nTIMESTAMP AND CITY CHECK")
    print("Missing timestamps:", orders["created_at_ist"].isna().sum())
    print("Unmapped cities:", orders["city_clean"].isna().sum())

    return orders


def remove_duplicates(orders):
    duplicate_count = int(
        orders.duplicated("order_id", keep="first").sum()
    )

    repeated = orders[
        orders.duplicated("order_id", keep=False)
    ]

    # Compare duplicate records after normalizing timestamps and cities.
    check_columns = [
        "customer_id", "store_id", "rider_id", "city_clean",
        "created_at_ist", "status", "gmv", "discount",
        "delivery_fee", "promo_code", "promised_minutes",
        "delivered_minutes", "is_test"
    ]

    if not repeated.empty:
        differences = repeated.groupby("order_id")[
            check_columns
        ].nunique(dropna=False)

        conflicts = differences.gt(1).any(axis=1)

        if conflicts.any():
            raise ValueError(
                f"{int(conflicts.sum())} duplicate order IDs conflict. "
                "Duplicates were NOT removed."
            )

    # Prefer app record when equivalent records exist in both systems.
    orders["_priority"] = orders["source_system"].map({
        "app": 0,
        "legacy_pos": 1
    }).fillna(2)

    orders = (
        orders.sort_values("_priority")
        .drop_duplicates("order_id", keep="first")
        .drop(columns="_priority")
        .copy()
    )

    print("\nDUPLICATE CHECK")
    print("Duplicate rows removed:", duplicate_count)
    print("Unique order records:", len(orders))

    return orders, duplicate_count


def clean_supporting_data(customers, stores, riders, assignments):
    customers = standardize_city(customers)
    stores = standardize_city(stores)
    riders = standardize_city(riders)

    if assignments["customer_id"].duplicated().any():
        raise ValueError("Duplicate experiment assignments found.")

    return customers, stores, riders, assignments


def save_csv(data, filename):
    data.to_csv(PROCESSED_DIR / filename, index=False)


def main():
    print("=" * 50)
    print("ZIPPTO NIGHT OWL - CLEANING PIPELINE")
    print("=" * 50)

    orders, customers, stores, riders, assignments = load_data()
    raw_order_rows = len(orders)

    orders = clean_orders(orders)
    orders, duplicate_count = remove_duplicates(orders)

    customers, stores, riders, assignments = clean_supporting_data(
        customers, stores, riders, assignments
    )

    # Exclude test records from analysis
    is_test = (
        orders["is_test"].astype("string")
        .str.strip().str.lower()
        .isin(["true", "1", "yes"])
    )

    test_count = int(is_test.sum())
    orders = orders.loc[~is_test].copy()

    # Separate refunds from original order records
    refunds = orders[orders["status"] == "REFUNDED"].copy()

    refunds["original_order_id"] = (
        refunds["order_id"].str.replace(r"-R$", "", regex=True)
    )

    original_ids = set(
        orders.loc[orders["status"] != "REFUNDED", "order_id"]
    )

    refunds["original_exists"] = (
        refunds["original_order_id"].isin(original_ids)
    )

    unmatched = int((~refunds["original_exists"]).sum())

    if unmatched:
        raise ValueError(
            f"{unmatched} refund rows have no matching original order."
        )

    delivered = orders[orders["status"] == "DELIVERED"].copy()
    cancelled = orders[orders["status"] == "CANCELLED"].copy()

    # Save datasets
    save_csv(orders, "orders_clean.csv")
    save_csv(delivered, "delivered_orders.csv")
    save_csv(refunds, "refunds.csv")
    save_csv(cancelled, "cancelled_orders.csv")

    save_csv(customers, "customers_clean.csv")
    save_csv(stores, "stores_clean.csv")
    save_csv(riders, "riders_clean.csv")
    save_csv(assignments, "experiment_assignment_clean.csv")

    summary = {
        "raw_order_rows": raw_order_rows,
        "duplicate_rows_removed": duplicate_count,
        "unique_orders_after_deduplication": raw_order_rows - duplicate_count,
        "test_rows_excluded": test_count,
        "delivered_orders": len(delivered),
        "cancelled_orders": len(cancelled),
        "refund_rows": len(refunds),
        "unmatched_refunds": unmatched
    }

    with open(
        PROCESSED_DIR / "cleaning_summary.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(summary, file, indent=4)

    print("\nCLEANING SUMMARY")
    for key, value in summary.items():
        print(f"{key}: {value:,}")

    print("\nSUCCESS! Processed files saved in:")
    print(PROCESSED_DIR)


if __name__ == "__main__":
    main()
