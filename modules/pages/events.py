import streamlit as st
from datetime import datetime
from modules.database import get_events, create_event, get_members, save_attendances

def render_events_page():
    st.title("📅 Események és Jelenlét")
    
    current_club = st.session_state.get('current_club')
    if not current_club:
        st.error("Nincs kiválasztva klub.")
        return
        
    club_id = current_club['id']
    members = get_members(club_id)
    
    if not members:
        st.warning("Mielőtt eseményt hoznál létre, kérlek vegyél fel tagokat a klubba!")
        return
    
    with st.expander("Új Esemény Kiírása", expanded=False):
        with st.form("new_event_form"):
            default_date = datetime.now()
            event_date = st.date_input("Esemény Dátuma", value=default_date)
            event_name = st.text_input("Esemény Neve (Opcionális, pl. Kedd Esti Röpi)", 
                                       placeholder=f"Edzés - {event_date.strftime('%Y. %m. %d.')}")
            
            submit = st.form_submit_button("Esemény Létrehozása", type="primary")
            if submit:
                name_to_save = event_name if event_name else f"Edzés - {event_date.strftime('%Y. %m. %d.')}"
                
                # event date as timestamp or string, for simplicity let's use isoformat string
                event_data = {
                    "name": name_to_save,
                    "date": event_date.isoformat(),
                    "attendees": []
                }
                create_event(club_id, event_data)
                st.success("Esemény sikeresen létrehozva!")
                st.rerun()

    st.subheader("Korábbi és Aktuális Események")
    events = get_events(club_id)
    
    if not events:
        st.info("Még nincs rögzítve egyetlen esemény sem.")
        return
        
    # Egy választóval az események között
    event_options = {e['id']: f"{e['name']} ({e['date']})" for e in events}
    selected_event_id = st.selectbox("Válassz eseményt a jelenlét kezeléséhez:", options=list(event_options.keys()), format_func=lambda x: event_options[x])
    
    if selected_event_id:
        selected_event = next(e for e in events if e['id'] == selected_event_id)
        
        st.markdown(f"### Jelenléti Ív: {selected_event['name']}")
        
        current_attendees = selected_event.get("attendees", [])
        
        with st.form(f"attendance_form_{selected_event_id}"):
            st.write("Jelöld be, ki volt jelen az eseményen:")
            
            selected_members = []
            for m in members:
                is_present = st.checkbox(f"{m['name']} ({m.get('email', 'Nincs email')})", 
                                         value=m['id'] in current_attendees,
                                         key=f"check_{selected_event_id}_{m['id']}")
                if is_present:
                    selected_members.append(m['id'])
                    
            submit_attendance = st.form_submit_button("Jelenlét Mentése", type="primary")
            if submit_attendance:
                save_attendances(club_id, selected_event_id, selected_members)
                st.success("Jelenléti ív sikeresen frissítve!")
                st.rerun()
