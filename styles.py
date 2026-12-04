import streamlit as st

def apply_theme():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&family=Manrope:wght@300;400;500;600&display=swap');
    :root{--bg:#08090b;--panel:#101216;--panel2:#15181d;--line:#30343b;--silver:#d8dce2;--muted:#9299a3}
    html,body,[class*="css"]{font-family:'Manrope','Inter',sans-serif;font-weight:400;letter-spacing:.012em}
    .stApp{background:radial-gradient(ellipse at 50% -18%,#272b32 0%,#111317 34%,#08090b 75%);color:#e7e9ed}
    .block-container{max-width:1680px;padding-top:1.15rem;padding-bottom:3rem}
    [data-testid="stSidebar"]{background:linear-gradient(180deg,#111317,#090a0c 80%);border-right:1px solid #343941}
    [data-testid="stSidebar"] *{font-weight:400}
    [data-testid="stSidebar"] [data-testid="stRadio"] label{padding:8px 10px;border-radius:9px}
    .sn-banner{display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap;
      border:1px solid #555b64;border-radius:5px;padding:20px 24px;margin-bottom:18px;
      background:linear-gradient(135deg,#1b1e23 0%,#0b0c0e 52%,#20242a 100%);
      box-shadow:inset 0 1px 0 #ffffff18,0 14px 42px #0009}
    .sn-title{font-size:1.65rem;font-weight:400;letter-spacing:.19em;margin:0;color:#f0f1f3}
    .sn-desc{color:#aeb4bd;margin:5px 0 0;font-weight:300;letter-spacing:.035em}
    [data-testid="stVerticalBlockBorderWrapper"],[data-testid="stPopover"]{border:1px solid #383d45!important;border-radius:8px}
    div[data-testid="stMetric"]{background:linear-gradient(145deg,#181b20,#0d0f12);border:1px solid #333840;padding:12px;border-radius:6px}
    .stButton>button,.stDownloadButton>button{background:linear-gradient(135deg,#d9dde2,#858c96);color:#101216;border:1px solid #f1f2f4;border-radius:4px;font-weight:600}
    .stButton>button:hover,.stDownloadButton>button:hover{border-color:#fff;background:linear-gradient(135deg,#fff,#aeb4bd);color:#050607}
    .stTextInput input,.stNumberInput input,.stSelectbox>div>div,.stTextArea textarea{background:#101317;color:#eceff2;border:1px solid #414750;border-radius:4px}
    hr{border-color:#343941}
    h1,h2,h3{font-weight:400!important;letter-spacing:.035em}
    p,small{font-weight:300}
    [data-testid="stHeader"]{background:transparent}
    </style>""", unsafe_allow_html=True)
