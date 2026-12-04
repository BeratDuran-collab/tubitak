import streamlit as st

def apply_theme():
    st.markdown("""
    <style>
    .stApp{background:#0f1117;color:#f3f4f6}
    .block-container{max-width:1600px;padding-top:1.2rem}
    [data-testid="stSidebar"]{background:#171923;border-right:1px solid #9333ea}
    [data-testid="stVerticalBlockBorderWrapper"]{border:1px solid #9333ea!important;border-radius:14px}
    .sn-banner{display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap;
      border:1.5px solid #9333ea;border-radius:16px;padding:16px 20px;margin-bottom:18px;
      background:#171923;box-shadow:0 8px 26px #9333ea22}
    .sn-title{font-size:1.8rem;font-weight:800;margin:0}
    .sn-desc{color:#b8b8c7;margin:0}
    </style>""", unsafe_allow_html=True)
