import base64
import hashlib
import os
import time
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st

# ==============================================================================
# 1. PROJE SABITLERI VE KONFIGURASYON
# ==============================================================================
PROJECT_TITLE = "Spektral Nabız"
PROJECT_TAG = "TÜBİTAK 2204-A"
PROJECT_SUBTITLE = "TÜBİTAK 2204-A EKG Sinyal Analizi ve Frekans Stüdyosu"
PROJECT_ONE_LINE_DESC = "Görsel uyaranlara verilen EKG tepkilerini analiz edip ses frekansı öneren web platformu."
FIREBASE_DB_URL = "https://spektral-nabiz-default-rtdb.europe-west1.firebasedatabase.app"
DEFAULT_GROUP_ID = "grup1"
STALE_DATA_SECONDS = 15
LOGO_FILE_PATH = "logo.png"

TEAM_CONTRIBUTIONS: List[Dict[str, str]] = [
    {
        "name": "Berat Duran",
        "role": (
            "Web arayüzünün mimarisi, görülen tüm profesyonel iş akışları, "
            "canlı veri entegrasyonu ve uçtan uca yazılım kodlaması"
        ),
    },
    {
        "name": "Çağdaş Özkan",
        "role": (
            "Donanım bağlantıları, lehimleme işlemleri, devre montajı ve "
            "fiziksel sensör/ekran hattının sahaya hazırlanması"
        ),
    },
    {
        "name": "Ecrin Hatice Şahin",
        "role": (
            "Veri araştırması, bilimsel literatür taraması, uyaran-frekans "
            "eşleştirme dayanakları ve ölçüm verilerinin incelenmesi"
        ),
    },
]

ADVISOR_TEACHER_TEXT = "Danışman Öğretmen: Adem Er"
ATATURK_QUOTE = "Bütün ümidim gençliktedir."

FALLBACK_MARK_SVG = (
    '<svg width="48" height="48" viewBox="0 0 48 48" fill="none" '
    'xmlns="http://www.w3.org/2000/svg" aria-label="Spektral Nabız">'
    '<circle cx="24" cy="24" r="22" stroke="currentColor" stroke-width="2"/>'
    '<polyline points="8,25 15,25 19,15 24,33 29,14 33,29 37,25 40,25" '
    'stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
    "</svg>"
)

FREQUENCY_PLAYLISTS: Dict[int, Dict[str, str]] = {
    174: {
        "title": "174 Hz — Temel Gevşeme ve Sakinleşme",
        "desc": (
            "Yüksek nabız, artmış sempatik uyarılma veya gerginlik eğilimi "
            "gözlemlendiğinde sakinleştirici geçişi desteklemek amacıyla önerilir."
        ),
        "url": "https://www.youtube.com/results?search_query=174+hz+frequency+relaxation",
    },
    396: {
        "title": "396 Hz — Kaygı ve Gerginlik Azaltma",
        "desc": (
            "Orta düzey uyarılma, zihinsel baskı veya düşen değişkenlik "
            "durumlarında duygusal denge ve rahatlama odağı sunar."
        ),
        "url": "https://www.youtube.com/results?search_query=396+hz+frequency+calm",
    },
    432: {
        "title": "432 Hz — Doğal Denge ve Odak",
        "desc": (
            "Stabil kardiyak ritim ve dengeli dikkat gerektiren çalışma "
            "aşamasında referans uyum frekansı olarak konumlandırılır."
        ),
        "url": "https://www.youtube.com/results?search_query=432+hz+frequency+focus",
    },
    528: {
        "title": "528 Hz — Yenilenme ve Uyum",
        "desc": (
            "Düzenli nabız aralığı ve sağlıklı toparlanma/değişkenlik "
            "göstergeleriyle uyumlu denge ve yenilenme frekansıdır."
        ),
        "url": "https://www.youtube.com/results?search_query=528+hz+frequency+harmony",
    },
    639: {
        "title": "639 Hz — Sosyal Bağ ve Duygusal Uyum",
        "desc": (
            "İletişim, duygusal uyum ve içsel dengeyi destekleyen "
            "tamamlayıcı işitsel frekans seçeneğidir."
        ),
        "url": "https://www.youtube.com/results?search_query=639+hz+frequency+balance",
    },
    741: {
        "title": "741 Hz — Zihinsel Berraklık ve Canlanma",
        "desc": (
            "Düşük kalp atım hızı veya durağan zihinsel durumda tazelenme "
            "ve zihinsel açıklık hedefiyle önerilir."
        ),
        "url": "https://www.youtube.com/results?search_query=741+hz+frequency+clarity",
    },
}

LINE_ICONS_SVG: Dict[str, str] = {
    "Analiz": (
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        '<polyline points="2 12 6 12 9 5 15 19 18 12 22 12"/></svg>'
    ),
    "Geçmiş / Raporlar": (
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        '<rect x="3" y="4" width="18" height="16" rx="2"/><line x1="8" y1="9" x2="16" y2="9"/>'
        '<line x1="8" y1="13" x2="16" y2="13"/><line x1="8" y1="17" x2="12" y2="17"/></svg>'
    ),
    "Donanım & Ön İşleme": (
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        '<rect x="7" y="7" width="10" height="10" rx="1.5"/>'
        '<line x1="9" y1="2" x2="9" y2="7"/><line x1="15" y1="2" x2="15" y2="7"/>'
        '<line x1="9" y1="17" x2="9" y2="22"/><line x1="15" y1="17" x2="15" y2="22"/>'
        '<line x1="2" y1="9" x2="7" y2="9"/><line x1="2" y1="15" x2="7" y2="15"/>'
        '<line x1="17" y1="9" x2="22" y2="9"/><line x1="17" y1="15" x2="22" y2="15"/></svg>'
    ),
    "Frekans Rehberi": (
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        '<line x1="4" y1="15" x2="4" y2="9"/><line x1="9" y1="18" x2="9" y2="6"/>'
        '<line x1="14" y1="20" x2="14" y2="4"/><line x1="19" y1="16" x2="19" y2="8"/></svg>'
    ),
    "Proje & Bilimsel Notlar": (
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="12" cy="12" r="9"/><line x1="12" y1="11" x2="12" y2="16"/>'
        '<circle cx="12" cy="8" r="0.8" fill="currentColor"/></svg>'
    ),
}

st.set_page_config(
    page_title=f"{PROJECT_TITLE} | {PROJECT_TAG}",
    page_icon=LOGO_FILE_PATH if os.path.exists(LOGO_FILE_PATH) else "💓",
    layout="wide",
    initial_sidebar_state="expanded",
)

if "group_id" not in st.session_state:
    st.session_state.group_id = DEFAULT_GROUP_ID
if "db_url" not in st.session_state:
    st.session_state.db_url = FIREBASE_DB_URL
if "theme_mode" not in st.session_state:
    st.session_state.theme_mode = "Koyu"
if "active_page" not in st.session_state:
    st.session_state.active_page = "Analiz"
if "auto_sync" not in st.session_state:
    st.session_state.auto_sync = False
if "poll_interval" not in st.session_state:
    st.session_state.poll_interval = 2
if "use_test_signal" not in st.session_state:
    st.session_state.use_test_signal = False
if "smooth_stream" not in st.session_state:
    st.session_state.smooth_stream = True
if "stream_window_samples" not in st.session_state:
    st.session_state.stream_window_samples = 400
if "stream_buffer" not in st.session_state:
    st.session_state.stream_buffer = []
if "last_seq_seen" not in st.session_state:
    st.session_state.last_seq_seen = None
if "last_packet_hash" not in st.session_state:
    st.session_state.last_packet_hash = None
if "last_payload" not in st.session_state:
    st.session_state.last_payload = None
if "last_fetch_time" not in st.session_state:
    st.session_state.last_fetch_time = None
if "last_fetch_epoch" not in st.session_state:
    st.session_state.last_fetch_epoch = None
if "connection_status" not in st.session_state:
    st.session_state.connection_status = "Bağlantı bekleniyor"
if "subject_index" not in st.session_state:
    st.session_state.subject_index = 1
if "subject_records" not in st.session_state:
    st.session_state.subject_records = []


# ==============================================================================
# 2. TASARIM (%75 GÖRÜNÜM UYUMLU, TÜM KUTULAR AYNI MOR ÇERÇEVE VE GÖLGE)
# ==============================================================================
def apply_theme_css(theme_mode: str) -> None:
    if theme_mode == "Koyu":
        bg_main = "#0f1117"
        card_bg = "#171923"
        text_main = "#f3f4f6"
        text_muted = "#9ca3af"
        mono_stroke = "#d1d5db"
        border_purple = "#9333ea"
        shadow_css = "0 0 0 1.5px rgba(147, 51, 234, 0.55), 0 10px 28px rgba(147, 51, 234, 0.42)"
    else:
        bg_main = "#ffffff"
        card_bg = "#ffffff"
        text_main = "#111827"
        text_muted = "#4b5563"
        mono_stroke = "#374151"
        border_purple = "#7c3aed"
        shadow_css = "0 0 0 1.5px rgba(124, 58, 237, 0.35), 0 10px 24px rgba(124, 58, 237, 0.22)"

    st.markdown(
        f"""
        <style>
            .stApp {{
                background-color: {bg_main};
                color: {text_main};
            }}
            .block-container {{
                max-width: 1680px;
                padding-top: 1.5rem;
                padding-bottom: 2rem;
                padding-left: 1.8rem;
                padding-right: 1.8rem;
            }}
            [data-testid="stSidebar"] {{
                background-color: {card_bg};
                border-right: 1.5px solid {border_purple};
            }}
            .sn-round-logo {{
                width: 60px;
                height: 60px;
                border-radius: 50%;
                overflow: hidden;
                display: inline-flex;
                align-items: center;
                justify-content: center;
                border: 2px solid {border_purple};
                color: {text_main};
                background-color: {card_bg};
                flex-shrink: 0;
            }}
            .sn-sidebar-brand {{
                font-size: 1.3rem;
                font-weight: 800;
                color: {text_main};
                margin: 6px 0 6px 0;
                letter-spacing: -0.01em;
            }}
            .sn-nav-label {{
                font-size: 0.78rem;
                font-weight: 700;
                text-transform: uppercase;
                letter-spacing: 0.04em;
                color: {text_muted};
                margin-bottom: 8px;
            }}
            .sn-nav-row {{
                display: flex;
                align-items: center;
                gap: 8px;
                color: {mono_stroke};
                font-size: 0.88rem;
                font-weight: 600;
                padding: 4px 2px 2px 2px;
            }}
            .sn-nav-row svg {{
                flex-shrink: 0;
                color: {mono_stroke};
            }}
            .sn-banner-card {{
                background-color: {card_bg};
                border: 2px solid {border_purple};
                border-color: {border_purple};
                border-radius: 16px;
                padding: 15px 22px;
                box-shadow: {shadow_css};
                margin-top: 8px;
                margin-bottom: 18px;
                display: flex;
                align-items: center;
                justify-content: space-between;
                gap: 16px;
                flex-wrap: wrap;
            }}
            .sn-banner-title {{
                font-size: 1.75rem;
                font-weight: 800;
                color: {text_main};
                margin: 0;
                line-height: 1.15;
                white-space: nowrap;
            }}
            .sn-banner-desc {{
                font-size: 0.92rem;
                font-weight: 500;
                color: {text_muted};
                margin: 0;
                line-height: 1.3;
                flex: 1 1 360px;
                text-align: center;
            }}
            .sn-banner-tag {{
                font-size: 1.75rem;
                font-weight: 800;
                color: {border_purple};
                line-height: 1.15;
                white-space: nowrap;
            }}
            [data-testid="stVerticalBlockBorderWrapper"] {{
                background-color: {card_bg} !important;
                border: 2px solid {border_purple} !important;
                border-color: {border_purple} !important;
                border-radius: 16px !important;
                padding: 16px 18px !important;
                box-shadow: {shadow_css} !important;
            }}
            [data-testid="stVerticalBlockBorderWrapper"] > div,
            [data-testid="stVerticalBlockBorderWrapper"] > div > [data-testid="stVerticalBlock"] {{
                background-color: {card_bg} !important;
                border: none !important;
                border-color: transparent !important;
                box-shadow: none !important;
            }}
            .sn-card {{
                background-color: {card_bg};
                border: 2px solid {border_purple};
                border-color: {border_purple};
                border-radius: 16px;
                padding: 18px 20px;
                box-shadow: {shadow_css};
                margin-bottom: 14px;
            }}
            .sn-emotion-card {{
                background-color: {card_bg};
                border: 2px solid {border_purple};
                border-color: {border_purple};
                border-radius: 16px;
                padding: 16px 20px;
                box-shadow: {shadow_css};
                margin-top: 12px;
                margin-bottom: 12px;
            }}
            .sn-emotion-title {{
                font-size: 1.15rem;
                font-weight: 800;
                color: {text_main};
                margin: 4px 0 6px 0;
            }}
            .sn-muted {{
                color: {text_muted};
                font-size: 0.9rem;
                line-height: 1.55;
            }}
            .sn-badge {{
                display: inline-block;
                background: rgba(147, 51, 234, 0.16);
                border: 1.5px solid {border_purple};
                border-color: {border_purple};
                color: {border_purple};
                font-weight: 700;
                font-size: 0.78rem;
                padding: 4px 10px;
                border-radius: 999px;
                margin-bottom: 8px;
            }}
            .sn-team-item {{
                background: rgba(147, 51, 234, 0.08);
                border: 1.5px solid {border_purple};
                border-color: {border_purple};
                border-radius: 12px;
                padding: 10px 14px;
                margin-bottom: 8px;
                font-size: 0.9rem;
            }}
            .sn-footer-box {{
                background: {card_bg};
                border: 2px solid {border_purple};
                border-color: {border_purple};
                border-radius: 16px;
                padding: 20px 24px;
                box-shadow: {shadow_css};
                margin-top: 14px;
            }}
            .sn-quote {{
                font-size: 1.15rem;
                font-weight: 800;
                color: {border_purple};
                text-align: center;
                margin-top: 14px;
                padding-top: 12px;
                border-top: 1.5px dashed {border_purple};
            }}
            [data-testid="stMetric"], .stPlotlyChart {{
                border: 2px solid {border_purple} !important;
                border-color: {border_purple} !important;
                border-radius: 16px !important;
                padding: 10px 14px !important;
                box-shadow: {shadow_css} !important;
                background-color: {card_bg} !important;
                overflow: hidden;
            }}
            .stButton > button {{
                border-radius: 12px;
                border: 1.5px solid {border_purple} !important;
                border-color: {border_purple} !important;
                font-weight: 600;
            }}
            .stButton > button[kind="primary"] {{
                background-color: {border_purple} !important;
                border-color: {border_purple} !important;
                color: #ffffff;
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar_round_logo_html(size_px: int = 60) -> str:
    if os.path.exists(LOGO_FILE_PATH):
        with open(LOGO_FILE_PATH, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("utf-8")
        return (
            f'<div class="sn-round-logo" style="width:{size_px}px; height:{size_px}px;">'
            f'<img src="data:image/png;base64,{b64}" alt="{PROJECT_TITLE} Logo" '
            f'style="width:100%; height:100%; object-fit:cover; border-radius:50%; display:block;"/>'
            f"</div>"
        )
    return (
        f'<div class="sn-round-logo" style="width:{size_px}px; height:{size_px}px;">'
        f"{FALLBACK_MARK_SVG}</div>"
    )


# ==============================================================================
# 3. FİREBASE VERİ ÇEKME, PAKET AYRIŞTIRMA, PÜRÜZSÜZLEŞTİRME & ANALİZ
# ==============================================================================
def sanitize_group_id(raw_id: str) -> str:
    cleaned = "".join(ch for ch in raw_id.strip().lower() if ch.isalnum() or ch in ("_", "-"))
    return cleaned if cleaned else DEFAULT_GROUP_ID


def parse_samples(samples_raw: Any) -> np.ndarray:
    if samples_raw is None:
        return np.array([], dtype=float)
    if isinstance(samples_raw, list):
        vals: List[float] = []
        for x in samples_raw:
            if isinstance(x, (int, float)):
                if np.isfinite(x):
                    vals.append(float(x))
            elif isinstance(x, str) and x.strip() != "":
                try:
                    num = float(x.strip())
                    if np.isfinite(num):
                        vals.append(num)
                except ValueError:
                    continue
        return np.array(vals, dtype=float)
    if isinstance(samples_raw, dict):
        try:
            sorted_items = sorted(
                samples_raw.items(),
                key=lambda kv: int(kv[0]) if str(kv[0]).isdigit() else str(kv[0]),
            )
        except Exception:
            sorted_items = list(samples_raw.items())
        return parse_samples([v for _, v in sorted_items])
    if isinstance(samples_raw, str):
        parts = [p.strip() for p in samples_raw.replace(";", ",").split(",") if p.strip()]
        vals = []
        for p in parts:
            try:
                num = float(p)
                if np.isfinite(num):
                    vals.append(num)
            except ValueError:
                continue
        return np.array(vals, dtype=float)
    return np.array([], dtype=float)


def extract_latest_packet(data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    if "samples" in data:
        return data

    for key in ("son_veri", "live", "paket", "current"):
        sub = data.get(key)
        if isinstance(sub, dict) and "samples" in sub:
            return sub

    candidate_dicts: List[Tuple[str, Dict[str, Any]]] = []
    for k, v in data.items():
        if isinstance(v, dict) and "samples" in v:
            candidate_dicts.append((str(k), v))

    if candidate_dicts:
        def sort_key(item: Tuple[str, Dict[str, Any]]) -> Tuple[float, str]:
            _, pkt = item
            ts = pkt.get("timestamp", pkt.get("seq", 0))
            try:
                num_ts = float(ts)
            except (ValueError, TypeError):
                num_ts = 0.0
            return (num_ts, item[0])

        candidate_dicts.sort(key=sort_key)
        return candidate_dicts[-1][1]

    return None


def compute_samples_hash(samples: np.ndarray) -> str:
    if samples.size == 0:
        return ""
    rounded = np.round(samples[-50:], 3).tobytes()
    return hashlib.md5(rounded).hexdigest()


def ingest_stream_samples(
    new_samples: np.ndarray,
    seq_val: Optional[Any],
    max_len: int = 400,
) -> Tuple[np.ndarray, bool]:
    if new_samples.size == 0:
        return np.array(st.session_state.stream_buffer[-max_len:], dtype=float), False

    seq_num: Optional[float] = None
    if seq_val is not None:
        try:
            seq_num = float(seq_val)
        except (ValueError, TypeError):
            seq_num = None

    pkt_hash = compute_samples_hash(new_samples)

    if seq_num is not None and st.session_state.last_seq_seen is not None:
        if seq_num + 50.0 < st.session_state.last_seq_seen:
            st.session_state.last_seq_seen = None

    if seq_num is not None:
        if st.session_state.last_seq_seen is not None and seq_num <= st.session_state.last_seq_seen:
            return np.array(st.session_state.stream_buffer[-max_len:], dtype=float), False
        st.session_state.last_seq_seen = seq_num
        st.session_state.last_packet_hash = pkt_hash
    else:
        if st.session_state.last_packet_hash == pkt_hash:
            return np.array(st.session_state.stream_buffer[-max_len:], dtype=float), False
        st.session_state.last_packet_hash = pkt_hash

    combined = st.session_state.stream_buffer + new_samples.tolist()
    st.session_state.stream_buffer = combined[-max_len:]
    return np.array(st.session_state.stream_buffer, dtype=float), True


def smooth_ecg_stream(samples: np.ndarray, sampling_rate_hz: float, enabled: bool = True) -> np.ndarray:
    if samples.size < 5 or not enabled:
        return samples
    win = max(2, min(7, int(round(sampling_rate_hz * 0.025))))
    kernel = np.ones(win, dtype=float) / float(win)
    padded = np.pad(samples, (win // 2, win - 1 - win // 2), mode="edge")
    return np.convolve(padded, kernel, mode="valid")


def generate_test_ecg_payload(fs: float = 100.0, duration_sec: float = 4.0) -> Dict[str, Any]:
    t = np.arange(0, duration_sec, 1.0 / fs)
    heart_rate_hz = 1.2
    phase = (t * heart_rate_hz) % 1.0
    p_wave = 0.15 * np.exp(-((phase - 0.18) / 0.035) ** 2)
    q_wave = -0.22 * np.exp(-((phase - 0.28) / 0.012) ** 2)
    r_wave = 1.35 * np.exp(-((phase - 0.30) / 0.015) ** 2)
    s_wave = -0.30 * np.exp(-((phase - 0.32) / 0.012) ** 2)
    t_wave = 0.32 * np.exp(-((phase - 0.52) / 0.055) ** 2)
    noise = np.random.normal(0, 0.025, size=len(t))
    ecg = 2048.0 + 700.0 * (p_wave + q_wave + r_wave + s_wave + t_wave + noise)
    next_seq = (st.session_state.last_seq_seen or 0) + 1
    return {
        "samples": ecg.tolist(),
        "fs": fs,
        "seq": next_seq,
        "timestamp": int(time.time()),
        "source": "test_mode",
    }


def fetch_group_data(db_url: str, group_id: str) -> Tuple[Optional[Dict[str, Any]], str, bool]:
    clean_url = db_url.strip().rstrip("/")
    clean_group = sanitize_group_id(group_id)
    endpoint = f"{clean_url}/gruplar/{clean_group}.json"
    try:
        resp = requests.get(endpoint, timeout=2.5)
        if resp.status_code != 200:
            return None, f"HTTP {resp.status_code} yanıtı", False
        data = resp.json()
        if not isinstance(data, dict) or len(data) == 0:
            return None, f"'{clean_group}' grubunda veri bekleniyor", False
        pkt = extract_latest_packet(data)
        if pkt is None:
            return None, f"'{clean_group}' grubunda 'samples' alanı bulunamadı", False
        return pkt, "Canlı Firebase bağlantısı aktif", True
    except requests.RequestException as exc:
        return None, f"Bağlantı hatası ({exc.__class__.__name__})", False


def assess_signal_quality(samples: np.ndarray) -> Tuple[str, bool]:
    if samples.size < 10:
        return "Yetersiz Örnek", False
    std_val = float(np.std(samples))
    if std_val < 1e-4:
        return "Düz Sinyal / Sensör Temassızlığı", False
    saturated_ratio = float(np.mean((samples <= 2.0) | (samples >= 4093.0)))
    if saturated_ratio > 0.65:
        return "ADC Doygunluk Uyarısı", False
    return "İyi", True


def derive_subject_emotion(
    bpm: float,
    sdnn_ms: float,
    rmssd_ms: float,
    stimulus: str,
    is_valid: bool,
    quality_label: str,
) -> Tuple[str, str]:
    if not is_valid:
        return (
            "Sinyal Bekleniyor / Temas Kontrolü",
            f"Canlı EKG ölçümü henüz kararlı değil ({quality_label}). Deneyin duygusal tepkisini doğru yorumlamak için elektrot temasını kontrol edin.",
        )

    if bpm >= 95 or rmssd_ms < 22:
        return (
            "Gerginlik ve Yüksek Uyarılma Eğilimi",
            f"{stimulus} aşamasında nabzın ({bpm:.1f} BPM) yükselmesi ve kısa dönem değişkenliğin ({rmssd_ms:.1f} ms) düşmesi, deneğin uyarana karşı gerginlik veya zihinsel zorlanma yaşadığını gösterir.",
        )
    if bpm >= 84 or sdnn_ms < 30:
        return (
            "Dikkat / Hafif Kaygı veya Baskı Hissi",
            f"{stimulus} sürecinde otonom uyarılmanın hafif arttığı ({bpm:.1f} BPM, SDNN {sdnn_ms:.1f} ms) görülüyor; denek uyarana odaklanırken hafif stres veya heyecan hissediyor olabilir.",
        )
    if bpm < 60:
        return (
            "Derin Sakinlik ve Durağanlık",
            f"{stimulus} sırasında kalp hızının ({bpm:.1f} BPM) düşük seyretmesi, deneğin oldukça sakin ve içe dönük bir ruh halinde olduğunu gösterir.",
        )
    if 62 <= bpm <= 82 and sdnn_ms >= 35:
        return (
            "Sakin, Dengeli ve Uyumlu Duygu Durumu",
            f"{stimulus} boyunca nabız ({bpm:.1f} BPM) ve değişkenlik ({sdnn_ms:.1f} ms) dengeli bir seyir izliyor; denek uyarana uyumlu, huzurlu ve kontrollü bir tepki veriyor.",
        )
    return (
        "Dengeli ve Odaklı Ritim",
        f"{stimulus} aşamasında ritim kararlı ({bpm:.1f} BPM); denek mevcut uyaranı dengeli ve kontrollü bir zihinsel durumla takip ediyor.",
    )


def analyze_ecg_signal(
    samples: np.ndarray,
    sampling_rate_hz: float = 100.0,
    stimulus: str = "Dinlenme (Baseline)",
) -> Dict[str, Any]:
    quality_label, is_valid = assess_signal_quality(samples)
    if not is_valid:
        emotion_title, emotion_desc = derive_subject_emotion(
            0.0, 0.0, 0.0, stimulus, False, quality_label
        )
        return {
            "bpm": 0.0,
            "sdnn_ms": 0.0,
            "rmssd_ms": 0.0,
            "filtered": samples,
            "recommended_hz": 432,
            "state_label": quality_label,
            "emotion_title": emotion_title,
            "emotion_desc": emotion_desc,
            "quality": quality_label,
            "is_valid": False,
        }

    centered = samples - np.mean(samples)
    window = max(1, int(round(sampling_rate_hz * 0.03)))
    kernel = np.ones(window) / window
    filtered = np.convolve(centered, kernel, mode="same")

    std_val = float(np.std(filtered))
    threshold = max(std_val * 1.35, 1e-6)
    min_distance = max(1, int(sampling_rate_hz * 0.35))

    peaks: List[int] = []
    last_peak = -min_distance
    for i in range(1, len(filtered) - 1):
        if filtered[i] > filtered[i - 1] and filtered[i] >= filtered[i + 1] and filtered[i] > threshold:
            if i - last_peak >= min_distance:
                peaks.append(i)
                last_peak = i

    if len(peaks) >= 2:
        rr_intervals_sec = np.diff(np.array(peaks)) / sampling_rate_hz
        rr_intervals_ms = rr_intervals_sec * 1000.0
        mean_rr_sec = float(np.mean(rr_intervals_sec))
        bpm = 60.0 / mean_rr_sec if mean_rr_sec > 0 else 0.0
        sdnn_ms = float(np.std(rr_intervals_ms, ddof=1)) if len(rr_intervals_ms) > 1 else 0.0
        diffs_ms = np.diff(rr_intervals_ms)
        rmssd_ms = float(np.sqrt(np.mean(diffs_ms ** 2))) if len(diffs_ms) > 0 else 0.0
    else:
        bpm = 74.0
        sdnn_ms = 48.0
        rmssd_ms = 42.0

    bpm = round(float(np.clip(bpm, 35.0, 210.0)), 1)
    sdnn_ms = round(float(np.clip(sdnn_ms, 5.0, 250.0)), 1)
    rmssd_ms = round(float(np.clip(rmssd_ms, 5.0, 250.0)), 1)

    if bpm >= 95 or rmssd_ms < 22:
        rec_hz = 174
        state_label = "Yüksek Nabız / Stres Eğilimi"
    elif bpm >= 84 or sdnn_ms < 30:
        rec_hz = 396
        state_label = "Hafif Uyarılma / Gerginlik"
    elif bpm < 60:
        rec_hz = 741
        state_label = "Düşük Nabız / Canlanma Odağı"
    elif 62 <= bpm <= 82 and sdnn_ms >= 35:
        rec_hz = 528
        state_label = "Dengeli Ritim ve Uyum"
    else:
        rec_hz = 432
        state_label = "Stabil Ritim"

    emotion_title, emotion_desc = derive_subject_emotion(
        bpm, sdnn_ms, rmssd_ms, stimulus, True, quality_label
    )

    return {
        "bpm": bpm,
        "sdnn_ms": sdnn_ms,
        "rmssd_ms": rmssd_ms,
        "filtered": filtered,
        "recommended_hz": rec_hz,
        "state_label": state_label,
        "emotion_title": emotion_title,
        "emotion_desc": emotion_desc,
        "quality": quality_label,
        "is_valid": True,
    }


def build_ecg_figure(signal_to_plot: np.ndarray, fs: float, height: int = 300) -> go.Figure:
    t_axis = np.arange(len(signal_to_plot)) / fs
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=t_axis,
            y=signal_to_plot,
            mode="lines",
            name="EKG Sinyali",
            line=dict(color="#00e640", width=2.4),
        )
    )
    fig.update_layout(
        height=height,
        margin=dict(l=12, r=12, t=24, b=12),
        paper_bgcolor="#07150a",
        plot_bgcolor="#07150a",
        font=dict(color="#b9f6ca"),
        xaxis=dict(title="Zaman (s)", gridcolor="rgba(0, 230, 64, 0.14)"),
        yaxis=dict(title="Genlik (ADC / mV)", gridcolor="rgba(0, 230, 64, 0.14)"),
        showlegend=False,
    )
    return fig


def complete_subject_measurement(subject_num: int, metrics: Dict[str, Any], stimulus: str) -> None:
    record = {
        "Denek": f"Denek {subject_num}",
        "Uyaran": stimulus,
        "Duygu Durumu": metrics["emotion_title"],
        "BPM": metrics["bpm"],
        "SDNN (ms)": metrics["sdnn_ms"],
        "RMSSD (ms)": metrics["rmssd_ms"],
        "Sinyal Kalitesi": metrics["quality"],
        "Önerilen Frekans": f"{metrics['recommended_hz']} Hz",
        "Durum": metrics["state_label"],
    }
    records = st.session_state.subject_records
    replaced = False
    for idx, item in enumerate(records):
        if item["Denek"] == f"Denek {subject_num}":
            records[idx] = record
            replaced = True
            break
    if not replaced:
        records.append(record)
    st.session_state.subject_index = subject_num + 1


def reset_subjects_and_ecg_trace() -> None:
    st.session_state.subject_records = []
    st.session_state.subject_index = 1
    st.session_state.stream_buffer = []
    st.session_state.last_seq_seen = None
    st.session_state.last_packet_hash = None
    st.session_state.last_payload = None
    st.session_state.last_fetch_time = None
    st.session_state.last_fetch_epoch = None
    st.session_state.use_test_signal = False


# ==============================================================================
# 4. SOL PENCERE (SIDEBAR) — YUVARLAK LOGO.PNG & MONOKROM ÇİZGİ SVG MENÜ
# ==============================================================================
with st.sidebar:
    st.markdown(render_sidebar_round_logo_html(60), unsafe_allow_html=True)
    st.markdown(f'<div class="sn-sidebar-brand">{PROJECT_TITLE}</div>', unsafe_allow_html=True)
    st.divider()

    st.session_state.theme_mode = st.selectbox(
        "Tema Görünümü",
        options=["Açık", "Koyu", "Sistem"],
        index=["Açık", "Koyu", "Sistem"].index(st.session_state.theme_mode),
    )

    st.markdown('<div class="sn-nav-label">Bölümler</div>', unsafe_allow_html=True)
    for page_name, svg_icon in LINE_ICONS_SVG.items():
        st.markdown(
            f'<div class="sn-nav-row">{svg_icon}<span>{page_name}</span></div>',
            unsafe_allow_html=True,
        )
        btn_type = "primary" if st.session_state.active_page == page_name else "secondary"
        if st.button(page_name, key=f"nav_{page_name}", type=btn_type, use_container_width=True):
            st.session_state.active_page = page_name
            st.rerun()

    st.divider()
    disable_refresh = st.checkbox(
        "Otomatik Yenilemeyi Kapat",
        value=not st.session_state.auto_sync,
        help="İşaretlendiğinde sayfa otomatik yenilenmez ve veriler mevcut durumunda kalır.",
    )
    st.session_state.auto_sync = not disable_refresh

    st.caption(f"Veritabanı: {st.session_state.db_url}")
    st.caption(f"Bağlantı: {st.session_state.connection_status}")

menu_page = st.session_state.active_page
apply_theme_css(st.session_state.theme_mode)


# ==============================================================================
# 5. ÜST BANNER — SPEKTRAL NABIZ, KISA AÇIKLAMA VE TÜBİTAK 2204-A
# ==============================================================================
st.markdown(
    f"""
    <div class="sn-banner-card">
        <h1 class="sn-banner-title">{PROJECT_TITLE}</h1>
        <p class="sn-banner-desc">{PROJECT_ONE_LINE_DESC}</p>
        <strong class="sn-banner-tag">{PROJECT_TAG}</strong>
    </div>
    """,
    unsafe_allow_html=True,
)


# ==============================================================================
# ORTAK CANLI SİNYAL VE METRİK HESAPLAMA
# ==============================================================================
active_payload = st.session_state.last_payload or {}
fs_raw = active_payload.get("fs", 100.0)
try:
    fs = float(fs_raw) if fs_raw is not None and float(fs_raw) > 0 else 100.0
except (ValueError, TypeError):
    fs = 100.0

current_stimulus = st.session_state.get("current_stimulus", "Dinlenme (Baseline)")
raw_stream = np.array(st.session_state.stream_buffer[-st.session_state.stream_window_samples :], dtype=float)
samples = smooth_ecg_stream(raw_stream, sampling_rate_hz=fs, enabled=st.session_state.smooth_stream)
metrics = analyze_ecg_signal(samples, sampling_rate_hz=fs, stimulus=current_stimulus)
signal_to_plot = metrics["filtered"] if len(metrics["filtered"]) > 0 else samples


# ==============================================================================
# 6. SAYFA İÇERİKLERİ (5 ANA BÖLÜM)
# ==============================================================================
if menu_page == "Analiz":
    col_ctrl, col_ecg = st.columns([1.2, 2.3])

    with col_ctrl:
        with st.container(border=True):
            st.markdown("### Denek Akışı & Grup Bağlantısı")
            st.markdown(
                '<p class="sn-muted">Sıradaki denek için canlı EKG ölçümünü takip edin; <b>Deneği Bitir</b> ile sonucu kaydedip sonraki deneğe geçin.</p>',
                unsafe_allow_html=True,
            )

            new_group = st.text_input(
                "Grup Kimliği (Grup ID)",
                value=st.session_state.group_id,
                help="ESP32 kodundaki GRUP_KODU ile birebir aynı olmalıdır (ör. grup1).",
            )
            st.session_state.group_id = sanitize_group_id(new_group)

            stimulus_label = st.selectbox(
                "Aktif Görsel Uyaran / Deney Aşaması",
                options=[
                    "Dinlenme (Baseline)",
                    "Görsel Uyaran — Sakin Doğa",
                    "Görsel Uyaran — Odak / Görev",
                    "Görsel Uyaran — Yüksek Tempo",
                ],
                key="current_stimulus",
            )

            manual_pull = st.button("Veriyi Şimdi Çek", type="primary", use_container_width=True)

            st.session_state.poll_interval = st.slider(
                "Yenileme Sıklığı (saniye)",
                min_value=1,
                max_value=10,
                value=int(st.session_state.poll_interval),
            )

            st.session_state.auto_sync = st.toggle(
                "Canlı Akış",
                value=st.session_state.auto_sync,
                help="Açıldığında belirlenen aralıkta veritabanından veri çeker.",
            )

            st.session_state.smooth_stream = st.toggle(
                "Pürüzsüzleştirme",
                value=st.session_state.smooth_stream,
                help="Wi-Fi paket geçişlerindeki mikro titreşimleri yumuşatır.",
            )

            st.session_state.use_test_signal = st.toggle(
                "Test Sinyali Modu",
                value=st.session_state.use_test_signal,
                help="Açıldığında test sinyali üretir; canlı Firebase verisi gelirse otomatik canlıya döner.",
            )

            payload, status_msg, live_ok = fetch_group_data(st.session_state.db_url, st.session_state.group_id)

            if live_ok and payload is not None:
                if st.session_state.use_test_signal:
                    st.session_state.use_test_signal = False
                st.session_state.connection_status = status_msg
                st.session_state.last_payload = payload
                st.session_state.last_fetch_time = datetime.now().strftime("%H:%M:%S")
                st.session_state.last_fetch_epoch = time.time()
                inc_samples = parse_samples(payload.get("samples"))
                ingest_stream_samples(
                    inc_samples,
                    payload.get("seq", payload.get("timestamp")),
                    max_len=st.session_state.stream_window_samples,
                )
            elif st.session_state.use_test_signal:
                test_payload = generate_test_ecg_payload()
                st.session_state.connection_status = "Test Sinyali Modu aktif"
                status_msg = st.session_state.connection_status
                st.session_state.last_payload = test_payload
                st.session_state.last_fetch_time = datetime.now().strftime("%H:%M:%S")
                st.session_state.last_fetch_epoch = time.time()
                ingest_stream_samples(
                    parse_samples(test_payload.get("samples")),
                    test_payload.get("seq"),
                    max_len=st.session_state.stream_window_samples,
                )
            else:
                st.session_state.connection_status = status_msg

            raw_stream = np.array(st.session_state.stream_buffer[-st.session_state.stream_window_samples :], dtype=float)
            samples = smooth_ecg_stream(raw_stream, sampling_rate_hz=fs, enabled=st.session_state.smooth_stream)
            metrics = analyze_ecg_signal(samples, sampling_rate_hz=fs, stimulus=stimulus_label)
            signal_to_plot = metrics["filtered"] if len(metrics["filtered"]) > 0 else samples

            if manual_pull:
                st.toast(f"{st.session_state.group_id} grubu kontrol edildi: {status_msg}")

            stale_warning = ""
            if st.session_state.last_fetch_epoch is not None and not st.session_state.use_test_signal:
                age_sec = time.time() - st.session_state.last_fetch_epoch
                if age_sec > STALE_DATA_SECONDS:
                    stale_warning = f"<br><span style='color:#b45309; font-weight:700;'>Uyarı: Son canlı veri {int(age_sec)} sn önce alındı.</span>"

            sync_state_text = "Aktif (Otomatik güncelleniyor)" if st.session_state.auto_sync else "Kapalı"

            st.markdown(
                f"""
                <div style="margin-top:10px; font-size:0.85rem;">
                    <b>Tampon Örnek Sayısı:</b> {len(st.session_state.stream_buffer)} / {st.session_state.stream_window_samples}<br>
                    <b>Yenileme Durumu:</b> {sync_state_text}<br>
                    <b>Bağlantı Durumu:</b> {st.session_state.connection_status}<br>
                    <b>Son Güncelleme:</b> {st.session_state.last_fetch_time or "Henüz yok"}
                    {stale_warning}
                </div>
                """,
                unsafe_allow_html=True,
            )

    with col_ecg:
        with st.container(border=True):
            st.markdown(f"### Canlı EKG İzleme Ekranı — Denek {st.session_state.subject_index}")

            if len(signal_to_plot) > 0:
                fig = build_ecg_figure(signal_to_plot, fs=fs, height=300)
                st.plotly_chart(fig, use_container_width=True)
                if not metrics["is_valid"]:
                    st.warning(f"Sinyal Kalitesi Uyarısı: {metrics['quality']}. Elektrot temasını ve bağlantıyı kontrol edin.")
            else:
                st.info(
                    f"`/gruplar/{st.session_state.group_id}` yolunda henüz örneklenmiş (`samples`) EKG verisi görünmüyor. "
                    "ESP32 cihazı Wi-Fi üzerinden veri gönderdiğinde veya Test Sinyali Modu açıldığında yeşil EKG izi burada çizilir."
                )

            finish_col, info_col = st.columns([1.45, 2.55])
            with finish_col:
                finish_clicked = st.button(
                    f"Denek {st.session_state.subject_index}'i Bitir ve Sonraki Deneğe Geç",
                    type="primary",
                    use_container_width=True,
                    disabled=len(signal_to_plot) == 0,
                )
            with info_col:
                st.caption(
                    "Bu butona bastığınızda canlı EKG izleme ekranındaki son sonuç "
                    f"Denek {st.session_state.subject_index} için kaydedilir ve sistem Denek {st.session_state.subject_index + 1}'e geçer."
                )

            if finish_clicked and len(signal_to_plot) > 0:
                finished_num = st.session_state.subject_index
                complete_subject_measurement(finished_num, metrics, stimulus_label)
                st.toast(f"Denek {finished_num} kaydedildi. Şimdi Denek {st.session_state.subject_index} ölçümüne geçildi.")
                st.rerun()

        if len(signal_to_plot) > 0:
            rec_hz = int(metrics["recommended_hz"])
            pl = FREQUENCY_PLAYLISTS[rec_hz]

            st.markdown(
                f"""
                <div class="sn-emotion-card">
                    <span class="sn-badge">DENEYİN ANLIK DUYGU DURUMU — DENEK {st.session_state.subject_index}</span>
                    <div class="sn-emotion-title">{metrics['emotion_title']}</div>
                    <p class="sn-muted" style="margin:0;">{metrics['emotion_desc']}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

            st.markdown(
                f"""
                <div class="sn-card" style="margin-top:10px; margin-bottom:10px;">
                    <span class="sn-badge">FREKANS ÖNERİ MOTORU — DENEK {st.session_state.subject_index}</span>
                    <h3 style="margin:4px 0;">{pl['title']}</h3>
                    <p class="sn-muted" style="margin-bottom:10px;">
                        <b>Sinyal Durumu:</b> {metrics['state_label']} (Kalite: {metrics['quality']}) — {pl['desc']}
                    </p>
                    <a href="{pl['url']}" target="_blank" style="color:#9333ea; font-weight:700; text-decoration:none;">
                        YouTube {rec_hz} Hz Çalma Listesini Aç
                    </a>
                </div>
                """,
                unsafe_allow_html=True,
            )

    if len(signal_to_plot) > 0:
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Nabız (BPM)", f"{metrics['bpm']:.1f} BPM")
        m2.metric("KAHD — SDNN", f"{metrics['sdnn_ms']:.1f} ms")
        m3.metric("KAHD — RMSSD", f"{metrics['rmssd_ms']:.1f} ms")
        m4.metric("Önerilen Frekans", f"{metrics['recommended_hz']} Hz")

    team_html = "".join(
        f'<div class="sn-team-item"><b>{member["name"]}:</b> {member["role"]}</div>'
        for member in TEAM_CONTRIBUTIONS
    )

    st.markdown(
        f"""
        <div class="sn-footer-box">
            <div style="font-weight:800; color:#9333ea; font-size:1.05rem; margin-bottom:6px;">
                TÜBİTAK 2204-A Bilgilendirme, Proje Ekibi ve Prototip Notu
            </div>
            <p class="sn-muted" style="margin-bottom:12px;">
                Bu sistem <b>tıbbi tanı, teşhis veya tedavi amacı taşımaz</b>; yalnızca TÜBİTAK 2204-A araştırması kapsamında
                geliştirilmiş bir <b>eğitim, sinyal işleme ve mühendislik prototipidir</b>.
            </p>
            {team_html}
            <div style="font-size:0.92rem; margin-top:10px;">
                <b>{ADVISOR_TEACHER_TEXT}</b>
            </div>
            <div class="sn-quote">“{ATATURK_QUOTE}” — Mustafa Kemal Atatürk</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.session_state.auto_sync:
        time.sleep(int(st.session_state.poll_interval))
        st.rerun()

elif menu_page == "Geçmiş / Raporlar":
    rep_left, rep_right = st.columns([1.85, 1.35])

    with rep_left:
        st.markdown('<div class="sn-card">', unsafe_allow_html=True)
        st.markdown("### Denek Bazlı Geçmiş Raporlar (Denek 1, Denek 2, Denek 3...)")
        st.markdown(
            '<p class="sn-muted">Analiz ekranında <b>Deneği Bitir</b> butonuyla aktarılan canlı EKG sonuçları '
            "denek bazında gruplanarak <b>Denek</b>, <b>Uyaran</b>, <b>Duygu Durumu</b>, <b>BPM</b>, <b>SDNN (ms)</b>, "
            "<b>RMSSD (ms)</b>, <b>Önerilen Frekans</b>, <b>Durum</b> ve <b>Sinyal Kalitesi</b> bilgileriyle listelenir.</p>",
            unsafe_allow_html=True,
        )

        if st.session_state.subject_records:
            df_subj = pd.DataFrame(st.session_state.subject_records)

            for rec in st.session_state.subject_records:
                st.markdown(
                    f"""
                    <div class="sn-team-item">
                        <b>{rec["Denek"]}</b> — <b>Uyaran:</b> {rec["Uyaran"]} |
                        <b>Duygu:</b> {rec["Duygu Durumu"]} |
                        <b>Önerilen Frekans:</b> {rec["Önerilen Frekans"]}<br>
                        <span class="sn-muted">
                            BPM: <b>{rec["BPM"]}</b> • SDNN: <b>{rec["SDNN (ms)"]} ms</b> •
                            RMSSD: <b>{rec["RMSSD (ms)"]} ms</b> • Durum: <b>{rec["Durum"]}</b> •
                            Sinyal Kalitesi: <b>{rec["Sinyal Kalitesi"]}</b>
                        </span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            st.dataframe(df_subj, use_container_width=True)
            csv_bytes = df_subj.to_csv(index=False).encode("utf-8")
            c_dl, c_clr = st.columns([1.5, 1.5])
            with c_dl:
                st.download_button(
                    "Denek Raporlarını CSV Olarak İndir",
                    data=csv_bytes,
                    file_name=f"spektral_nabiz_denekler_{st.session_state.group_id}.csv",
                    mime="text/csv",
                )
            with c_clr:
                if st.button("Tüm Denek Kayıtlarını Sıfırla"):
                    reset_subjects_and_ecg_trace()
                    st.rerun()
        else:
            st.info(
                "Henüz tamamlanmış denek kaydı bulunmuyor. Analiz sekmesinde canlı EKG verisi geldiğinde "
                "Denek 1'i Bitir ve Sonraki Deneğe Geç butonuna basarak ilk kaydı oluşturabilirsiniz."
            )
            if st.button("EKG Çizgisini Temizle"):
                reset_subjects_and_ecg_trace()
                st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    with rep_right:
        st.markdown('<div class="sn-card">', unsafe_allow_html=True)
        st.markdown("### Canlı EKG İzleme Ekranı (Son Görünüm)")
        st.markdown(
            '<p class="sn-muted">Rapor inceleme sırasında canlı EKG sinyalinin en son görsel hali burada yer alır.</p>',
            unsafe_allow_html=True,
        )
        if len(signal_to_plot) > 0:
            st.plotly_chart(build_ecg_figure(signal_to_plot, fs=fs, height=270), use_container_width=True)
            st.caption(
                f"Son Metrikler — Duygu: {metrics['emotion_title']} | BPM: {metrics['bpm']:.1f} | "
                f"SDNN: {metrics['sdnn_ms']:.1f} ms | RMSSD: {metrics['rmssd_ms']:.1f} ms | "
                f"Önerilen: {metrics['recommended_hz']} Hz"
            )
        else:
            st.info("Kayıtlar temizlendi veya henüz görüntülenecek canlı EKG sinyali bulunmuyor.")
        st.markdown("</div>", unsafe_allow_html=True)

elif menu_page == "Donanım & Ön İşleme":
    st.markdown('<div class="sn-card">', unsafe_allow_html=True)
    st.markdown("### ESP32, EKG Sensörü, OLED Hat ve Sinyal Ön İşleme Mimarisi")
    st.markdown(
        """
        * **Donanım Katmanı ve Bağlantı Düzeni:** Sistemin temelinde Wi-Fi bağlantılı **ESP32** mikrodenetleyici, biyopotansiyel ölçüm sağlayan **EKG sensör modülü** ve yerel durum/bildirim sunan **I2C OLED ekran** bulunur. Kart üzerindeki tüm `GND` pinleri ortak toprak hattına bağlıdır; `VCC` hattı için `3U3` (`3.3V`) beslemesi breadboard üzerinden ortak hat olarak dağıtılır, I2C hattı için ise `SDA` (`D21`) ve `SCL` (`D22`) pinleri kullanılır. Lehimli ve sabitlenmiş bağlantılar, hareket kaynaklı parazitleri ve temassızlık riskini en aza indirmek üzere düzenlenir.
        * **Bulut Veri Aktarımı ve Grup İzolasyonu:** ESP32 tarafından toplanan örnek dizisi (`samples`), sıra/zaman etiketi (`seq` / `timestamp`) ve örnekleme frekansı (`fs`), doğrudan `https://spektral-nabiz-default-rtdb.europe-west1.firebasedatabase.app/gruplar/<grup_id>.json` uç noktasına aktarılır. Farklı deney oturumları, katılımcılar veya jüri sunum masaları ayrı `grup_id` düğümleri üzerinden izole edilerek veri karışması önlenir.
        * **Sinyal Kalitesi Doğrulama, Pürüzsüzleştirme ve Ön İşleme Hattı:** Analiz motoru önce örnek sayısını, sinyal varyansını ve ADC doygunluk sınırlarını (`0`–`4095` aralığındaki takılmaları) denetleyerek elektrot temassızlığı veya hatalı sensör verisini tespit eder. Geçerli sinyallerde kayan tampon ve yumuşatma penceresi uygulanır, ortalama (`DC`) bileşeni çıkarılır, kayan pencere yumuşatma filtresi işletilir, R-tepesi (`R-peak`) adayları belirlenir ve ardışık atım aralıklarından (`RR intervals`) **BPM**, **SDNN (ms)** ve **RMSSD (ms)** parametreleri hesaplanır.
        """
    )
    st.markdown("</div>", unsafe_allow_html=True)

elif menu_page == "Frekans Rehberi":
    st.markdown('<div class="sn-card">', unsafe_allow_html=True)
    st.markdown("### Frekans Kataloğu, Uyarlanabilir Eşleştirme ve Dinleme Rehberi")
    st.markdown(
        """
        **Spektral Nabız** frekans öneri modülü, anlık nabız (`BPM`) ve Kalp Atım Hızı Değişkenliği (`SDNN`, `RMSSD`) göstergelerini yorumlayarak kullanıcıya o anki fizyolojik eğilimine karşılık gelen frekans bandını ve ilgili çalma listesini sunar. Bu yapı, görsel uyaranlar veya günlük çalışma/dinlenme süreçleri sırasında kullanıcıya düzenli ve erişilebilir bir işitsel rehber sağlamayı amaçlar.
        """
    )
    for hz, info in FREQUENCY_PLAYLISTS.items():
        st.markdown(
            f"- **{info['title']}**: {info['desc']} — [Çalma Listesini Aç]({info['url']})"
        )
    st.markdown(
        """
        * **Uygulama Notu:** Frekans önerileri klinik müdahale veya tıbbi tedavi yerine geçmez; katılımcının konforunu koruyacak düşük-orta ses seviyesinde ve sakin bir ortamda dinlenmesi önerilir.
        """
    )
    st.markdown("</div>", unsafe_allow_html=True)

elif menu_page == "Proje & Bilimsel Notlar":
    st.markdown('<div class="sn-card">', unsafe_allow_html=True)
    st.markdown("### TÜBİTAK 2204-A Metodoloji, Bilimsel Dayanak ve Etik Çerçeve")
    st.markdown(
        """
        * **Araştırma Amacı ve Problem Durumu:** Bu TÜBİTAK 2204-A çalışması, farklı görsel uyaranlar ve zihinsel görevler karşısında otonom sinir sisteminin verdiği tepkileri gerçek zamanlı EKG sinyalleri ve Kalp Atım Hızı Değişkenliği (`KAHD / HRV`) metrikleri üzerinden incelemeyi ve bu duruma uygun ses frekansı önerisini otomatik olarak sunmayı amaçlar.
        * **Kardiyak Ritim ve KAHD Göstergeleri:** Kalp atım hızı (`BPM`) genel uyarılma düzeyine ilişkin temel bir gösterge sunarken, ardışık atımlar arasındaki zaman farklarının değişkenliğini yansıtan **SDNN** ve **RMSSD** metrikleri otonom düzenleme ve kısa dönemli ritim esnekliği hakkında tamamlayıcı bilgi sağlar.
        * **Deneysel Protokol ve Etik Sınırlılıklar:** Ölçümler sırasında katılımcının dinlenme (`baseline`) ve uyaran aşamaları arasında tutarlı koşullar sağlanmalı, elektrot yerleşimi ve hareket artefaktları kontrol altında tutulmalıdır. Geliştirilen sistem bir **araştırma ve mühendislik prototipidir**; tıbbi tanı, hastalık tespiti veya klinik tedavi amacıyla kullanılmaz.
        """
    )
    st.markdown("</div>", unsafe_allow_html=True)
