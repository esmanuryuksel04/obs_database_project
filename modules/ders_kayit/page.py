import streamlit as st

def render_ders_kayit_page():
    st.header("Ogrenci Ders Kayit (Yusuf)")
    student_id = st.session_state["user"]["profile_id"]
    st.info(f"Giris yapan student_id: {student_id} — Ders kayit modulu buraya eklenecek.")