
import streamlit as st

st.set_page_config(
    page_title="Zippto Night Owl",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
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

[data-testid="stSidebarNav"] span {
    font-weight: 600;
}

[data-testid="stSidebarNav"] a:hover {
    background-color: #292044;
    border-radius: 10px;
}

[data-testid="stSidebarNav"] a[aria-current="page"] {
    background-color: #30254F;
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div style="text-align:center; padding:12px;">
    <h2 style="color:#C5AEFF;">🌙 ZIPPTO NIGHT OWL</h2>
    <p style="color:#9690AE; font-size:13px;">
        Business Intelligence Platform
    </p>
</div>
""", unsafe_allow_html=True)

st.switch_page("pages/1_Landing_Page.py")
