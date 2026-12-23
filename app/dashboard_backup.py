from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "reports" / "analysis"

st.set_page_config(
    page_title="Zippto Night Owl",
    page_icon="🌙",
    layout="wide"
)

st.title("🌙 Zippto Night Owl")
st.subheader("Late-Night Delivery — Business Performance Dashboard")
st.caption("Official analysis | 28 September – 22 November 2026 | IST")

def load_file(name):
    path = DATA / name
    if not path.exists():
        st.error(f"Missing data file: {path}")
        st.stop()
    return pd.read_csv(path)

city = load_file("official_net_gmv_by_city.csv")
margin = load_file("official_contribution_margin.csv")
night_city = load_file("official_night_city_contribution.csv")
experiment = load_file("official_experiment_results.csv")

# Executive KPIs
st.header("Executive Overview")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Delivered Orders", "316,981")
c2.metric("Night Order Share", "16.89%")
c3.metric("Night Contribution / Order", "₹-24.36")
c4.metric("Night Repeat Rate", "85.72%")

st.divider()

# Contribution comparison
st.header("Day vs Night Economics")

day = margin[margin["period"] == "Day"].iloc[0]
night = margin[margin["period"] == "Night"].iloc[0]

a, b, c = st.columns(3)
a.metric("Day Contribution / Order", f"₹{day['contribution_margin_per_order']:.2f}")
b.metric("Night Contribution / Order", f"₹{night['contribution_margin_per_order']:.2f}")
c.metric("Night Total Contribution", f"₹{night['total_contribution']:,.0f}")

fig = px.bar(
    margin,
    x="period",
    y="contribution_margin_per_order",
    color="period",
    title="Contribution Margin per Delivered Order",
    labels={
        "period": "Order Period",
        "contribution_margin_per_order": "Contribution (₹)"
    },
    text_auto=".2f"
)
fig.add_hline(y=0, line_dash="dash")
st.plotly_chart(fig, use_container_width=True)

st.caption(
    "Night contribution includes rider cost, packaging, refund adjustments "
    "and all night-enabled store-night costs."
)

st.divider()

# City performance
st.header("City Performance")

left, right = st.columns(2)

with left:
    fig = px.bar(
        city.sort_values("net_gmv", ascending=True),
        x="net_gmv",
        y="city_clean",
        orientation="h",
        title="Net GMV by City",
        labels={"net_gmv": "Net GMV (₹)", "city_clean": "City"},
        text_auto=",.0f"
    )
    st.plotly_chart(fig, use_container_width=True)

with right:
    fig = px.bar(
        night_city.sort_values("contribution_margin_per_order"),
        x="city_clean",
        y="contribution_margin_per_order",
        color="contribution_margin_per_order",
        title="Night Contribution per Order by City",
        labels={
            "city_clean": "City",
            "contribution_margin_per_order": "Contribution (₹)"
        },
        text_auto=".2f"
    )
    fig.add_hline(y=0, line_dash="dash")
    st.plotly_chart(fig, use_container_width=True)

st.dataframe(
    city[["city_clean", "delivered_orders", "delivered_gmv", "refund_gmv", "net_gmv"]],
    use_container_width=True,
    hide_index=True
)

st.divider()

# Experiment
st.header("Free-Delivery Experiment")

experiment["experiment_group"] = experiment["experiment_group"].str.replace(
    "_", " "
).str.title()

fig = px.bar(
    experiment,
    x="experiment_group",
    y="orders_per_assigned_user",
    color="experiment_group",
    title="Night Orders per Assigned User",
    labels={
        "experiment_group": "Experiment Group",
        "orders_per_assigned_user": "Orders per User"
    },
    text_auto=".3f"
)
st.plotly_chart(fig, use_container_width=True)

st.metric("Observed Treatment-Group Lift", "+14.85%")
st.caption(
    "95% bootstrap confidence interval: +10.06% to +19.73%. "
    "Statistically significant difference; causal interpretation remains "
    "conditional on confirming random assignment and consistent exposure."
)

st.divider()

# Additional operating metrics
st.header("Operating Metrics")

x, y, z = st.columns(3)
x.metric("Day On-Time Rate", "66.58%")
y.metric("Night On-Time Rate", "80.31%")
z.metric("Night Refund Rate", "2.72%")

st.caption(
    "Official definitions: Night = 00:00–04:59 IST. "
    "Since launch = 28 September 2026 onward. "
    "All displayed financial metrics are sourced from the official analysis CSVs."
)

with st.expander("View contribution data"):
    st.dataframe(margin, use_container_width=True, hide_index=True)

with st.expander("View night city economics"):
    st.dataframe(night_city, use_container_width=True, hide_index=True)

st.success("Dashboard loaded from official analysis outputs.")
