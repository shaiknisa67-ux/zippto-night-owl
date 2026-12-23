import streamlit as st

st.set_page_config(
    page_title="Zippto Night Owl | Home",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- PAGE STYLING ----------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: radial-gradient(circle at top, #21183D 0%, #0B0D1B 45%, #090B16 100%);
    color: #F5F3FF;
}

[data-testid="stHeader"] {
    background: transparent;
}

/* Sidebar styling - Streamlit's built-in page links remain enabled */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #141329, #0B0D1B);
    border-right: 1px solid #302B4D;
}

[data-testid="stSidebar"] * {
    color: #E9E4F7;
}

[data-testid="stSidebarNav"] {
    padding: 16px 8px 20px 8px;
}

[data-testid="stSidebarNav"] a {
    border-radius: 10px;
    margin: 4px 0;
    transition: background-color 0.2s ease;
}

[data-testid="stSidebarNav"] a:hover {
    background-color: #292044;
}

[data-testid="stSidebarNav"] a[aria-current="page"] {
    background-color: #30254F;
}

.block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

.hero {
    background: linear-gradient(135deg, #21183D, #15172F, #101426);
    border: 1px solid #39305D;
    border-radius: 28px;
    padding: 75px 35px;
    text-align: center;
    box-shadow: 0 15px 55px rgba(0,0,0,0.3);
}

.hero-tag {
    display: inline-block;
    background: #30254F;
    color: #D5C7FF;
    border: 1px solid #55447D;
    border-radius: 30px;
    padding: 9px 18px;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 2px;
}

.hero h1 {
    font-size: clamp(42px, 7vw, 76px);
    font-weight: 900;
    color: #FFFFFF;
    margin: 28px 0 15px 0;
}

.purple {
    color: #B99AFF;
}

.hero-description {
    color: #C2BED5;
    font-size: 18px;
    line-height: 1.9;
    max-width: 760px;
    margin: 0 auto;
}

.hero-period {
    color: #9289B2;
    font-size: 12px;
    letter-spacing: 1.5px;
    margin-top: 28px;
}

.section-heading {
    font-size: 30px;
    font-weight: 800;
    color: #FFFFFF;
    text-align: center;
    margin-top: 65px;
    margin-bottom: 10px;
}

.section-description {
    color: #AAA5C2;
    text-align: center;
    margin-bottom: 32px;
}

.feature-card {
    background: linear-gradient(145deg, #191B32, #121527);
    border: 1px solid #302B4D;
    border-radius: 18px;
    padding: 26px;
    min-height: 205px;
    transition: 0.3s;
}

.feature-card:hover {
    border-color: #9B7BDF;
    transform: translateY(-4px);
}

.feature-icon {
    font-size: 30px;
}

.feature-card h3 {
    color: #C5AEFF;
    font-size: 19px;
    margin-top: 15px;
}

.feature-card p {
    color: #B8B3CC;
    font-size: 14px;
    line-height: 1.8;
}

.overview-card {
    background: #17192E;
    border: 1px solid #302B4D;
    border-radius: 18px;
    padding: 28px;
    min-height: 180px;
}

.overview-card h3 {
    color: #C5AEFF;
}

.overview-card p {
    color: #B8B3CC;
    line-height: 1.8;
}

.footer {
    text-align: center;
    border-top: 1px solid #292641;
    padding: 35px 10px 10px 10px;
    margin-top: 75px;
    color: #817C9C;
    font-size: 13px;
}

div.stButton > button {
    background: linear-gradient(90deg, #8155D9, #A47AEF);
    color: white;
    border: none;
    border-radius: 12px;
    padding: 17px 25px;
    font-weight: 800;
    font-size: 16px;
    min-height: 55px;
    transition: 0.3s;
}

div.stButton > button:hover {
    background: linear-gradient(90deg, #9A70ED, #B99AFF);
    color: white;
    border: none;
    box-shadow: 0 5px 25px rgba(164,122,239,0.3);
}
</style>
""", unsafe_allow_html=True)

# ---------------- SIDEBAR BRANDING ----------------
# Streamlit automatically displays the page links above this branding.
with st.sidebar:
    st.markdown("## 🌙 Zippto Night Owl")
    st.caption("Business Intelligence Platform")
    st.divider()
    st.markdown("**Project period**")
    st.caption("28 September – 22 November 2026")
    st.caption("All timestamps in Indian Standard Time (IST)")
    st.divider()
    st.caption("Built with Python, Streamlit and Plotly")


# ---------------- HERO SECTION ----------------

st.markdown("""
<div class="hero">
    <div class="hero-tag">🌙 BUSINESS INTELLIGENCE PROJECT</div>
    <h1>Zippto <span class="purple">Night Owl</span></h1>
    <div class="hero-description">
        Are late-night orders making or losing money?
        <br>
        Explore the business performance behind late-night
        food delivery through data-driven insights,
        customer analytics and profitability analysis.
    </div>
    <div class="hero-period">
        OFFICIAL ANALYSIS PERIOD | 28 SEPTEMBER – 22 NOVEMBER 2026
    </div>
</div>
""", unsafe_allow_html=True)


# ---------------- DASHBOARD BUTTON ----------------

st.write("")
st.write("")

left, middle, right = st.columns([1, 1.5, 1])

with middle:
    if st.button(
        "🌙  EXPLORE ANALYTICS DASHBOARD  →",
        type="primary",
        use_container_width=True
    ):
        st.switch_page("pages/2_Analytics_Dashboard.py")


# ---------------- FEATURES SECTION ----------------

st.markdown("""
<div class="section-heading">What This Project Explores</div>
<div class="section-description">
Discover the key business questions behind late-night delivery operations.
</div>
""", unsafe_allow_html=True)

c1, c2, c3 = st.columns(3)

with c1:
    st.markdown("""
    <div class="feature-card">
        <div class="feature-icon">📊</div>
        <h3>Business Performance</h3>
        <p>
        Analyse revenue, order trends and contribution margins
        across daytime and late-night operations.
        </p>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown("""
    <div class="feature-card">
        <div class="feature-icon">🌃</div>
        <h3>Night Economics</h3>
        <p>
        Evaluate late-night operating costs, city performance
        and profitability per delivered order.
        </p>
    </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown("""
    <div class="feature-card">
        <div class="feature-icon">👥</div>
        <h3>Customer Behaviour</h3>
        <p>
        Understand customer retention, repeat purchases,
        refunds and free-delivery experiment results.
        </p>
    </div>
    """, unsafe_allow_html=True)


# ---------------- PROJECT OVERVIEW ----------------

st.markdown("""
<div class="section-heading">Project Overview</div>
<div class="section-description">
From raw delivery data to actionable business recommendations.
</div>
""", unsafe_allow_html=True)

a, b = st.columns(2)

with a:
    st.markdown("""
    <div class="overview-card">
        <h3>🎯 Business Objective</h3>
        <p>
        Determine whether late-night delivery operations
        generate sustainable contribution margin, identify
        underperforming cities and recommend improvements.
        </p>
    </div>
    """, unsafe_allow_html=True)

with b:
    st.markdown("""
    <div class="overview-card">
        <h3>🛠️ Technology Stack</h3>
        <p>
        Python · Pandas · NumPy · SQL · Streamlit · Plotly ·
        SciPy · Statsmodels
        </p>
        <p>Data analysis, statistical validation and interactive visualisation.</p>
    </div>
    """, unsafe_allow_html=True)


# ---------------- FOOTER ----------------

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