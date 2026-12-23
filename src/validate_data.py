
import pandas as pd
from pathlib import Path

folder = Path("data/processed")

print("=" * 70)
print("ZIPPTO NIGHT OWL - DATA VALIDATION")
print("=" * 70)

for file in folder.glob("*.csv"):

    df = pd.read_csv(file)

    print(f"\nDATASET: {file.name}")
    print("-" * 50)

    missing = df.isnull().sum()

    missing = missing[missing > 0]

    if missing.empty:
        print("No missing values found.")
    else:
        for column, count in missing.items():
            percentage = count / len(df) * 100

            print(
                f"{column}: {count} missing "
                f"({percentage:.2f}%)"
            )

print("\nVALIDATION INSPECTION COMPLETED!")
