import streamlit as st
from modules.database import get_members, add_member, delete_member

def render_members_page():
    st.title("👥 Tagok Kezelése")
    
    current_club = st.session_state.get('current_club')
    if not current_club:
        st.error("Nincs kiválasztva klub.")
        return
        
    club_id = current_club['id']
    
    # Új tag hozzáadása
    with st.expander("Új Tag Hozzáadása", expanded=False):
        with st.form("new_member_form"):
            col1, col2 = st.columns(2)
            with col1:
                name = st.text_input("Név")
                email = st.text_input("E-mail (opcionális)")
            with col2:
                has_custom_price = st.checkbox("Egyedi Jegyár", help="Pipáld be, ha ez a tag nem a klub alap jegyárát fizeti (pl. diák).")
                custom_price = st.number_input("Egyedi Jegyár", min_value=0, step=500, value=current_club['ticket_price'])
            
            submit = st.form_submit_button("Hozzáadás", type="primary")
            if submit:
                if name:
                    member_data = {
                        "name": name,
                        "email": email,
                    }
                    if has_custom_price:
                        member_data["custom_ticket_price"] = custom_price
                        
                    add_member(club_id, member_data)
                    st.success(f"{name} sikeresen hozzáadva!")
                    st.rerun()
                else:
                    st.error("A név megadása kötelező!")

    st.subheader("Aktív Tagok")
    members = get_members(club_id)
    
    if not members:
        st.info("Még nincsenek tagok a klubban.")
        return
        
    for member in members:
        colA, colB, colC = st.columns([3, 2, 1])
        with colA:
            st.markdown(f"**{member['name']}**")
            if member.get('email'):
                st.caption(member['email'])
        with colB:
            if 'custom_ticket_price' in member:
                st.write(f"🏷️ Egyedi ár: {member['custom_ticket_price']} {current_club['currency']}")
            else:
                st.write(f"Alap ár: {current_club['ticket_price']} {current_club['currency']}")
        with colC:
            if st.button("Törlés", key=f"del_{member['id']}", type="secondary"):
                delete_member(club_id, member['id'])
                st.rerun()
        st.divider()
