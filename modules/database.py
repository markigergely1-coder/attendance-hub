import streamlit as st
import firebase_admin
from firebase_admin import credentials, firestore

def init_firebase():
    """Inicializálja a Firebase Admin SDK-t Streamlit secretsből."""
    if not firebase_admin._apps:
        try:
            if "firebase" in st.secrets:
                key_dict = dict(st.secrets["firebase"])
                # Kezeljük a sortöréseket a private_key-ben, ha szükséges
                if "\\n" in key_dict["private_key"]:
                    key_dict["private_key"] = key_dict["private_key"].replace('\\n', '\n')
                
                cred = credentials.Certificate(key_dict)
                firebase_admin.initialize_app(cred)
            else:
                st.warning("⚠️ Hiányzó Firebase konfiguráció a `.streamlit/secrets.toml` fájlból.")
        except Exception as e:
            st.error(f"Hiba a Firebase inicializálásakor: {e}")

def get_db():
    if not firebase_admin._apps:
        init_firebase()
    
    if firebase_admin._apps:
        try:
            return firestore.client()
        except ValueError:
            return None
    return None

def get_user_clubs(user_email: str) -> list:
    """Lekéri azokat a klubokat, ahol a megadott felhasználó admin."""
    db = get_db()
    if not db:
        return []
    
    try:
        clubs_ref = db.collection('clubs')
        query = clubs_ref.where('admins', 'array_contains', user_email).get()
        return [{"id": club.id, **club.to_dict()} for club in query]
    except Exception as e:
        st.error(f"Hiba a klubok lekérésekor: {e}")
        return []

def create_club(club_data: dict, admin_email: str) -> str:
    """Új klub létrehozása."""
    db = get_db()
    if not db:
        raise Exception("Nincs adatbázis kapcsolat")
        
    club_ref = db.collection('clubs').document()
    
    club_doc = {
        "name": club_data.get("name", "Névtelen Klub"),
        "currency": club_data.get("currency", "HUF"),
        "ticket_price": int(club_data.get("ticket_price", 0)),
        "admins": [admin_email],
        "created_at": firestore.SERVER_TIMESTAMP
    }
    
    club_ref.set(club_doc)
    return club_ref.id

def add_member(club_id: str, member_data: dict) -> str:
    db = get_db()
    if not db: return None
    ref = db.collection('clubs').document(club_id).collection('members').document()
    member_data['created_at'] = firestore.SERVER_TIMESTAMP
    ref.set(member_data)
    return ref.id

def get_members(club_id: str) -> list:
    db = get_db()
    if not db: return []
    query = db.collection('clubs').document(club_id).collection('members').get()
    return [{"id": doc.id, **doc.to_dict()} for doc in query]

def update_member(club_id: str, member_id: str, member_data: dict):
    db = get_db()
    if db:
        db.collection('clubs').document(club_id).collection('members').document(member_id).update(member_data)

def delete_member(club_id: str, member_id: str):
    db = get_db()
    if db:
        db.collection('clubs').document(club_id).collection('members').document(member_id).delete()

def create_event(club_id: str, event_data: dict) -> str:
    db = get_db()
    if not db: return None
    ref = db.collection('clubs').document(club_id).collection('events').document()
    event_data['created_at'] = firestore.SERVER_TIMESTAMP
    ref.set(event_data)
    return ref.id

def get_events(club_id: str) -> list:
    db = get_db()
    if not db: return []
    query = db.collection('clubs').document(club_id).collection('events').order_by('date', direction=firestore.Query.DESCENDING).get()
    return [{"id": doc.id, **doc.to_dict()} for doc in query]

def save_attendances(club_id: str, event_id: str, present_member_ids: list):
    """Elmenti a jelenlétet a megadott eseményhez."""
    db = get_db()
    if db:
        db.collection('clubs').document(club_id).collection('events').document(event_id).update({
            "attendees": present_member_ids
        })

