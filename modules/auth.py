import streamlit as st

def init_session_state():
    """A bejelentkezési adatok inicializálása a session-ben."""
    if 'user' not in st.session_state:
        st.session_state.user = None
    if 'current_club' not in st.session_state:
        st.session_state.current_club = None

def login_with_email(email: str):
    """Egyszerű e-mail alapú bejelentkezés (Teszt / Dev fázisra)."""
    # Később ide jön az igazi Firebase / Google OAuth token validáció
    st.session_state.user = {
        "email": email.lower().strip(),
        "name": email.split("@")[0].capitalize()
    }
    st.rerun()

def logout():
    """Kijelentkezés és session törlése."""
    st.session_state.user = None
    st.session_state.current_club = None
    st.rerun()

def get_current_user():
    """Visszaadja a jelenlegi auth payload-ot, ha van."""
    return st.session_state.get('user', None)

def require_auth():
    """UI helper: letiltja a továbbhaladást, ha nincs belépve."""
    if not get_current_user():
        st.error("🔒 Kérlek, jelentkezz be az alkalmazás használatához!")
        st.stop()
