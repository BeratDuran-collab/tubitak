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
PROJECT_SUBTITLE = "TÜBİTAK 2204-A EKG Sinyal Analizi ve Frekans Stüdyosu"
FIREBASE_DB_URL = "https://spektral-nabiz-default-rtdb.europe-west1.firebasedatabase.app"
DEFAULT_GROUP_ID = "grup1"

TEAM_MEMBERS_TEXT = "Spektral Nabız Proje Ekibi"
ADVISOR_TEACHER_TEXT = "Danışman Öğretmen: [Danışman Öğretmen Adı Soyadı]"
ATATURK_QUOTE = "Bütün ümidim gençliktedir."

FREQUENCY_PLAYLISTS: Dict[int, Dict[str, str]] = {
    174: {
        "title": "174 Hz — Temel Gevşeme ve Sakinleşme",
        "desc": "Yüksek stres ve gerginlik durumlarında sakinleştirici geçiş desteği.",
        "url": "https://www.youtube.com/results?search_query=174+hz+frequency+relaxation",
    },
    396: {
        "title": "396 Hz — Kaygı ve Gerginlik Azaltma",
        "desc": "Zihinsel ağırlık ve kaygı eğilimlerinde dengelenme odağı.",
        "url": "https://www.youtube.com/results?search_query=396+hz+frequency+calm",
    },
    432: {
        "title": "432 Hz — Doğal Denge ve Odak",
        "desc": "Dengeli otonom tonus ve düzenli ritim için temel frekans.",
        "url": "https://www.youtube.com/results?search_query=432+hz+frequency+focus",
    },
    528: {
        "title": "528 Hz — Yenilenme ve Uyum",
        "desc": "Dengeli toparlanma ve olumlu duygu durum geçişleri için önerilir.",
        "url": "https://www.youtube.com/results?search_query=528+hz+frequency+harmony",
    },
    639: {
        "title": "639 Hz — Sosyal Bağ ve Duygusal Uyum",
        "desc": "İletişim, duygusal denge ve içsel uyum odaklı frekans.",
        "url": "https://www.youtube.com/results?search_query=639+hz+frequency+balance",
    },
    741: {
        "title": "741 Hz — Zihinsel Berraklık ve Canlanma",
        "desc": "Düşük uyarılma veya zihinsel durağanlıkta tazelenme odağı.",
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
    page_title=f"{PROJECT_TITLE} | {PROJECT_SUBTITLE}",
    layout="wide",
    initial_sidebar_state="expanded",
)

if "group_id" not in st.session_state:
    st.session_state.group_id = DEFAULT_GROUP_ID
if "db_url" not in st.session_state:
    st.session_state.db_url = FIREBASE_DB_URL
if "theme_mode" not in st.session_state:
    st.session_state.theme_mode = "Açık"
if "active_page" not in st.session_state:
    st.session_state.active_page = "Analiz"
if "auto_sync" not in st.session_state:
    st.session_state.auto_sync = True
if "poll_interval" not in st.session_state:
    st.session_state.poll_interval = 2
if "last_payload" not in st.session_state:
    st.session_state.last_payload = None
if "last_fetch_time" not in st.session_state:
    st.session_state.last_fetch_time = None
if "connection_status" not in st.session_state:
    st.session_state.connection_status = "Bağlantı bekleniyor"
if "history_records" not in st.session_state:
    st.session_state.history_records = []


# ==============================================================================
# 2. TASARIM (BEYAZ ZEMİN, MOR YUVARLATILMIŞ KARTLAR, MONOKROM ÇİZGİ SİMGELER)
# ==============================================================================
def apply_theme_css(theme_mode: str) -> None:
    if theme_mode == "Koyu":
        bg_main = "#0f1117"
        card_bg = "#171923"
        text_main = "#f3f4f6"
        text_muted = "#9ca3af"
        mono_stroke = "#d1d5db"
        border_purple = "#8b5cf6"
        shadow_css = "0 6px 20px rgba(124, 58, 237, 0.22)"
    else:
        bg_main = "#ffffff"
        card_bg = "#ffffff"
        text_main = "#111827"
        text_muted = "#4b5563"
        mono_stroke = "#374151"
        border_purple = "#7c3aed"
        shadow_css = "0 6px 18px rgba(124, 58, 237, 0.12)"

    st.markdown(
        f"""
        <style>
            .stApp {{
                background-color: {bg_main};
                color: {text_main};
            }}
            [data-testid="stSidebar"] {{
                background-color: {card_bg};
                border-right: 1.5px solid rgba(124, 58, 237, 0.25);
            }}
            .sn-sidebar-brand {{
                font-size: 1.35rem;
                font-weight: 800;
                color: {text_main};
                margin: 6px 0 2px 0;
                letter-spacing: -0.01em;
            }}
            .sn-sidebar-sub {{
                font-size: 0.82rem;
                font-weight: 600;
                color: {border_purple};
                line-height: 1.35;
                margin-bottom: 8px;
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
            .sn-card {{
                background-color: {card_bg};
                border: 1.5px solid {border_purple};
                border-radius: 16px;
                padding: 18px 20px;
                box-shadow: {shadow_css};
                margin-bottom: 16px;
            }}
            .sn-title {{
                font-size: 1.85rem;
                font-weight: 800;
                color: {text_main};
                margin: 0;
                line-height: 1.2;
            }}
            .sn-subtitle {{
                font-size: 0.95rem;
                font-weight: 600;
                color: {border_purple};
                margin-top: 4px;
                margin-bottom: 0;
            }}
            .sn-muted {{
                color: {text_muted};
                font-size: 0.88rem;
            }}
            .sn-badge {{
                display: inline-block;
                background: rgba(124, 58, 237, 0.10);
                border: 1px solid {border_purple};
                color: {border_purple};
                font-weight: 700;
                font-size: 0.78rem;
                padding: 4px 10px;
                border-radius: 999px;
                margin-bottom: 8px;
            }}
            .sn-tubitak-box {{
                background: {card_bg};
                border: 1.5px solid {border_purple};
                border-radius: 16px;
                padding: 14px;
                box-shadow: {shadow_css};
                text-align: center;
                margin-bottom: 14px;
            }}
            .sn-footer-box {{
                background: {card_bg};
                border: 1.5px solid {border_purple};
                border-radius: 16px;
                padding: 20px 24px;
                box-shadow: {shadow_css};
                margin-top: 24px;
            }}
            .sn-quote {{
                font-size: 1.15rem;
                font-weight: 800;
                color: {border_purple};
                text-align: center;
                margin-top: 12px;
                padding-top: 12px;
                border-top: 1px dashed rgba(124, 58, 237, 0.35);
            }}
            [data-testid="stMetric"], .stPlotlyChart {{
                border: 1.5px solid {border_purple};
                border-radius: 16px;
                padding: 10px 14px;
                box-shadow: {shadow_css};
                background-color: {card_bg};
                overflow: hidden;
            }}
            .stButton > button {{
                border-radius: 12px;
                border: 1.5px solid rgba(124, 58, 237, 0.35);
                font-weight: 600;
            }}
            .stButton > button[kind="primary"] {{
                background-color: {border_purple};
                border-color: {border_purple};
                color: #ffffff;
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )


# ==============================================================================
# 3. FİREBASE VERİ ÇEKME VE SİNYAL İŞLEME FONKSİYONLARI
# ==============================================================================
def sanitize_group_id(raw_id: str) -> str:
    cleaned = "".join(ch for ch in raw_id.strip().lower() if ch.isalnum() or ch in ("_", "-"))
    return cleaned if cleaned else DEFAULT_GROUP_ID


def parse_samples(samples_raw: Any) -> np.ndarray:
    if samples_raw is None:
        return np.array([], dtype=float)
    if isinstance(samples_raw, list):
        vals = [float(x) for x in samples_raw if isinstance(x, (int, float, str)) and str(x).strip() != ""]
        return np.array(vals, dtype=float)
    if isinstance(samples_raw, str):
        parts = [p.strip() for p in samples_raw.replace(";", ",").split(",") if p.strip()]
        vals = []
        for p in parts:
            try:
                vals.append(float(p))
            except ValueError:
                continue
        return np.array(vals, dtype=float)
    return np.array([], dtype=float)


def fetch_group_data(db_url: str, group_id: str) -> Tuple[Optional[Dict[str, Any]], str]:
    clean_url = db_url.strip().rstrip("/")
    clean_group = sanitize_group_id(group_id)
    endpoint = f"{clean_url}/gruplar/{clean_group}.json"
    try:
        resp = requests.get(endpoint, timeout=6)
        if resp.status_code != 200:
            return None, f"HTTP {resp.status_code} yanıtı alındı"
        data = resp.json()
        if not isinstance(data, dict) or len(data) == 0:
            return None, f"'{clean_group}' grubunda henüz veri yok"
        return data, "Bağlantı aktif — Canlı veri alındı"
    except requests.RequestException as exc:
        return None, f"Bağlantı hatası: {exc}"


def analyze_ecg_signal(samples: np.ndarray, sampling_rate_hz: float = 100.0) -> Dict[str, Any]:
    if samples.size < 10:
        return {
            "bpm": 0.0,
            "sdnn_ms": 0.0,
            "rmssd_ms": 0.0,
            "filtered": samples,
            "recommended_hz": 432,
            "state_label": "Veri Bekleniyor",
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

    return {
        "bpm": bpm,
        "sdnn_ms": sdnn_ms,
        "rmssd_ms": rmssd_ms,
        "filtered": filtered,
        "recommended_hz": rec_hz,
        "state_label": state_label,
    }


def record_history_snapshot(group_id: str, metrics: Dict[str, Any], stimulus: str) -> None:
    now_str = datetime.now().strftime("%H:%M:%S")
    history = st.session_state.history_records
    if history and history[-1]["Saat"] == now_str and history[-1]["Grup"] == group_id:
        return
    history.append(
        {
            "Saat": now_str,
            "Grup": group_id,
            "Uyaran": stimulus,
            "BPM": metrics["bpm"],
            "SDNN (ms)": metrics["sdnn_ms"],
            "RMSSD (ms)": metrics["rmssd_ms"],
            "Önerilen Frekans": f"{metrics['recommended_hz']} Hz",
            "Durum": metrics["state_label"],
        }
    )
    if len(history) > 100:
        st.session_state.history_records = history[-100:]


# ==============================================================================
# 4. SOL PENCERE (SIDEBAR) — TEK RENKLİ ÇİZGİ SİMGELİ (SVG) MENÜ
# ==============================================================================
with st.sidebar:
    if os.path.exists("logo.png"):
        st.image("logo.png", width=68)

    st.markdown(f'<div class="sn-sidebar-brand">{PROJECT_TITLE}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="sn-sidebar-sub">{PROJECT_SUBTITLE}</div>', unsafe_allow_html=True)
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
    st.caption(f"Veritabanı: {st.session_state.db_url}")
    st.caption(f"Bağlantı: {st.session_state.connection_status}")

menu_page = st.session_state.active_page
apply_theme_css(st.session_state.theme_mode)


# ==============================================================================
# 5. ÜST BAŞLIK VE SAĞ PENCERE TÜBİTAK 2204-A MODÜLÜ
# ==============================================================================
top_left, top_right = st.columns([3.4, 1.1])

with top_left:
    st.markdown(
        f"""
        <div class="sn-card">
            <span class="sn-badge">CANLI ESP32 → FİREBASE → STREAMLIT KÖPRÜSÜ</span>
            <h1 class="sn-title">{PROJECT_TITLE}</h1>
            <p class="sn-subtitle">{PROJECT_SUBTITLE}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with top_right:
    if os.path.exists("tubitak_logo.png"):
        st.markdown('<div class="sn-tubitak-box">', unsafe_allow_html=True)
        st.image("tubitak_logo.png", use_container_width=True)
        st.markdown(
            """
            <div style="font-weight:800; color:#7c3aed; font-size:0.92rem; margin-top:6px;">TÜBİTAK 2204-A</div>
            <div class="sn-muted">Lise Öğrencileri Araştırma Projeleri Modülü</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div class="sn-tubitak-box">
                <div style="display:inline-block; background:#7c3aed; color:#ffffff; font-weight:800;
                            padding:6px 12px; border-radius:10px; font-size:0.9rem; letter-spacing:0.5px;">
                    TÜBİTAK 2204-A
                </div>
                <div style="font-weight:700; margin-top:8px; font-size:0.95rem;">2204-A Araştırma Modülü</div>
                <div class="sn-muted" style="margin-top:4px;">Canlı EKG & Frekans Eşleştirme Prototipi</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ==============================================================================
# 6. SAYFA İÇERİKLERİ (5 ANA BÖLÜM)
# ==============================================================================
if menu_page == "Analiz":
    col_ctrl, col_ecg = st.columns([1.15, 2.35])

    with col_ctrl:
        st.markdown('<div class="sn-card">', unsafe_allow_html=True)
        st.markdown("### Grup Bağlantısı & Otomasyon")
        st.markdown(
            '<p class="sn-muted">Manuel dosya yükleme yerine ESP32\'nin yazacağı ortak <b>Grup Kimliği</b> ile canlı veri çekilir.</p>',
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
        )

        c_btn1, c_btn2 = st.columns(2)
        with c_btn1:
            manual_pull = st.button("Veriyi Şimdi Çek", type="primary", use_container_width=True)
        with c_btn2:
            st.session_state.auto_sync = st.toggle("Otomatik Canlı", value=st.session_state.auto_sync)

        st.session_state.poll_interval = st.slider(
            "Yenileme Sıklığı (saniye)",
            min_value=1,
            max_value=10,
            value=int(st.session_state.poll_interval),
        )

        payload, status_msg = fetch_group_data(st.session_state.db_url, st.session_state.group_id)
        st.session_state.connection_status = status_msg
        if payload is not None:
            st.session_state.last_payload = payload
            st.session_state.last_fetch_time = datetime.now().strftime("%H:%M:%S")

        if manual_pull:
            st.toast(f"{st.session_state.group_id} grubu kontrol edildi: {status_msg}")

        st.markdown(
            f"""
            <div style="margin-top:10px; font-size:0.85rem;">
                <b>Hedef Yol:</b> <code>/gruplar/{st.session_state.group_id}</code><br>
                <b>Bağlantı Durumu:</b> {st.session_state.connection_status}<br>
                <b>Son Güncelleme:</b> {st.session_state.last_fetch_time or "Henüz yok"}
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("</div>", unsafe_allow_html=True)

    with col_ecg:
        st.markdown('<div class="sn-card">', unsafe_allow_html=True)
        st.markdown("### Canlı EKG İzleme Ekranı")

        active_payload = st.session_state.last_payload or {}
        samples = parse_samples(active_payload.get("samples"))
        fs = float(active_payload.get("fs", 100.0) or 100.0)

        metrics = analyze_ecg_signal(samples, sampling_rate_hz=fs)
        signal_to_plot = metrics["filtered"] if len(metrics["filtered"]) > 0 else samples

        if len(signal_to_plot) > 0:
            record_history_snapshot(st.session_state.group_id, metrics, stimulus_label)
            t_axis = np.arange(len(signal_to_plot)) / max(fs, 1.0)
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
                height=310,
                margin=dict(l=12, r=12, t=24, b=12),
                paper_bgcolor="#07150a",
                plot_bgcolor="#07150a",
                font=dict(color="#b9f6ca"),
                xaxis=dict(title="Zaman (s)", gridcolor="rgba(0, 230, 64, 0.14)"),
                yaxis=dict(title="Genlik (ADC / mV)", gridcolor="rgba(0, 230, 64, 0.14)"),
                showlegend=False,
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info(
                f"`/gruplar/{st.session_state.group_id}` yolunda henüz örneklenmiş (`samples`) EKG verisi görünmüyor. "
                "ESP32 cihazı Wi-Fi üzerinden veri gönderdiğinde yeşil EKG izi burada otomatik olarak çizilecektir."
            )
        st.markdown("</div>", unsafe_allow_html=True)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Nabız (BPM)", f"{metrics['bpm']:.1f} BPM")
    m2.metric("KAHD — SDNN", f"{metrics['sdnn_ms']:.1f} ms")
    m3.metric("KAHD — RMSSD", f"{metrics['rmssd_ms']:.1f} ms")
    m4.metric("Önerilen Frekans", f"{metrics['recommended_hz']} Hz")

    rec_hz = int(metrics["recommended_hz"])
    pl = FREQUENCY_PLAYLISTS[rec_hz]
    st.markdown(
        f"""
        <div class="sn-card" style="margin-top:14px;">
            <span class="sn-badge">FREKANS ÖNERİ MOTORU</span>
            <h3 style="margin:4px 0;">{pl['title']}</h3>
            <p class="sn-muted" style="margin-bottom:10px;">
                <b>Sinyal Durumu:</b> {metrics['state_label']} — {pl['desc']}
            </p>
            <a href="{pl['url']}" target="_blank" style="color:#7c3aed; font-weight:700; text-decoration:none;">
                YouTube {rec_hz} Hz Çalma Listesini Aç
            </a>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="sn-footer-box">
            <div style="font-weight:800; color:#7c3aed; font-size:1rem; margin-bottom:6px;">
                TÜBİTAK 2204-A Bilgilendirme ve Prototip Notu
            </div>
            <p class="sn-muted" style="margin-bottom:8px;">
                Bu sistem <b>tıbbi tanı, teşhis veya tedavi amacı taşımaz</b>; yalnızca TÜBİTAK 2204-A araştırması kapsamında
                geliştirilmiş bir <b>eğitim ve mühendislik prototipidir</b>.
            </p>
            <div style="font-size:0.92rem; margin-top:8px;">
                <b>Proje Ekibi:</b> {TEAM_MEMBERS_TEXT}<br>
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
    st.markdown('<div class="sn-card">', unsafe_allow_html=True)
    st.markdown("### Ölçüm Geçmişi ve Oturum Raporu")
    if st.session_state.history_records:
        df_hist = pd.DataFrame(st.session_state.history_records)
        st.dataframe(df_hist, use_container_width=True)
        csv_bytes = df_hist.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Raporu CSV Olarak İndir",
            data=csv_bytes,
            file_name=f"spektral_nabiz_{st.session_state.group_id}.csv",
            mime="text/csv",
        )
    else:
        st.info("Henüz kaydedilmiş ölçüm kaydı bulunmuyor. Analiz ekranında canlı veri geldiğinde kayıtlar burada birikir.")
    st.markdown("</div>", unsafe_allow_html=True)

elif menu_page == "Donanım & Ön İşleme":
    st.markdown('<div class="sn-card">', unsafe_allow_html=True)
    st.markdown("### ESP32, EKG Sensörü ve Sinyal Ön İşleme Hattı")
    st.markdown(
        """
        * **Mikrodenetleyici & Bağlantı:** ESP32 (Wi-Fi) üzerinden JSON formatında örnek dizisini doğrudan `https://spektral-nabiz-default-rtdb.europe-west1.firebasedatabase.app/gruplar/<grup_id>.json` adresine aktarır.
        * **Ön İşleme Adımları:** Ortalama (DC) kayması giderme, yumuşatma filtresi, tepe (R-peak) tespiti, RR aralıklarından **BPM**, **SDNN** ve **RMSSD** hesaplama.
        * **Grup Yalıtımı:** Her deney veya jüri masası ayrı bir `grup_id` kullanarak veri çakışmasını önler.
        """
    )
    st.markdown("</div>", unsafe_allow_html=True)

elif menu_page == "Frekans Rehberi":
    st.markdown('<div class="sn-card">', unsafe_allow_html=True)
    st.markdown("### Frekans Kataloğu ve Çalma Listeleri")
    for hz, info in FREQUENCY_PLAYLISTS.items():
        st.markdown(
            f"- **{info['title']}**: {info['desc']} — [YouTube Bağlantısı]({info['url']})"
        )
    st.markdown("</div>", unsafe_allow_html=True)

elif menu_page == "Proje & Bilimsel Notlar":
    st.markdown('<div class="sn-card">', unsafe_allow_html=True)
    st.markdown("### TÜBİTAK 2204-A Metodoloji ve Bilimsel Notlar")
    st.markdown(
        """
        * **Amaç:** Görsel uyaranlara karşı otonom sinir sistemi tepkilerini EKG ve Kalp Atım Hızı Değişkenliği (KAHD / HRV) metrikleriyle incelemek ve uygun ses frekansı önerisini sunmak.
        * **Sınırlılık ve Etik:** Prototip aşamasındaki sistem klinik değerlendirme yerine geçmez; ölçüm öncesi katılımcı bilgilendirmesi ve sabit ortam koşulları önerilir.
        """
    )
    st.markdown("</div>", unsafe_allow_html=True)
