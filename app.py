import streamlit as st
from modules.auth import init_session_state, get_current_user, logout
from modules.database import init_firebase
from modules.pages.login import render_login_page
from modules.pages.club_manager import render_club_manager
from modules.pages.dashboard import render_dashboard
from modules.pages.members import render_members_page
from modules.pages.events import render_events_page

st.set_page_config(
    page_title="Jelenlét & Pénzügy SaaS",
    page_icon="🏅",
    layout="wide"
)

# Inicializálás
init_firebase()
init_session_state()

user = get_current_user()
current_club = st.session_state.get('current_club', None)

# --- Sidebar Navigáció ---
with st.sidebar:
    st.title("🏅 Rendszer")
    if user:
        st.write(f"Szia, **{user['name']}**!")
        
        if current_club:
            st.success(f"Aktív klub:\n**{current_club['name']}**")
            
            st.divider()
            page = st.radio("Menü", ["Áttekintés", "Tagok Kezelése", "Események és Jelenlét"])
            
            st.divider()
            if st.button("Váltás másik klubra", use_container_width=True):
                st.session_state.current_club = None
                st.rerun()
                
        st.divider()
        if st.button("Kijelentkezés", type="secondary", use_container_width=True):
            logout()
    else:
        st.info("Nem vagy bejelentkezve.")

# --- Fő Tartalom (Routing) ---
if not user:
    render_login_page()
elif not current_club:
    render_club_manager()
else:
    # 3. Klub Belső Oldalak
    if page == "Áttekintés":
        render_dashboard()
    elif page == "Tagok Kezelése":
        render_members_page()
    elif page == "Események és Jelenlét":
        render_events_page()
