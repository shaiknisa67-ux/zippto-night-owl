import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Zippto Night Owl | Analytics",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# PROJECT PATHS
# =====================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ANALYSIS_DIR = PROJECT_ROOT / "reports" / "analysis"

# =====================================================
# THEME
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #090B18;
    color: #F4F4F8;
}

[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 1450px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1, h2, h3 {
    color: #FFFFFF !important;
}

[data-testid="stMetric"] {
    background: linear-gradient(145deg, #191C33, #121528);
    border: 1px solid #302B4D;
    padding: 20px;
    border-radius: 16px;
}

[data-testid="stMetricLabel"] {
    color: #B8B3CC !important;
}

[data-testid="stMetricValue"] {
    color: #C5AEFF !important;
}

[data-testid="stMetricDelta"] {
    color: #B8B3CC !important;
}

.section-card {
    background: #17192E;
    border: 1px solid #302B4D;
    border-radius: 16px;
    padding: 22px;
    margin-bottom: 15px;
}

.hero {
    background: linear-gradient(120deg, #21183D, #15172F);
    border: 1px solid #39305D;
    border-radius: 22px;
    padding: 35px;
    margin-bottom: 30px;
}

.hero-label {
    color: #C5AEFF;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 2px;
}

.hero h1 {
    font-size: 38px;
    font-weight: 900;
    margin: 12px 0;
}

.hero p {
    color: #C2BED5;
    font-size: 15px;
    line-height: 1.8;
}

.small-note {
    color: #9690AE;
    font-size: 12px;
}

.footer {
    text-align: center;
    color: #817C9C;
    padding: 35px 10px;
    margin-top: 50px;
    border-top: 1px solid #292641;
}

div[data-testid="stTabs"] button {
    color: #C5AEFF;
    font-weight: 700;
}

div[data-testid="stTabs"] button[aria-selected="true"] {
    color: #FFFFFF;
    border-bottom-color: #A78BFA;
}

[data-testid="stDataFrame"] {
    border: 1px solid #302B4D;
    border-radius: 12px;
    overflow: hidden;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #141329, #0B0D1B);
    border-right: 1px solid #302B4D;
}

[data-testid="stSidebar"] * {
    color: #E9E4F7;
}

[data-testid="stSidebarNav"] {
    padding-top: 20px;
}

[data-testid="stSidebarNav"] a {
    border-radius: 10px;
    margin: 4px 8px;
    transition: background-color 0.2s ease;
}

[data-testid="stSidebarNav"] a:hover {
    background-color: #292044;
}

[data-testid="stSidebarNav"] a[aria-current="page"] {
    background-color: #30254F;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# DATA LOADING
# =====================================================

@st.cache_data
def load_csv(filename):
    file_path = ANALYSIS_DIR / filename

    if not file_path.exists():
        return None

    return pd.read_csv(file_path)


net_gmv = load_csv("official_net_gmv_by_city.csv")
contribution = load_csv("official_contribution_margin.csv")
city_contribution = load_csv("official_night_city_contribution.csv")
experiment = load_csv("official_experiment_results.csv")


# =====================================================
# HELPER FUNCTIONS
# =====================================================

def section_title(title, description=None):
    st.markdown(f"## {title}")

    if description:
        st.caption(description)


def show_dataframe(data, title):
    if data is not None:
        st.markdown(f"**{title}**")
        st.dataframe(
            data,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.warning(f"Analysis file not found: {title}")


def dark_chart(fig):
    """Apply the Zippto Night Owl dark-purple chart theme."""

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Inter, sans-serif",
            color="#E8E5F2",
            size=13
        ),
        colorway=[
            "#A78BFA",
            "#38BDF8",
            "#34D399",
            "#F59E0B",
            "#F472B6",
            "#818CF8"
        ],
        margin=dict(l=24, r=24, t=64, b=24),
        title=dict(
            font=dict(size=18, color="#F5F3FF"),
            x=0.02,
            xanchor="left"
        ),
        legend=dict(
            bgcolor="rgba(20, 19, 41, 0.65)",
            bordercolor="#302B4D",
            borderwidth=1,
            font=dict(color="#D9D4E8", size=11)
        ),
        hoverlabel=dict(
            bgcolor="#17192E",
            bordercolor="#8B6BD6",
            font=dict(color="#FFFFFF", family="Inter, sans-serif")
        )
    )

    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        linecolor="#393552",
        tickfont=dict(color="#C2BED5")
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor="rgba(148, 137, 178, 0.14)",
        zeroline=False,
        linecolor="#393552",
        tickfont=dict(color="#C2BED5")
    )

    fig.update_traces(
        marker_line_width=0,
        hovertemplate=None
    )

    return fig


def find_column(data, keywords):
    if data is None:
        return None

    for col in data.columns:
        col_lower = str(col).lower().replace(" ", "_")

        if any(word in col_lower for word in keywords):
            return col

    return None


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:
    st.markdown("## 🌙 Zippto Night Owl")
    st.caption("Business Intelligence Dashboard")
    st.divider()

    st.markdown("### Analysis Period")
    st.write("28 September – 22 November 2026")
    st.caption("All timestamps in Indian Standard Time (IST)")

    st.divider()
    st.caption("Built with Python, Streamlit and Plotly")


# =====================================================
# HERO
# =====================================================

st.markdown("""
<div class="hero">
    <div class="hero-label">🌙 BUSINESS INTELLIGENCE | ANALYTICS</div>
    <h1>Late-Night Delivery Analytics</h1>
    <p>
        Are late-night orders making or losing money?
        Explore revenue, contribution margins, customer behaviour,
        city economics and experiment performance.
    </p>
    <div class="small-note">
        OFFICIAL ANALYSIS PERIOD: 28 SEPTEMBER – 22 NOVEMBER 2026
    </div>
</div>
""", unsafe_allow_html=True)


# =====================================================
# EXECUTIVE SUMMARY
# =====================================================

section_title(
    "Executive Summary",
    "Key business metrics from the official cleaned analysis."
)

m1, m2, m3, m4 = st.columns(4)

with m1:
    st.metric("Delivered Orders", "316,981")

with m2:
    st.metric("Night Order Share", "16.89%")

with m3:
    st.metric("Day CM / Order", "₹94.88")

with m4:
    st.metric("Night CM / Order", "₹-24.36")

st.write("")

m5, m6, m7, m8 = st.columns(4)

with m5:
    st.metric("Day AOV", "₹575.30")

with m6:
    st.metric("Night AOV", "₹475.08")

with m7:
    st.metric("Day On-Time Rate", "66.58%")

with m8:
    st.metric("Night On-Time Rate", "80.31%")


# =====================================================
# BUSINESS INSIGHT
# =====================================================

st.markdown("""
<div class="section-card">
    <h3 style="color:#C5AEFF;">💡 Executive Insight</h3>
    <p style="color:#C2BED5; line-height:1.8;">
        Late-night deliveries have a higher on-time delivery rate,
        but their contribution margin per order is negative.
        The business needs to examine rider costs, store operating
        costs, discounts and city-level economics before expanding
        late-night operations.
    </p>
</div>
""", unsafe_allow_html=True)


# =====================================================
# EXECUTIVE DECISION SNAPSHOT - NEW
# =====================================================

section_title(
    "Executive Decision Snapshot",
    "Three priorities for leadership based on the official analysis."
)

decision1, decision2, decision3 = st.columns(3)

with decision1:
    st.markdown("""
    <div class="section-card" style="min-height:205px;">
        <div style="color:#F59E0B;font-size:12px;font-weight:800;letter-spacing:1px;">
            01 · PROFITABILITY
        </div>
        <h3 style="margin-top:12px;">Fix night unit economics</h3>
        <div style="color:#FCA5A5;font-size:28px;font-weight:800;">
            ₹-24.36
        </div>
        <p style="color:#C2BED5;line-height:1.7;">
            Night contribution per order is negative. Review rider,
            store and promotion costs before expanding operations.
        </p>
    </div>
    """, unsafe_allow_html=True)

with decision2:
    st.markdown("""
    <div class="section-card" style="min-height:205px;">
        <div style="color:#38BDF8;font-size:12px;font-weight:800;letter-spacing:1px;">
            02 · CITY PRIORITY
        </div>
        <h3 style="margin-top:12px;">Investigate weak cities</h3>
        <div style="color:#C5AEFF;font-size:28px;font-weight:800;">
            Hyderabad
        </div>
        <p style="color:#C2BED5;line-height:1.7;">
            Hyderabad has the weakest night contribution per order
            at ₹-54.67, followed by Gurugram at ₹-53.49.
        </p>
    </div>
    """, unsafe_allow_html=True)

with decision3:
    st.markdown("""
    <div class="section-card" style="min-height:205px;">
        <div style="color:#34D399;font-size:12px;font-weight:800;letter-spacing:1px;">
            03 · CUSTOMER EXPERIENCE
        </div>
        <h3 style="margin-top:12px;">Protect service quality</h3>
        <div style="color:#34D399;font-size:28px;font-weight:800;">
            80.31%
        </div>
        <p style="color:#C2BED5;line-height:1.7;">
            Night on-time delivery is higher than daytime. Preserve
            this strength while improving night profitability.
        </p>
    </div>
    """, unsafe_allow_html=True)

st.caption(
    "Experiment caution: free delivery showed an observed +14.85% "
    "difference in night orders per assigned user. Confirm random "
    "assignment and consistent exposure before interpreting this "
    "as a causal effect."
)


# =====================================================
# TABS
# =====================================================

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📊 Revenue",
    "🌙 Night Economics",
    "🏙️ City Performance",
    "👥 Customers",
    "🧪 Experiment",
    "🛠️ Data Quality"
])


# =====================================================
# TAB 1: REVENUE
# =====================================================

with tab1:
    section_title(
        "Revenue Performance",
        "Net GMV by city since the late-night launch."
    )

    if net_gmv is not None:
        city_col = find_column(net_gmv, ["city"])
        gmv_col = find_column(net_gmv, ["net_gmv", "gmv", "revenue"])

        if city_col and gmv_col:
            chart = px.bar(
                net_gmv,
                x=city_col,
                y=gmv_col,
                color=city_col,
                title="Net GMV by City",
                labels={
                    city_col: "City",
                    gmv_col: "Net GMV (₹)"
                }
            )

            st.plotly_chart(
                dark_chart(chart),
                use_container_width=True
            )
        else:
            st.info(
                "Could not automatically identify the city and GMV "
                "columns. Showing the source data below."
            )

        show_dataframe(net_gmv, "Official Net GMV by City")
    else:
        st.error("Missing official_net_gmv_by_city.csv")


# =====================================================
# TAB 2: NIGHT ECONOMICS
# =====================================================

with tab2:
    section_title(
        "Day vs Night Economics",
        "Contribution margin after discounts and operating costs."
    )

    economics = pd.DataFrame({
        "Period": ["Day", "Night"],
        "Contribution Margin per Order": [94.88, -24.36],
        "Average Order Value": [575.30, 475.08]
    })

    c1, c2 = st.columns(2)

    with c1:
        fig = px.bar(
            economics,
            x="Period",
            y="Contribution Margin per Order",
            color="Period",
            title="Contribution Margin per Order",
            text_auto=".2f"
        )

        fig.add_hline(y=0, line_dash="dash")

        st.plotly_chart(
            dark_chart(fig),
            use_container_width=True
        )

    with c2:
        fig = px.bar(
            economics,
            x="Period",
            y="Average Order Value",
            color="Period",
            title="Average Order Value",
            text_auto=".2f"
        )

        st.plotly_chart(
            dark_chart(fig),
            use_container_width=True
        )

    st.markdown("### Official Contribution Margin Data")

    show_dataframe(
        contribution,
        "Contribution Margin Analysis"
    )

    st.markdown("""
    <div class="section-card">
        <h3 style="color:#C5AEFF;">Key Finding</h3>
        <p style="color:#C2BED5;">
            Day orders generate ₹94.88 contribution per order,
            while night orders lose ₹24.36 per order.
            Night operations require cost optimisation.
        </p>
    </div>
    """, unsafe_allow_html=True)


# =====================================================
# TAB 3: CITY PERFORMANCE
# =====================================================

with tab3:
    section_title(
        "City-Level Night Performance",
        "Compare night contribution margin per order across cities."
    )

    city_data = pd.DataFrame({
        "City": [
            "Bengaluru",
            "Mumbai",
            "Gurugram",
            "Hyderabad"
        ],
        "Night Contribution per Order": [
            -4.69,
            -12.34,
            -53.49,
            -54.67
        ]
    })

    fig = px.bar(
        city_data.sort_values("Night Contribution per Order"),
        x="City",
        y="Night Contribution per Order",
        color="Night Contribution per Order",
        color_continuous_scale="RdYlGn",
        title="Night Contribution Margin per Order by City",
        text_auto=".2f"
    )

    fig.add_hline(y=0, line_dash="dash")

    st.plotly_chart(
        dark_chart(fig),
        use_container_width=True
    )

    st.markdown("### Official City Analysis")

    show_dataframe(
        city_contribution,
        "Night City Contribution"
    )

    st.markdown("""
    <div class="section-card">
        <h3 style="color:#C5AEFF;">City-Level Insight</h3>
        <p style="color:#C2BED5;">
            Hyderabad has the weakest night contribution per order
            at ₹-54.67, followed by Gurugram at ₹-53.49.
            Bengaluru is closest to break-even at ₹-4.69.
        </p>
    </div>
    """, unsafe_allow_html=True)


# =====================================================
# TAB 4: CUSTOMER BEHAVIOUR
# =====================================================

with tab4:
    section_title(
        "Customer Behaviour & Retention",
        "Understand repeat purchasing and customer experience."
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        st.metric("Night Customers", "8,968")

    with c2:
        st.metric("Repeat Night Customers", "7,687")

    with c3:
        st.metric("Night Repeat Rate", "85.72%")

    st.write("")

    retention = pd.DataFrame({
        "Customer Segment": [
            "One or more night orders",
            "Two or more night orders"
        ],
        "Customers": [8968, 7687]
    })

    fig = px.bar(
        retention,
        x="Customer Segment",
        y="Customers",
        color="Customer Segment",
        title="Night Customer Repeat Behaviour",
        text_auto=True
    )

    st.plotly_chart(
        dark_chart(fig),
        use_container_width=True
    )

    st.markdown("### Refund Performance")

    refund = pd.DataFrame({
        "Period": ["Day", "Night"],
        "Refund Rate": [1.81, 2.72]
    })

    fig = px.bar(
        refund,
        x="Period",
        y="Refund Rate",
        color="Period",
        title="Refund Rate (%)",
        text_auto=".2f"
    )

    st.plotly_chart(
        dark_chart(fig),
        use_container_width=True
    )

    st.caption(
        "Night repeat rate is based on customers with at least two "
        "night orders divided by customers with at least one night order."
    )


# =====================================================
# TAB 5: EXPERIMENT
# =====================================================

with tab5:
    section_title(
        "Free Delivery Experiment",
        "Compare night orders per assigned user between experiment groups."
    )

    if experiment is not None:
        required_columns = [
            "experiment_group",
            "assigned_users",
            "night_orders",
            "orders_per_assigned_user"
        ]

        missing_columns = [
            col for col in required_columns
            if col not in experiment.columns
        ]

        if not missing_columns:
            st.markdown("### Experiment Results")

            st.dataframe(
                experiment,
                use_container_width=True,
                hide_index=True
            )

            fig = px.bar(
                experiment,
                x="experiment_group",
                y="orders_per_assigned_user",
                color="experiment_group",
                title="Night Orders per Assigned User",
                text_auto=".3f",
                labels={
                    "experiment_group": "Experiment Group",
                    "orders_per_assigned_user": "Orders per Assigned User"
                }
            )

            st.plotly_chart(
                dark_chart(fig),
                use_container_width=True
            )

            control = experiment[
                experiment["experiment_group"].str.lower() == "control"
            ]

            treatment = experiment[
                experiment["experiment_group"].str.lower().str.contains(
                    "free"
                )
            ]

            if not control.empty and not treatment.empty:
                control_rate = float(
                    control.iloc[0]["orders_per_assigned_user"]
                )

                treatment_rate = float(
                    treatment.iloc[0]["orders_per_assigned_user"]
                )

                c1, c2, c3 = st.columns(3)

                with c1:
                    st.metric(
                        "Control Orders / User",
                        f"{control_rate:.3f}"
                    )

                with c2:
                    st.metric(
                        "Free Delivery Orders / User",
                        f"{treatment_rate:.3f}"
                    )

                with c3:
                    lift = (
                        (treatment_rate / control_rate) - 1
                    ) * 100

                    st.metric(
                        "Observed Relative Lift",
                        f"+{lift:.2f}%"
                    )

            st.markdown("""
            <div class="section-card">
                <h3 style="color:#C5AEFF;">Experiment Interpretation</h3>
                <p style="color:#C2BED5;">
                    The free-delivery group recorded approximately 14.85%
                    higher night orders per assigned user than the control
                    group. This is an observed group difference. Confirm
                    random assignment and consistent exposure before
                    interpreting it as a causal effect.
                </p>
            </div>
            """, unsafe_allow_html=True)

        else:
            st.error(
                "Experiment CSV is missing these columns: "
                + ", ".join(missing_columns)
            )

            show_dataframe(
                experiment,
                "Experiment Source Data"
            )

    else:
        st.error("Missing official_experiment_results.csv")


# =====================================================
# TAB 6: DATA QUALITY
# =====================================================

with tab6:
    section_title(
        "Data Quality & Validation",
        "Cleaning and validation results from the official dataset."
    )

    q1, q2, q3, q4 = st.columns(4)

    with q1:
        st.metric("Raw Order Rows", "340,249")

    with q2:
        st.metric("Duplicate Rows Removed", "3,702")

    with q3:
        st.metric("Delivered Orders", "316,981")

    with q4:
        st.metric("Refund Records", "10,005")

    st.write("")

    q5, q6, q7 = st.columns(3)

    with q5:
        st.metric("Test Rows Excluded", "900")

    with q6:
        st.metric("Cancelled Orders", "8,661")

    with q7:
        st.metric("UTC Timestamp Rows", "102,224")

    st.markdown("### Validation Summary")

    quality = pd.DataFrame({
        "Validation Check": [
            "Missing timestamps",
            "Unmapped cities",
            "Duplicate rows removed",
            "Refunds matched to delivered orders",
            "Test orders excluded"
        ],
        "Result": [
            "0",
            "0",
            "3,702",
            "10,005 / 10,005",
            "900"
        ],
        "Status": [
            "Passed",
            "Passed",
            "Completed",
            "Passed",
            "Completed"
        ]
    })

    st.dataframe(
        quality,
        use_container_width=True,
        hide_index=True
    )


# =====================================================
# CFO RECOMMENDATIONS
# =====================================================

st.divider()

section_title(
    "CFO Recommendations",
    "Business actions based on the official analysis."
)

r1, r2 = st.columns(2)

with r1:
    st.markdown("""
    <div class="section-card">
        <h3 style="color:#C5AEFF;">1. Optimise Night Costs</h3>
        <p style="color:#C2BED5;">
            Review rider costs, store operating costs and packaging
            expenses to improve negative night contribution margins.
        </p>
    </div>

    <div class="section-card">
        <h3 style="color:#C5AEFF;">2. Prioritise City Economics</h3>
        <p style="color:#C2BED5;">
            Investigate Hyderabad and Gurugram first because they
            have the weakest night contribution per order.
        </p>
    </div>
    """, unsafe_allow_html=True)

with r2:
    st.markdown("""
    <div class="section-card">
        <h3 style="color:#C5AEFF;">3. Protect Customer Retention</h3>
        <p style="color:#C2BED5;">
            Night customers show strong repeat behaviour.
            Improve the experience while monitoring profitability.
        </p>
    </div>

    <div class="section-card">
        <h3 style="color:#C5AEFF;">4. Validate Promotions</h3>
        <p style="color:#C2BED5;">
            Evaluate the free-delivery experiment against incremental
            contribution margin, not order growth alone.
        </p>
    </div>
    """, unsafe_allow_html=True)


# =====================================================
# METHODOLOGY
# =====================================================

with st.expander("📚 Methodology & Business Definitions"):
    st.markdown("""
    **Night order:** An order placed between 00:00 and 04:59 IST.

    **Since launch:** Orders placed on or after 28 September 2026.

    **Contribution margin:** Net revenue after discounts less rider
    cost, packaging and night store operating costs.

    **Data scope:** Delivered orders are used for order economics.
    Refunds are separate negative rows linked to original orders.

    **Important:** Night store costs include enabled store-nights
    even when there are no orders.
    """)


# =====================================================
# FOOTER
# =====================================================

st.markdown("""
<div class="footer">
    <h3 style="color:#C5AEFF;">🌙 ZIPPTO NIGHT OWL</h3>
    Late-Night Delivery Business Performance Analytics
    <br><br>
    Built with Python, Streamlit and Plotly
    <br>
    Business Intelligence Project | 2026
</div>
""", unsafe_allow_html=True)