from __future__ import annotations
import hashlib, secrets, urllib.parse
import requests
import streamlit as st
from config import secret

IDENTITY_URL = "https://identitytoolkit.googleapis.com/v1"
TOKEN_URL = "https://securetoken.googleapis.com/v1/token"

def api_key():
    key = secret("FIREBASE_API_KEY")
    if not key:
        raise RuntimeError("FIREBASE_API_KEY, .streamlit/secrets.toml dosyasında tanımlanmalı.")
    return key

def _post(url, payload):
    response = requests.post(url, json=payload, timeout=12)
    data = response.json() if response.content else {}
    if not response.ok:
        message = data.get("error", {}).get("message", "Kimlik doğrulama başarısız.")
        raise RuntimeError(message)
    return data

def email_sign_up(email, password):
    return _post(f"{IDENTITY_URL}/accounts:signUp?key={api_key()}",
                 {"email": email, "password": password, "returnSecureToken": True})

def email_sign_in(email, password):
    return _post(f"{IDENTITY_URL}/accounts:signInWithPassword?key={api_key()}",
                 {"email": email, "password": password, "returnSecureToken": True})

def refresh_session(refresh_token):
    return _post(f"{TOKEN_URL}?key={api_key()}",
                 {"grant_type": "refresh_token", "refresh_token": refresh_token})

def google_start_url():
    client_id = secret("GOOGLE_CLIENT_ID")
    redirect_uri = secret("GOOGLE_REDIRECT_URI")
    if not client_id or not redirect_uri:
        raise RuntimeError("Google OAuth için GOOGLE_CLIENT_ID ve GOOGLE_REDIRECT_URI ayarlanmalı.")
    state = secrets.token_urlsafe(24)
    verifier = secrets.token_urlsafe(48)
    challenge = hashlib.sha256(verifier.encode()).digest()
    import base64
    challenge_b64 = base64.urlsafe_b64encode(challenge).decode().rstrip("=")
    st.session_state.google_oauth_state = state
    st.session_state.google_pkce_verifier = verifier
    params = {
        "client_id": client_id, "redirect_uri": redirect_uri,
        "response_type": "code", "scope": "openid email profile",
        "state": state, "code_challenge": challenge_b64,
        "code_challenge_method": "S256", "prompt": "select_account"
    }
    return "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode(params)

def google_finish(code, state):
    if not state or state != st.session_state.get("google_oauth_state"):
        raise RuntimeError("Google oturum doğrulaması başarısız (state uyuşmazlığı).")
    response = requests.post("https://oauth2.googleapis.com/token", data={
        "code": code, "client_id": secret("GOOGLE_CLIENT_ID"),
        "client_secret": secret("GOOGLE_CLIENT_SECRET"),
        "redirect_uri": secret("GOOGLE_REDIRECT_URI"),
        "grant_type": "authorization_code",
        "code_verifier": st.session_state.google_pkce_verifier
    }, timeout=12)
    data = response.json()
    if not response.ok or not data.get("id_token"):
        raise RuntimeError("Google kimlik doğrulama kodu alınamadı.")
    return _post(f"{IDENTITY_URL}/accounts:signInWithIdp?key={api_key()}",
        {"postBody": "id_token=" + urllib.parse.quote(data["id_token"]) +
                     "&providerId=google.com", "requestUri": secret("GOOGLE_REDIRECT_URI"),
         "returnIdpCredential": True, "returnSecureToken": True})

def logout():
    for key in ("auth_user", "auth_token", "refresh_token", "google_oauth_state",
                "google_pkce_verifier", "subject_records"):
        st.session_state.pop(key, None)

def render_auth_gate():
    qp = st.query_params
    if qp.get("code") and qp.get("state") and not st.session_state.get("auth_user"):
        try:
            result = google_finish(qp["code"], qp["state"])
            st.session_state.auth_user = {"uid": result["localId"], "email": result.get("email", ""),
                                          "name": result.get("displayName", "")}
            st.session_state.auth_token = result["idToken"]
            st.session_state.refresh_token = result["refreshToken"]
            st.query_params.clear()
            st.rerun()
        except Exception as exc:
            st.error(f"Google ile giriş tamamlanamadı: {exc}")
    if st.session_state.get("auth_user"):
        return True
    st.title("Spektral Nabız'a giriş")
    st.caption("Araştırma verilerini kullanıcı hesabına göre ayırmak için giriş yapın.")
    tab1, tab2 = st.tabs(["Giriş Yap", "Hesap Oluştur"])
    with tab1:
        email = st.text_input("E-posta", key="login_email")
        password = st.text_input("Şifre", type="password", key="login_password")
        if st.button("Giriş Yap", type="primary", use_container_width=True):
            try:
                result = email_sign_in(email.strip(), password)
                st.session_state.auth_user = {"uid": result["localId"], "email": result["email"],
                                              "name": result.get("displayName", "")}
                st.session_state.auth_token = result["idToken"]
                st.session_state.refresh_token = result["refreshToken"]
                st.rerun()
            except Exception as exc:
                st.error(f"Giriş yapılamadı: {exc}")
    with tab2:
        new_email = st.text_input("E-posta adresi", key="signup_email")
        new_password = st.text_input("Şifre (en az 6 karakter)", type="password", key="signup_password")
        if st.button("Hesap Oluştur", type="primary", use_container_width=True):
            try:
                result = email_sign_up(new_email.strip(), new_password)
                st.session_state.auth_user = {"uid": result["localId"], "email": result["email"], "name": ""}
                st.session_state.auth_token = result["idToken"]
                st.session_state.refresh_token = result["refreshToken"]
                st.rerun()
            except Exception as exc:
                st.error(f"Hesap oluşturulamadı: {exc}")
    try:
        url = google_start_url()
        st.link_button("Google ile devam et", url, use_container_width=True)
    except Exception as exc:
        st.info(f"Google girişi henüz yapılandırılmadı: {exc}")
    st.caption("Bu prototip tıbbi tanı veya tedavi amacıyla kullanılmaz.")
    return False
