from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "processed"
OUTPUT = ROOT / "reports" / "analysis"

OUTPUT.mkdir(parents=True, exist_ok=True)

LAUNCH_DATE = pd.Timestamp("2026-09-28")
NIGHT_HOURS = {0, 1, 2, 3, 4}

# Load data
orders = pd.read_csv(DATA / "delivered_orders.csv")
assignments = pd.read_csv(
    DATA / "experiment_assignment_clean.csv"
)

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"]
)

# Select delivered night orders since launch
orders["hour"] = orders["created_at_ist"].dt.hour

night = orders[
    (orders["created_at_ist"] >= LAUNCH_DATE)
    & (orders["hour"].isin(NIGHT_HOURS))
].copy()

# Count night orders per customer
customer_orders = (
    night.groupby("customer_id")["order_id"]
    .nunique()
    .rename("night_orders")
)

# Keep every assigned user, including users with zero orders
experiment = assignments[
    ["customer_id", "experiment_group"]
].copy()

if experiment["customer_id"].duplicated().any():
    raise ValueError("Duplicate customer assignments found.")

experiment = experiment.merge(
    customer_orders,
    left_on="customer_id",
    right_index=True,
    how="left",
    validate="one_to_one"
)

experiment["night_orders"] = (
    experiment["night_orders"].fillna(0)
)

# Split groups
treatment = experiment.loc[
    experiment["experiment_group"] == "free_delivery",
    "night_orders"
].to_numpy(dtype=float)

control = experiment.loc[
    experiment["experiment_group"] == "control",
    "night_orders"
].to_numpy(dtype=float)

if len(treatment) == 0 or len(control) == 0:
    raise ValueError("One or both experiment groups are empty.")

# Summary statistics
t_mean = treatment.mean()
c_mean = control.mean()

difference = t_mean - c_mean
lift = (difference / c_mean) * 100 if c_mean else np.nan

# Welch's independent two-sample t-test
test = stats.ttest_ind(
    treatment,
    control,
    equal_var=False,
    alternative="two-sided"
)

# Welch confidence interval for difference in means
t_var = treatment.var(ddof=1)
c_var = control.var(ddof=1)

standard_error = np.sqrt(
    t_var / len(treatment) + c_var / len(control)
)

df_num = (
    t_var / len(treatment) + c_var / len(control)
) ** 2

df_den = (
    (t_var / len(treatment)) ** 2 / (len(treatment) - 1)
    + (c_var / len(control)) ** 2 / (len(control) - 1)
)

welch_df = df_num / df_den

critical_value = stats.t.ppf(
    0.975,
    df=welch_df
)

ci_low = difference - critical_value * standard_error
ci_high = difference + critical_value * standard_error

# Bootstrap confidence interval for relative lift
rng = np.random.default_rng(42)
bootstrap_iterations = 10000

bootstrap_lifts = np.empty(bootstrap_iterations)

for i in range(bootstrap_iterations):
    t_sample = rng.choice(
        treatment,
        size=len(treatment),
        replace=True
    )
    c_sample = rng.choice(
        control,
        size=len(control),
        replace=True
    )

    t_sample_mean = t_sample.mean()
    c_sample_mean = c_sample.mean()

    bootstrap_lifts[i] = (
        (t_sample_mean / c_sample_mean - 1) * 100
        if c_sample_mean > 0 else np.nan
    )

lift_ci_low, lift_ci_high = np.nanpercentile(
    bootstrap_lifts,
    [2.5, 97.5]
)

# Results
print("=" * 65)
print("FREE-DELIVERY EXPERIMENT: STATISTICAL VALIDATION")
print("=" * 65)

print("\nGROUP SUMMARY")
print(f"Treatment assigned users: {len(treatment):,}")
print(f"Control assigned users:   {len(control):,}")

print(f"\nTreatment night orders: {int(treatment.sum()):,}")
print(f"Control night orders:   {int(control.sum()):,}")

print(f"\nTreatment orders/user: {t_mean:.5f}")
print(f"Control orders/user:   {c_mean:.5f}")

print("\nOBSERVED EFFECT")
print(f"Difference in orders/user: {difference:.5f}")
print(f"Relative lift:             {lift:.2f}%")

print("\n95% CONFIDENCE INTERVALS")
print(
    "Difference in orders/user: "
    f"[{ci_low:.5f}, {ci_high:.5f}]"
)
print(
    "Relative lift:             "
    f"[{lift_ci_low:.2f}%, {lift_ci_high:.2f}%]"
)

print("\nWELCH'S T-TEST")
print(f"t-statistic: {test.statistic:.4f}")
print(f"Degrees of freedom: {welch_df:.2f}")
print(f"p-value: {test.pvalue:.8f}")

if test.pvalue < 0.05:
    print("\nResult: Statistically significant at the 5% level.")
else:
    print("\nResult: Not statistically significant at the 5% level.")

if lift_ci_low > 0:
    print("Bootstrap lift interval is entirely above zero.")
else:
    print("Bootstrap lift interval includes zero or negative values.")

# Save user-level analysis data and summary
experiment.to_csv(
    OUTPUT / "experiment_user_level.csv",
    index=False
)

summary = pd.DataFrame([{
    "treatment_users": len(treatment),
    "control_users": len(control),
    "treatment_orders_per_user": t_mean,
    "control_orders_per_user": c_mean,
    "difference_orders_per_user": difference,
    "observed_lift_pct": lift,
    "difference_ci_low": ci_low,
    "difference_ci_high": ci_high,
    "lift_ci_low_pct": lift_ci_low,
    "lift_ci_high_pct": lift_ci_high,
    "welch_t_statistic": test.statistic,
    "welch_degrees_freedom": welch_df,
    "p_value": test.pvalue
}])

summary.to_csv(
    OUTPUT / "experiment_statistical_validation.csv",
    index=False
)

print("\nSaved:")
print("reports/analysis/experiment_user_level.csv")
print("reports/analysis/experiment_statistical_validation.csv")
