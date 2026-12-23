
import pandas as pd
from pathlib import Path

folder = Path("data/processed")

orders = pd.read_csv(folder / "orders_clean.csv")
delivered = pd.read_csv(folder / "delivered_orders.csv")
cancelled = pd.read_csv(folder / "cancelled_orders.csv")
refunds = pd.read_csv(folder / "refunds.csv")

print("=" * 65)
print("ZIPPTO NIGHT OWL - DEEP DATA VALIDATION")
print("=" * 65)

# 1. Order status distribution
print("\n1. ORDER STATUS DISTRIBUTION")
print(orders["status"].value_counts(dropna=False))

# 2. Delivered minutes analysis
print("\n2. DELIVERED MINUTES ANALYSIS")

print("Missing:", orders["delivered_minutes"].isna().sum())
print("Negative:",
      (orders["delivered_minutes"] < 0).sum())

print("\nDelivered orders with missing minutes:",
      delivered["delivered_minutes"].isna().sum())

# 3. Refund analysis
print("\n3. REFUND ANALYSIS")

print("Refund rows:", len(refunds))

print("Refund original_exists:")
print(refunds["original_exists"].value_counts(dropna=False))

print("Refund statuses:")
print(refunds["status"].value_counts(dropna=False))

# 4. Promo code analysis
print("\n4. PROMO CODE ANALYSIS")

for name, df in [
    ("Orders", orders),
    ("Delivered", delivered),
    ("Cancelled", cancelled),
    ("Refunds", refunds)
]:
    print(f"\n{name}")
    print("Promo codes present:",
          df["promo_code"].notna().sum())

# 5. Duplicate order IDs
print("\n5. DUPLICATE ORDER ID CHECK")

for name, df in [
    ("Orders", orders),
    ("Delivered", delivered),
    ("Cancelled", cancelled)
]:
    print(name, df["order_id"].duplicated().sum())

print("\nDEEP VALIDATION COMPLETED!")
