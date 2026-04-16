import streamlit as st
import pandas as pd
from modules.database import get_members, get_events

def render_dashboard():
    st.title("📊 Pénzügyi és Jelenléti Összesítő")
    
    current_club = st.session_state.get('current_club')
    if not current_club:
        st.error("Nincs kiválasztva klub.")
        return
        
    club_id = current_club['id']
    members = get_members(club_id)
    events = get_events(club_id)
    
    st.markdown(f"### {current_club['name']} Áttekintő")
    st.write(f"**Pénznem:** {current_club['currency']}")
    st.write(f"**Alap jegyár:** {current_club['ticket_price']} {current_club['currency']}")
    
    if not members or not events:
        st.info("Kérlek először vegyél fel tagokat és rögzíts eseményeket a menüben, hogy megjelenjenek a statisztikák!")
        return

    # Kiszámoljuk az összesített jelenléteket (tartozásokat)
    # Minden egyes részvétel a tagnak "kerül" a beállított custom árába vagy az alap árba.
    
    member_dict = {m['id']: m for m in members}
    debts = {m['id']: 0 for m in members}
    attendances_count = {m['id']: 0 for m in members}
    
    total_events = len(events)
    total_attendances = 0
    
    for e in events:
        attendees = e.get("attendees", [])
        for m_id in attendees:
            if m_id in member_dict:
                attendances_count[m_id] += 1
                total_attendances += 1
                price = member_dict[m_id].get("custom_ticket_price", current_club['ticket_price'])
                debts[m_id] += int(price)
                
    st.divider()
    st.subheader("💰 Tartozások / Elszámolás")
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Összes Regisztrált Tag", len(members))
    col2.metric("Összes Megrendezett Esemény", total_events)
    col3.metric("Összes Jelenlét (fő)", total_attendances)
    
    # Tartozások táblázata
    table_data = []
    for m in members:
        m_id = m['id']
        table_data.append({
            "Név": m['name'],
            "Jelenlétek Száma": attendances_count[m_id],
            "Tartozás": f"{debts[m_id]:,} {current_club['currency']}"
        })
        
    df_debts = pd.DataFrame(table_data)
    # Csak azokat mutatjuk, akiknek van jelenléte vagy tartozása
    df_active = df_debts[df_debts["Jelenlétek Száma"] > 0].sort_values(by="Jelenlétek Száma", ascending=False).reset_index(drop=True)
    
    if not df_active.empty:
        st.dataframe(df_active, use_container_width=True)
    else:
        st.info("Még egyetlen jelenlét sincs rögzítve az eseményeken.")
        
    # Később ide jöhetnek a grafikonok (charts.py hívásai)
