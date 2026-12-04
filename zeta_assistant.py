from __future__ import annotations
import streamlit as st
import streamlit.components.v1 as components
from pathlib import Path
from voice_service import synthesize_turkish

_component = components.declare_component(
    "spektral_zeta", path=str(Path(__file__).parent / "zeta_component")
)

def execute_voice_command(command: str):
    normalized = " ".join(command.lower().strip().split())
    if any(x in normalized for x in ("veriyi analiz et", "analiz et")):
        st.session_state["zeta_action"] = "analyze"
        return "Analiz ekranı hazırlanıyor."
    if "denek" in normalized and ("bitir" in normalized or "sonraki" in normalized):
        st.session_state["zeta_action"] = "finish_subject"
        return "Denek ölçümünü kaydetme komutu alındı. Ekrandaki ölçüm geçerliliği kontrol edilecek."
    if "raporları aç" in normalized or "geçmişi aç" in normalized:
        st.session_state.active_page = "Geçmiş / Raporlar"
        return "Geçmiş raporlar ekranı açılıyor."
    return "Bu komutu henüz tanımıyorum."

def render_zeta():
    st.markdown("### Z E T A  ·  VOICE INTERFACE")
    st.caption("Mikrofon izni verildiğinde iki hafif alkışla etkinleşir; ardından “Zeta” ve komutunu söyle.")
    event = _component(key="zeta_component", default=None)
    if isinstance(event, dict) and event.get("command"):
        reply = execute_voice_command(event["command"])
        st.session_state.zeta_last_reply = reply
        try:
            st.session_state.zeta_reply_audio = synthesize_turkish(reply)
        except Exception as exc:
            st.session_state.zeta_voice_error = str(exc)
        st.rerun()
    st.info(st.session_state.get("zeta_last_reply", "Zeta hazır. İki alkıştan sonra “Zeta” diyerek komut verebilirsiniz."))
    if st.session_state.get("zeta_voice_error"):
        st.caption(f"Sesli yanıt kullanılamadı: {st.session_state.zeta_voice_error}")
    audio = st.session_state.get("zeta_reply_audio")
    if audio:
        st.audio(audio, format="audio/mpeg")
