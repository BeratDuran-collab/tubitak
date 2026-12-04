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
    st.markdown("### Zeta — Sesli Araştırma Asistanı")
    st.caption("Mikrofon izni, aşağıdaki düğmeye basıldığında tarayıcı tarafından istenir. Komutlar yerel olarak tanınır.")
    event = _component(key="zeta_component", default=None)
    if isinstance(event, dict) and event.get("command"):
        reply = execute_voice_command(event["command"])
        st.session_state.zeta_last_reply = reply
        try:
            audio_bytes = synthesize_turkish(reply)
            st.session_state.zeta_reply_audio = audio_bytes
        except Exception as exc:
            st.session_state.zeta_voice_error = str(exc)
        st.rerun()
    st.info(st.session_state.get("zeta_last_reply", "Zeta hazır. İki alkıştan sonra “Zeta” diyerek komut verebilirsiniz."))
    if st.session_state.get("zeta_reply_audio"):
        st.audio(st.session_state.zeta_reply_audio, format="audio/mpeg")
    if st.session_state.get("zeta_voice_error"):
        st.caption("Sesli yanıt için ElevenLabs anahtarı gerekli: " + st.session_state.zeta_voice_error)
    st.markdown("Desteklenen komutlar: **“Zeta, veriyi analiz et”**, **“Zeta, raporları aç”**, **“Zeta, Denek 1’i bitir”**.")
