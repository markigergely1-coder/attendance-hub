import streamlit as st
from modules.auth import login_with_email, get_current_user, logout

def render_login_page():
    st.title("SaaS Jelenlét és Pénzügy 🚀")
    
    user = get_current_user()
    
    if user:
        st.success(f"Bejelentkezve mint: **{user['email']}**")
        if st.button("Kijelentkezés", type="secondary"):
            logout()
    else:
        st.info("Kérlek jelentkezz be a rendszer használatához.")
        
        with st.form("login_form"):
            st.markdown("### Google Belépés Szimuláció")
            email = st.text_input("Teszt E-mail cím")
            submit = st.form_submit_button("Belépés", type="primary")
            
            if submit:
                if email and "@" in email:
                    login_with_email(email)
                else:
                    st.error("Érvényes e-mail címet adj meg!")
