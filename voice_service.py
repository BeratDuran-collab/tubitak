from __future__ import annotations
import requests
import streamlit as st
from config import secret, ELEVENLABS_VOICE_ID

def synthesize_turkish(text: str) -> bytes:
    api_key = secret("ELEVENLABS_API_KEY")
    if not api_key:
        raise RuntimeError("ELEVENLABS_API_KEY secrets.toml içinde tanımlı değil.")
    voice_id = secret("ELEVENLABS_VOICE_ID", ELEVENLABS_VOICE_ID)
    response = requests.post(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}",
        headers={"xi-api-key": api_key, "Content-Type": "application/json",
                 "Accept": "audio/mpeg"},
        json={"text": text, "model_id": "eleven_multilingual_v2",
              "voice_settings": {"stability": 0.55, "similarity_boost": 0.8}},
        timeout=30
    )
    response.raise_for_status()
    return response.content
