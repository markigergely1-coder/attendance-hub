import streamlit as st
from modules.database import get_user_clubs, create_club
from modules.auth import get_current_user, require_auth

def handle_create_club(user_email):
    with st.expander("✨ Új Klub / Csapat Létrehozása", expanded=True):
        st.markdown("Hozd létre a saját csapatodat, és kezdd el a menedzselését!")
        with st.form("create_club_form"):
            club_name = st.text_input("Klub neve (pl. Pénteki Foci)")
            currency = st.selectbox("Pénznem", ["HUF", "EUR", "USD"])
            ticket_price = st.number_input("Alapértelmezett jegyár (alkalmanként)", min_value=0, step=500, value=2000)
            
            submit = st.form_submit_button("Klub Létrehozása", type="primary")
            if submit:
                if club_name:
                    try:
                        club_id = create_club({
                            "name": club_name,
                            "currency": currency,
                            "ticket_price": ticket_price
                        }, user_email)
                        st.success(f"A '{club_name}' klub sikeresen létrejött!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Hiba a klub létrehozásakor: {e}")
                else:
                    st.error("Kérlek add meg a klub nevét!")

def render_club_manager():
    require_auth()
    
    user = get_current_user()
    user_email = user['email']
    
    st.header("🏢 Klubválasztó / Workspace")
    
    st.write("Kérjük, válaszd ki a klubot, amellyel dolgozni szeretnél, vagy hozz létre egy újat.")
    
    clubs = get_user_clubs(user_email)
    
    if clubs:
        st.subheader("Saját Klubjaid")
        club_options = {c["id"]: c["name"] for c in clubs}
        selected_club_id = st.selectbox("Klub kiválasztása", options=list(club_options.keys()), format_func=lambda x: club_options[x])
        
        if st.button("Belépés a Klubba"):
            selected_club = next(c for c in clubs if c["id"] == selected_club_id)
            st.session_state.current_club = selected_club
            st.rerun()
    else:
        st.info("Jelenleg még nem vagy tagja és nem adminisztrálsz egyetlen klubot sem.")
        
    st.divider()
    handle_create_club(user_email)
