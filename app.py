import base64
import io
import os
import time
from datetime import datetime
import numpy as np
import pandas as pd
import streamlit as st
from scipy.signal import welch

try:
    import matplotlib.pyplot as plt

    MATPLOTLIB_AVAILABLE = True
except ImportError:
    plt = None
    MATPLOTLIB_AVAILABLE = False

try:
    import openpyxl  # noqa: F401

    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False

ARKA_PLAN_DOSYASI = "background.jpg"
LOGO_DOSYASI = "logo.png"
MAKS_ORNEK_SAYISI = 20000

st.set_page_config(
    page_title="Spektral Nabız | TÜBİTAK 2204-A EKG Sinyal Analizi ve Frekans Stüdyosu",
    page_icon=LOGO_DOSYASI if os.path.exists(LOGO_DOSYASI) else "🫀",
    layout="wide",
)


def gorsel_to_data_uri(dosya_yolu: str) -> str | None:
    if not os.path.exists(dosya_yolu):
        return None
    ext = os.path.splitext(dosya_yolu)[1].lower().lstrip(".")
    mime = "jpeg" if ext in ["jpg", "jpeg"] else "png"
    try:
        with open(dosya_yolu, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("utf-8")
        return f"data:image/{mime};base64,{b64}"
    except OSError:
        return None


bg_uri = gorsel_to_data_uri(ARKA_PLAN_DOSYASI)
bg_css = (
    f"""
    background-image: linear-gradient(180deg, rgba(247, 243, 235, 0.88) 0%, rgba(238, 231, 218, 0.94) 100%), url("{bg_uri}");
    background-size: cover;
    background-position: center;
    background-attachment: fixed;
    """
    if bg_uri
    else """
    background: linear-gradient(180deg, #faf7f2 0%, #f1ebe0 55%, #e8dfd0 100%);
    """
)

st.markdown(
    f"""
    <style>
    [data-testid="stAppViewContainer"] {{
        {bg_css}
        color: #111111;
    }}
    [data-testid="stHeader"] {{
        background: rgba(0, 0, 0, 0);
    }}
    h1, h2, h3, p, label, span, div {{
        color: #111111;
    }}

    /* Üst Banner - Modern Bej/Beyaz + Siyah Derinlik Gölgesi */
    .pwl-banner {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1.2rem;
        padding: 1.2rem 1.45rem;
        border-radius: 16px;
        background: linear-gradient(135deg, #fffdf9 0%, #f4ede1 100%);
        border: 1px solid #d8ceb9;
        box-shadow: 0 14px 30px rgba(0, 0, 0, 0.24);
        margin-bottom: 1rem;
    }}
    .pwl-banner-sol {{
        display: flex;
        align-items: center;
        gap: 1.15rem;
    }}
    .pwl-logo {{
        width: 72px;
        height: 72px;
        border-radius: 50%;
        object-fit: cover;
        border: 2px solid #c9bca4;
        box-shadow: 0 8px 18px rgba(0, 0, 0, 0.28);
        flex-shrink: 0;
    }}
    .pwl-title {{
        font-size: 1.95rem;
        font-weight: 800;
        margin: 0;
        line-height: 1.15;
        color: #111111;
    }}
    .pwl-sub {{
        margin: 0.3rem 0 0 0;
        font-size: 0.94rem;
        color: #262626;
        line-height: 1.45;
    }}
    .pwl-rozet {{
        padding: 0.6rem 0.95rem;
        border-radius: 12px;
        background: #f8f3ea;
        border: 1px solid #d8ceb9;
        box-shadow: 0 6px 14px rgba(0, 0, 0, 0.16);
        font-size: 0.85rem;
        text-align: right;
        color: #111111;
    }}

    /* Donanım Akışı Şeridi */
    .pwl-akis-bar {{
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 0.6rem;
        padding: 0.8rem 1.15rem;
        border-radius: 14px;
        background: linear-gradient(90deg, #fffdf9 0%, #f3ece0 100%);
        border: 1px solid #d8ceb9;
        box-shadow: 0 10px 22px rgba(0, 0, 0, 0.20);
        margin-bottom: 1.15rem;
        font-size: 0.88rem;
    }}
    .pwl-akis-adim {{
        padding: 0.32rem 0.7rem;
        border-radius: 8px;
        background: #efe7d8;
        border: 1px solid #cfc2aa;
        box-shadow: 0 4px 10px rgba(0, 0, 0, 0.12);
        font-weight: 600;
        color: #111111;
    }}
    .pwl-akis-ok {{
        color: #15803d;
        font-weight: 800;
    }}

    /* Kartlar ve Kutucuklar */
    [data-testid="stVerticalBlockBorderWrapper"] {{
        background: linear-gradient(160deg, #fffdf9 0%, #f5efe4 100%);
        border: 1px solid #d8ceb9;
        border-radius: 16px;
        box-shadow: 0 12px 26px rgba(0, 0, 0, 0.22);
    }}

    [data-testid="stMetric"] {{
        background: #fffdf9;
        border: 1px solid #ddd3bf;
        border-radius: 12px;
        padding: 0.65rem 0.8rem;
        box-shadow: 0 6px 16px rgba(0, 0, 0, 0.16);
    }}

    [data-testid="stFileUploaderDropzone"] {{
        background: #faf6ee !important;
        border: 1px dashed #b9aa8e !important;
        box-shadow: 0 6px 14px rgba(0, 0, 0, 0.12);
    }}

    .pwl-sonuc-kutu {{
        padding: 1.1rem 1.25rem;
        border-radius: 14px;
        background: linear-gradient(135deg, #fffdf9 0%, #efe7d8 100%);
        border: 1px solid #c9bca4;
        box-shadow: 0 12px 24px rgba(0, 0, 0, 0.24);
        margin: 0.75rem 0 1rem 0;
        color: #111111;
    }}

    .pwl-yontem-kutu {{
        padding: 1rem 1.2rem;
        border-radius: 14px;
        background: linear-gradient(135deg, #fffdf9 0%, #f4ede1 100%);
        border: 1px solid #d8ceb9;
        box-shadow: 0 12px 24px rgba(0, 0, 0, 0.22);
        margin-top: 0.85rem;
        font-size: 0.89rem;
        line-height: 1.6;
        color: #111111;
    }}

    div.stButton > button {{
        background-color: #f7f2e7;
        color: #111111;
        border: 1px solid #cfc2aa;
        border-radius: 10px;
        box-shadow: 0 6px 14px rgba(0, 0, 0, 0.18);
        font-weight: 600;
    }}
    div.stButton > button:hover {{
        background-color: #ece3d2;
        border-color: #16a34a;
        color: #111111;
    }}

    div.stButton > button[kind="primary"] {{
        background: linear-gradient(90deg, #15803d 0%, #16a34a 100%);
        color: #ffffff;
        border: 1px solid #14532d;
        font-weight: 700;
        box-shadow: 0 8px 18px rgba(0, 0, 0, 0.28);
    }}
    div.stButton > button[kind="primary"] * {{
        color: #ffffff !important;
    }}
    div.stButton > button[kind="primary"]:hover {{
        background: linear-gradient(90deg, #166534 0%, #15803d 100%);
    }}

    div.stLinkButton > a {{
        background-color: #fffdf9 !important;
        color: #111111 !important;
        border: 1px solid #c9bca4 !important;
        border-radius: 10px !important;
        box-shadow: 0 6px 14px rgba(0, 0, 0, 0.18) !important;
        font-weight: 700 !important;
    }}
    div.stLinkButton > a * {{
        color: #111111 !important;
    }}

    /* Alt Bilgi ve Atatürk Sözü */
    .pwl-footer {{
        margin-top: 2rem;
        padding: 1.15rem 1.4rem;
        border-radius: 16px;
        background: linear-gradient(135deg, #fffdf9 0%, #f2ebe0 100%);
        border: 1px solid #d8ceb9;
        box-shadow: 0 12px 26px rgba(0, 0, 0, 0.22);
        font-size: 0.92rem;
        line-height: 1.65;
        color: #111111;
    }}
    .pwl-bej-vurgu {{
        color: #111111;
        font-weight: 800;
        background: #ebe2d2;
        padding: 0.05rem 0.35rem;
        border-radius: 5px;
    }}
    .pwl-ataturk {{
        margin-top: 0.9rem;
        padding-top: 0.85rem;
        border-top: 1px solid #d8ceb9;
        font-style: italic;
        color: #111111;
        font-size: 0.94rem;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

YOUTUBE_PLAYLISTLERI = {
    "174+432": {
        "frekans_etiketi": "174 Hz + 432 Hz",
        "baslik": "Sakinleştirici / Dengeleyici Playlist (174 Hz + 432 Hz)",
        "buton": "Önerilen Ses Listesini Aç (174 Hz + 432 Hz)",
        "url": "https://youtube.com/playlist?list=PLfWlCRTsc54A&si=ik7NluMkZKTuHz6R",
    },
    "396": {
        "frekans_etiketi": "396 Hz",
        "baslik": "Güven ve Toparlanma Playlist (396 Hz)",
        "buton": "Önerilen Ses Listesini Aç (396 Hz)",
        "url": "https://youtube.com/playlist?list=PLXnpB3yNAgLk&si=dIQeYkuh8WmJtlgc",
    },
    "639+741": {
        "frekans_etiketi": "639 Hz / 741 Hz",
        "baslik": "Yumuşak Açılım ve Zihinsel Ferahlama Playlist (639 / 741 Hz)",
        "buton": "Önerilen Ses Listesini Aç (639 Hz / 741 Hz)",
        "url": "https://youtube.com/playlist?list=PLOQtTiIT2zl8&si=aZOamVAn9tWsrp0-",
    },
    "528": {
        "frekans_etiketi": "528 Hz",
        "baslik": "Uyumlayıcı ve Canlandırıcı Playlist (528 Hz)",
        "buton": "Önerilen Ses Listesini Aç (528 Hz)",
        "url": "https://youtube.com/playlist?list=PLZ0VE_9jW-7k&si=HsAqVG1DJWSos0fd",
    },
}

SENARYO_VERILERI = {
    "Örnek Set A": "\n".join(
        [
            "2250", "2320", "2410", "2890", "3340", "2560", "1980", "1690", "2210", "2480",
            "2970", "3410", "2610", "1920", "1640", "2290", "2540", "3050", "3460", "2580",
            "1890", "1610", "2340", "2620", "3120", "3490", "2640", "1950", "1670", "2270",
            "2490", "2990", "3380", "2520", "1910", "1660", "2310", "2590", "3080", "3440",
        ]
    ),
    "Örnek Set B": "\n".join(
        [str(int(2180 + 145 * np.sin(2 * np.pi * 1.9 * i / 25.0) + 60 * np.cos(i * 0.85))) for i in range(60)]
    ),
    "Örnek Set C": "\n".join(
        [str(int(2150 + 25 * np.sin(2 * np.pi * 0.8 * i / 25.0) + 8 * np.cos(i * 0.3))) for i in range(60)]
    ),
    "Örnek Set D": "\n".join(
        [str(int(2240 + 75 * np.sin(2 * np.pi * 1.2 * i / 25.0) + 25 * np.cos(i * 0.7))) for i in range(60)]
    ),
}


def yuvarlak_logo_html(dosya_yolu: str) -> str:
    uri = gorsel_to_data_uri(dosya_yolu)
    if uri:
        return f'<img src="{uri}" class="pwl-logo" alt="Spektral Nabız Logo" />'
    return (
        '<div class="pwl-logo" style="display:flex;align-items:center;justify-content:center;'
        'background:#efe7d8;font-size:1.7rem;color:#111111;">🫀</div>'
    )


def sinyal_temizle(metin: str, maks_ornek: int = MAKS_ORNEK_SAYISI) -> tuple[np.ndarray, int, bool]:
    degerler = []
    atlanan = 0
    kirpilmis = False
    for satir in metin.splitlines():
        if len(degerler) >= maks_ornek:
            kirpilmis = True
            break
        temiz = satir.strip().replace(",", ".")
        if not temiz:
            continue
        try:
            sayi = float(temiz)
            if np.isfinite(sayi):
                degerler.append(sayi)
            else:
                atlanan += 1
        except ValueError:
            atlanan += 1
    return np.array(degerler, dtype=float), atlanan, kirpilmis


def frekans_onerisi_hesapla(dizi: np.ndarray, fs: float, nperseg_secili: int) -> dict:
    ortalama = float(np.mean(dizi))
    medyan = float(np.median(dizi))
    sapma = float(np.std(dizi))
    genlik_farki = float(np.ptp(dizi))
    rms = float(np.sqrt(np.mean(np.square(dizi))))

    nperseg = min(nperseg_secili, len(dizi))
    freqs, psd = welch(dizi, fs=fs, nperseg=nperseg)

    dusuk_maske = (freqs >= 0.5) & (freqs < 4.0)
    orta_maske = (freqs >= 4.0) & (freqs < 12.0)

    dusuk_bant = float(psd[dusuk_maske].mean()) if np.any(dusuk_maske) else 0.0
    orta_bant = float(psd[orta_maske].mean()) if np.any(orta_maske) else 0.0
    toplam_bant = dusuk_bant + orta_bant
    dusuk_bant_orani = (dusuk_bant / toplam_bant) if toplam_bant > 1e-12 else 0.0
    baskin_frekans = float(freqs[int(np.argmax(psd))]) if len(freqs) > 0 else 0.0

    if sapma > 220 or genlik_farki > 900:
        profil_kod = "174+432"
        profil = "Yüksek Dalgalanma / Stres & Gerginlik"
        duygu_durumu = "Öfke / Stres / Gerginlik Eğilimi"
        frekans_etiketi = "174 Hz + 432 Hz"
        protokol = "Sakinleştirici / Dengeleyici Profil (174 Hz + 432 Hz)"
        gerekce = "Standart sapma veya genlik aralığı yüksek eşikte; sakinleştirici ve dengeleyici 174 Hz + 432 Hz listesi seçildi."
    elif sapma > 130 or genlik_farki > 420:
        profil_kod = "396"
        profil = "Tetikte Olma / Kaygı Eğilimi"
        duygu_durumu = "Korku / Kaygı / Toparlanma İhtiyacı"
        frekans_etiketi = "396 Hz"
        protokol = "Güven ve Toparlanma Profili (396 Hz)"
        gerekce = "Orta-yüksek otonomik dalgalanma gözlendi; köklendirici güven ve toparlanma odaklı 396 Hz listesi seçildi."
    elif dusuk_bant_orani > 0.65 and dusuk_bant > 1e-9:
        profil_kod = "639+741"
        profil = "Düşük Bant Baskınlığı / Ağırlaşma"
        duygu_durumu = "Hüzün / Yorgunluk / İçe Kapanma Eğilimi"
        frekans_etiketi = "639 Hz / 741 Hz"
        protokol = "Yumuşak Açılım ve Zihinsel Ferahlama Profili (639 Hz / 741 Hz)"
        gerekce = "0.5-4.0 Hz düşük frekans spektral oranı baskın; durağanlığı yumuşatmak için 639 Hz / 741 Hz listesi seçildi."
    else:
        profil_kod = "528"
        profil = "Dengeli Otonomik Seyir"
        duygu_durumu = "Dengeli / Canlandırılmaya Uygun Seyir"
        frekans_etiketi = "528 Hz"
        protokol = "Uyumlayıcı ve Canlandırıcı Profil (528 Hz)"
        gerekce = "Sinyal genliği ve bant dağılımı dengeli aralıkta; canlandırıcı 528 Hz listesi seçildi."

    return {
        "ortalama": ortalama,
        "medyan": medyan,
        "sapma": sapma,
        "genlik_farki": genlik_farki,
        "rms": rms,
        "dusuk_bant": dusuk_bant,
        "orta_bant": orta_bant,
        "dusuk_bant_orani": dusuk_bant_orani,
        "baskin_frekans": baskin_frekans,
        "profil_kod": profil_kod,
        "profil": profil,
        "duygu_durumu": duygu_durumu,
        "frekans_etiketi": frekans_etiketi,
        "protokol": protokol,
        "gerekce": gerekce,
        "freqs": freqs,
        "psd": psd,
    }


def ekg_grafik_olustur(dizi: np.ndarray, fs: float):
    if not MATPLOTLIB_AVAILABLE:
        return None
    try:
        zaman_sn = np.arange(len(dizi)) / max(fs, 1.0)
        fig, ax = plt.subplots(figsize=(8.2, 3.1), dpi=120)
        fig.patch.set_facecolor("#fffdf9")
        ax.set_facecolor("#f8f4ec")
        ax.plot(zaman_sn, dizi, color="#00e640", linewidth=2.0)
        ax.set_title("EKG Dalga Formu (ADC Genlik - Zaman)", color="#111111", fontsize=10.5, fontweight="bold")
        ax.set_xlabel("Zaman (saniye)", color="#111111", fontsize=9)
        ax.set_ylabel("ADC Genliği", color="#111111", fontsize=9)
        ax.tick_params(colors="#111111", labelsize=8)
        ax.grid(True, linestyle="--", alpha=0.35, color="#9ca3af")
        for spine in ax.spines.values():
            spine.set_color("#c9bca4")
        fig.tight_layout()
        return fig
    except Exception:
        return None


def psd_grafik_olustur(freqs: np.ndarray, psd: np.ndarray):
    if not MATPLOTLIB_AVAILABLE:
        return None
    try:
        fig, ax = plt.subplots(figsize=(8.2, 3.1), dpi=120)
        fig.patch.set_facecolor("#fffdf9")
        ax.set_facecolor("#f8f4ec")
        ax.axvspan(0.5, 4.0, color="#16a34a", alpha=0.14, label="0.5–4.0 Hz Düşük Bant Penceresi")
        ax.plot(freqs, psd, color="#00e640", linewidth=2.0, label="Welch PSD")
        ax.set_title("Güç Spektral Yoğunluğu (Welch PSD)", color="#111111", fontsize=10.5, fontweight="bold")
        ax.set_xlabel("Frekans (Hz)", color="#111111", fontsize=9)
        ax.set_ylabel("Spektral Güç", color="#111111", fontsize=9)
        ax.tick_params(colors="#111111", labelsize=8)
        ax.grid(True, linestyle="--", alpha=0.35, color="#9ca3af")
        legend = ax.legend(loc="upper right", fontsize=8, facecolor="#fffdf9", edgecolor="#c9bca4")
        for text in legend.get_texts():
            text.set_color("#111111")
        for spine in ax.spines.values():
            spine.set_color("#c9bca4")
        fig.tight_layout()
        return fig
    except Exception:
        return None


def kiyaslama_raporu_olustur(gecmis: list[dict]) -> str:
    satirlar = [
        "============================================================",
        "SPEKTRAL NABIZ - TÜBİTAK 2204-A EKG SİNYAL ANALİZİ VE FREKANS STÜDYOSU",
        f"Oluşturulma Tarihi: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}",
        "Ekip: Berat Duran, Çağdaş Özkan, Ecrin Hatice Şahin",
        "Danışman Öğretmen: Adem Er",
        "============================================================",
        "",
    ]
    for idx, kayit in enumerate(gecmis, start=1):
        satirlar.extend(
            [
                f"--- ÖLÇÜM #{idx} ({kayit['etiket']} | {kayit['zaman']}) ---",
                f"Örnekleme Frekansı (fs): {kayit['fs']} Hz | Geçerli Örnek: {kayit['ornek_sayisi']}",
                f"Ortalama (Mean)        : {kayit['ortalama']:.2f}",
                f"Standart Sapma (Std)   : {kayit['sapma']:.2f}",
                f"Genlik Farkı (P2P)     : {kayit['genlik_farki']:.2f}",
                f"RMS Değeri             : {kayit['rms']:.2f}",
                f"0.5-4.0 Hz Bant Gücü   : {kayit['dusuk_bant']:.4f}",
                f"4.0-12.0 Hz Bant Gücü  : {kayit['orta_bant']:.4f}",
                f"Düşük Bant Oranı       : {kayit['dusuk_bant_orani']:.2f}",
                f"Baskın Frekans         : {kayit['baskin_frekans']:.2f} Hz",
                f"Otonomik Profil        : {kayit['profil']}",
                f"Duygu Durumu Eğilimi   : {kayit['duygu_durumu']}",
                f"Önerilen Frekans       : {kayit['frekans_etiketi']} ({kayit['protokol']})",
                "",
            ]
        )
    satirlar.append("Not: Araştırma ve prototip çalışmasıdır; tıbbi tanı veya tedavi yerine geçmez.")
    return "\n".join(satirlar)


def kiyaslama_excel_olustur(gecmis: list[dict]) -> bytes | None:
    if not OPENPYXL_AVAILABLE or not gecmis:
        return None
    try:
        df = pd.DataFrame(
            [
                {
                    "Ölçüm No": idx,
                    "Etiket": k["etiket"],
                    "Saat": k["zaman"],
                    "fs (Hz)": k["fs"],
                    "Geçerli Örnek": k["ornek_sayisi"],
                    "Ortalama": round(k["ortalama"], 2),
                    "Std. Sapma": round(k["sapma"], 2),
                    "Genlik Farkı": round(k["genlik_farki"], 2),
                    "RMS": round(k["rms"], 2),
                    "0.5-4.0 Hz Bant": round(k["dusuk_bant"], 4),
                    "4.0-12.0 Hz Bant": round(k["orta_bant"], 4),
                    "Düşük Bant Oranı": round(k["dusuk_bant_orani"], 2),
                    "Baskın Frekans (Hz)": round(k["baskin_frekans"], 2),
                    "Otonomik Profil": k["profil"],
                    "Duygu Eğilimi": k["duygu_durumu"],
                    "Önerilen Frekans": k["frekans_etiketi"],
                }
                for idx, k in enumerate(gecmis, start=1)
            ]
        )
        meta_df = pd.DataFrame(
            [
                {"Bilgi": "Proje Adı", "Değer": "Spektral Nabız"},
                {"Bilgi": "Stüdyo Başlığı", "Değer": "TÜBİTAK 2204-A EKG Sinyal Analizi ve Frekans Stüdyosu"},
                {"Bilgi": "Ekip", "Değer": "Berat Duran, Çağdaş Özkan, Ecrin Hatice Şahin"},
                {"Bilgi": "Danışman", "Değer": "Adem Er"},
                {
                    "Bilgi": "Uyarı",
                    "Değer": "Araştırma ve prototip çalışmasıdır; tıbbi tanı veya tedavi yerine geçmez.",
                },
            ]
        )
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name="Kiyaslama_Raporu")
            meta_df.to_excel(writer, index=False, sheet_name="Proje_Bilgisi")
        buffer.seek(0)
        return buffer.getvalue()
    except Exception:
        return None


if "aktif_metin" not in st.session_state:
    st.session_state.aktif_metin = SENARYO_VERILERI["Örnek Set A"]
if "analiz_gecmisi" not in st.session_state:
    st.session_state.analiz_gecmisi = []
if "son_yuklenen_dosya_id" not in st.session_state:
    st.session_state.son_yuklenen_dosya_id = None

# Üst Başlık
st.markdown(
    f"""
    <div class="pwl-banner">
        <div class="pwl-banner-sol">
            {yuvarlak_logo_html(LOGO_DOSYASI)}
            <div>
                <p class="pwl-title">Spektral Nabız</p>
                <p class="pwl-sub">Biyopotansiyel EKG sinyallerini zaman ve spektral frekans düzleminde analiz ederek otonomik dalgalanmaları yorumlayan ve ölçüm eğilimine göre akustik frekans rehberi sunan TÜBİTAK 2204-A çalışma stüdyosu.</p>
            </div>
        </div>
        <div class="pwl-rozet">
            <div><strong>TÜBİTAK 2204-A</strong></div>
            <div>EKG Sinyal Analizi &amp; Frekans Stüdyosu</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Donanım Akışı Göstergesi
st.markdown(
    """
    <div class="pwl-akis-bar">
        <span style="font-weight:700;color:#111111;">Sistem &amp; Donanım Akışı:</span>
        <span class="pwl-akis-adim">1. EKG Sensörü (Biyopotansiyel)</span>
        <span class="pwl-akis-ok">➔</span>
        <span class="pwl-akis-adim">2. ESP32 ADC Örnekleme</span>
        <span class="pwl-akis-ok">➔</span>
        <span class="pwl-akis-adim">3. Ön İşleme &amp; Welch PSD</span>
        <span class="pwl-akis-ok">➔</span>
        <span class="pwl-akis-adim">4. Akustik Frekans Rehberi</span>
    </div>
    """,
    unsafe_allow_html=True,
)

sol_kolon, sag_kolon = st.columns([1.05, 1.45], gap="large")

with sol_kolon:
    with st.container(border=True):
        st.subheader("1. Veri Girişi")

        b1, b2 = st.columns(2)
        if b1.button("Örnek Veri 1", use_container_width=True):
            st.session_state.aktif_metin = SENARYO_VERILERI["Örnek Set A"]
        if b2.button("Örnek Veri 2", use_container_width=True):
            st.session_state.aktif_metin = SENARYO_VERILERI["Örnek Set B"]

        b3, b4 = st.columns(2)
        if b3.button("Örnek Veri 3", use_container_width=True):
            st.session_state.aktif_metin = SENARYO_VERILERI["Örnek Set C"]
        if b4.button("Örnek Veri 4", use_container_width=True):
            st.session_state.aktif_metin = SENARYO_VERILERI["Örnek Set D"]

        olcum_etiketi = st.text_input("Ölçüm Etiketi (Kıyaslama Raporu İçin)", value="Ölçüm Kaydı")

        yuklenen_dosya = st.file_uploader(
            "EKG Veri Dosyası (.txt, .csv, .log)",
            type=["txt", "csv", "log"],
        )

        dosya_yuklendi = False
        if yuklenen_dosya is not None:
            dosya_imzasi = f"{yuklenen_dosya.name}:{yuklenen_dosya.size}"
            if st.session_state.son_yuklenen_dosya_id != dosya_imzasi:
                st.session_state.aktif_metin = yuklenen_dosya.getvalue().decode("utf-8", errors="ignore")
                st.session_state.son_yuklenen_dosya_id = dosya_imzasi
                dosya_yuklendi = True

        ham_metin = st.text_area(
            "Ham EKG ADC Verileri",
            key="aktif_metin",
            height=205,
        )

        p1, p2 = st.columns(2)
        with p1:
            fs = st.number_input("Örnekleme Frekansı (Hz)", min_value=5.0, max_value=1000.0, value=25.0, step=1.0)
        with p2:
            pencere_uzunlugu = st.selectbox("Welch Pencere Boyutu", options=[64, 128, 256], index=2)

        analiz_butonu = st.button("Sinyali Analiz Et", type="primary", use_container_width=True)

        if analiz_butonu:
            prog_col1, prog_col2 = st.columns([3.2, 1])
            bar = prog_col1.progress(0)
            yuzde_yazi = prog_col2.empty()
            for yuzde in (25, 60, 85, 100):
                bar.progress(yuzde)
                yuzde_yazi.markdown(f"**%{yuzde}**")
                time.sleep(0.08)
            time.sleep(0.12)
            bar.empty()
            yuzde_yazi.empty()

    # Yöntem ve Karar Kriterleri Kutusu (Profesyonel Detaylandırma)
    st.markdown(
        """
        <div class="pwl-yontem-kutu">
            <div style="font-weight:800;font-size:1.0rem;margin-bottom:0.45rem;color:#111111;">
                Yöntem ve Karar Kriterleri (Yukarıdan Aşağıya Öncelik Sırası)
            </div>
            <div style="margin-bottom:0.45rem;">1. <strong>174 Hz + 432 Hz (Yüksek Genlik Oynaklığı ve Stres Dengeleme):</strong> Sinyal standart sapmasının &gt; 220 veya tepe-tepe (P2P) genlik farkının &gt; 900 olduğu durumlarda, ani genlik sıçramaları ve yüksek otonomik dalgalanma var kabul edilir. Bu aşamada aşırı hareketliliği yatıştırmak ve ritmi dengelemek amacıyla düşük tonlu 174 Hz ile uyumlu rezonans referansı kabul edilen 432 Hz frekans çifti öncelikli olarak atanır.</div>
            <div style="margin-bottom:0.45rem;">2. <strong>396 Hz (Orta-Yüksek Dalgalanma ve Toparlanma Desteği):</strong> İlk eşik aşılmadığında ancak standart sapma &gt; 130 veya genlik farkı &gt; 420 seviyesindeyse, sinyalde orta düzeyde düzensizlik ve tetikte olma eğilimi değerlendirilir. Bu durumda dalgalanmayı köklendirmek ve toparlanma geçişini desteklemek üzere 396 Hz frekans profili seçilir.</div>
            <div style="margin-bottom:0.45rem;">3. <strong>639 Hz / 741 Hz (Düşük Frekans Bant Baskınlığı ve Zihinsel Ferahlama):</strong> Zaman domenindeki genlik oynaklığı sınırlı kaldığında, Welch güç spektral yoğunluğu (PSD) üzerinden 0.5–4.0 Hz düşük bant ortalamasının (0.5–4.0 Hz ve 4.0–12.0 Hz bantları toplamına oranla) &gt; 0.65 olması sinyal enerjisinin yavaş/düşük frekans bandında yoğunlaştığını gösterir. Durağan ve ağırlaşmış seyri yumuşatmak için 639 Hz / 741 Hz frekans grubu devreye alınır.</div>
            <div>4. <strong>528 Hz (Kararlı Seyir ve Uyumlayıcı Denge):</strong> Üstteki üç kriterden hiçbiri tetiklenmediğinde, ADC genlik dağılımının ve spektral bant dengesinin kararlı bir aralıkta seyrettiği kabul edilir. Mevcut dengeli yapıyı korumak ve uyumlu bir arka plan sunmak için 528 Hz frekans profili önerilir.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with sag_kolon:
    st.subheader("2. Analiz Sonucu ve Frekans Rehberi")

    if analiz_butonu or dosya_yuklendi:
        dizi, atlanan, kirpilmis = sinyal_temizle(ham_metin)
        if len(dizi) < 10:
            st.warning("Analiz için en az 10 adet geçerli sayısal ADC örneği gereklidir.")
        else:
            sonuc = frekans_onerisi_hesapla(dizi, float(fs), int(pencere_uzunlugu))
            yt = YOUTUBE_PLAYLISTLERI.get(sonuc["profil_kod"], YOUTUBE_PLAYLISTLERI["528"])

            st.session_state.analiz_gecmisi.append(
                {
                    "etiket": olcum_etiketi.strip() or f"Ölçüm {len(st.session_state.analiz_gecmisi) + 1}",
                    "zaman": datetime.now().strftime("%H:%M:%S"),
                    "fs": float(fs),
                    "ornek_sayisi": len(dizi),
                    "ortalama": sonuc["ortalama"],
                    "sapma": sonuc["sapma"],
                    "genlik_farki": sonuc["genlik_farki"],
                    "rms": sonuc["rms"],
                    "dusuk_bant": sonuc["dusuk_bant"],
                    "orta_bant": sonuc["orta_bant"],
                    "dusuk_bant_orani": sonuc["dusuk_bant_orani"],
                    "baskin_frekans": sonuc["baskin_frekans"],
                    "profil": sonuc["profil"],
                    "duygu_durumu": sonuc["duygu_durumu"],
                    "frekans_etiketi": sonuc["frekans_etiketi"],
                    "protokol": sonuc["protokol"],
                }
            )
            st.session_state.analiz_gecmisi = st.session_state.analiz_gecmisi[-10:]

            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Geçerli Örnek", f"{len(dizi)}")
            m2.metric("Std. Sapma", f"{sonuc['sapma']:.1f}")
            m3.metric("Genlik Farkı", f"{sonuc['genlik_farki']:.0f}")
            m4.metric("Önerilen Frekans", sonuc["frekans_etiketi"])

            st.markdown(
                f"""
                <div class="pwl-sonuc-kutu">
                    <div style="font-size:1.12rem;font-weight:800;margin-bottom:0.3rem;color:#111111;">
                        {sonuc['protokol']} — {sonuc['duygu_durumu']}
                    </div>
                    <div style="font-size:0.93rem;color:#111111;">{sonuc['gerekce']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            st.link_button(yt["buton"], url=yt["url"], use_container_width=True)

            rapor_col1, rapor_col2 = st.columns(2)
            with rapor_col1:
                rapor_icerik = kiyaslama_raporu_olustur(st.session_state.analiz_gecmisi)
                st.download_button(
                    f"Kıyaslama Raporu (.txt) [{len(st.session_state.analiz_gecmisi)} Kayıt]",
                    data=rapor_icerik,
                    file_name="spektral_nabiz_kiyaslama_raporu.txt",
                    mime="text/plain",
                    use_container_width=True,
                )
            with rapor_col2:
                excel_icerik = kiyaslama_excel_olustur(st.session_state.analiz_gecmisi)
                if excel_icerik is not None:
                    st.download_button(
                        "Kıyaslama Tablosu (.xlsx)",
                        data=excel_icerik,
                        file_name="spektral_nabiz_kiyaslama_raporu.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        use_container_width=True,
                    )
                else:
                    st.button("Kıyaslama Tablosu (.xlsx)", disabled=True, use_container_width=True)

            if atlanan > 0:
                st.caption(f"Sayısal olmayan {atlanan} satır ayıklandı.")
            if kirpilmis:
                st.caption(f"Arayüz akıcılığı için ilk {MAKS_ORNEK_SAYISI} örnek işlendi.")

            t1, t2, t3, t4 = st.tabs(["EKG Dalga Formu", "Spektral Yoğunluk (PSD)", "Metrikler", "Kıyaslama Geçmişi"])
            with t1:
                ekg_fig = ekg_grafik_olustur(dizi, float(fs))
                if ekg_fig is not None:
                    st.pyplot(ekg_fig, use_container_width=True)
                    plt.close(ekg_fig)
                else:
                    st.line_chart(pd.DataFrame({"EKG ADC": dizi}), height=240, color="#00e640")
            with t2:
                psd_fig = psd_grafik_olustur(sonuc["freqs"], sonuc["psd"])
                if psd_fig is not None:
                    st.pyplot(psd_fig, use_container_width=True)
                    plt.close(psd_fig)
                else:
                    st.line_chart(
                        pd.DataFrame({"PSD": sonuc["psd"]}, index=np.round(sonuc["freqs"], 2)),
                        height=240,
                        color="#00e640",
                    )
            with t3:
                st.dataframe(
                    pd.DataFrame(
                        {
                            "Metrik": [
                                "Ortalama (Mean)",
                                "Medyan (Median)",
                                "Standart Sapma (Std)",
                                "Genlik Aralığı",
                                "RMS",
                                "0.5–4.0 Hz Bant Ortalaması",
                                "4.0–12.0 Hz Bant Ortalaması",
                                "0.5–4.0 Hz Bant Oranı",
                                "Baskın Frekans (Hz)",
                            ],
                            "Değer": [
                                round(sonuc["ortalama"], 2),
                                round(sonuc["medyan"], 2),
                                round(sonuc["sapma"], 2),
                                round(sonuc["genlik_farki"], 2),
                                round(sonuc["rms"], 2),
                                round(sonuc["dusuk_bant"], 4),
                                round(sonuc["orta_bant"], 4),
                                round(sonuc["dusuk_bant_orani"], 2),
                                round(sonuc["baskin_frekans"], 2),
                            ],
                        }
                    ),
                    use_container_width=True,
                    hide_index=True,
                )
            with t4:
                gecmis_df = pd.DataFrame(
                    [
                        {
                            "Etiket": k["etiket"],
                            "Saat": k["zaman"],
                            "Std. Sapma": round(k["sapma"], 1),
                            "Genlik": round(k["genlik_farki"], 0),
                            "Profil": k["profil"],
                            "Frekans": k["frekans_etiketi"],
                        }
                        for k in st.session_state.analiz_gecmisi
                    ]
                )
                st.dataframe(gecmis_df, use_container_width=True, hide_index=True)
    else:
        st.info("Sol panelden veri seçebilir veya **Sinyali Analiz Et** butonuna basabilirsin.")

# Alt Bilgi ve Atatürk Sözü
st.markdown(
    """
    <div class="pwl-footer">
        <div><span class="pwl-bej-vurgu">Proje Kapsamı:</span> Bu web uygulaması <span class="pwl-bej-vurgu">TÜBİTAK 2204-A</span> projesi kapsamında geliştirilmiştir.</div>
        <div><strong>Proje Ekibi:</strong> Berat Duran, Çağdaş Özkan, Ecrin Hatice Şahin</div>
        <div><strong>Danışman Öğretmen:</strong> Adem Er</div>
        <div style="font-size:0.83rem;color:#262626;margin-top:0.2rem;">Not: Araştırma ve prototip çalışmasıdır; tıbbi tanı veya tedavi yerine geçmez.</div>
        <div class="pwl-ataturk">
            “Bütün ümidim gençliktedir.” — <strong>Mustafa Kemal Atatürk</strong>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)