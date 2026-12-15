import streamlit as st

def render_transkript_page():
    st.header("Ogrenci Transkript & Notlar (Seyda)")
    student_id = st.session_state["user"]["profile_id"]
    st.info(f"Giris yapan student_id: {student_id} — Transkript ekrani buraya eklenecek.")

def render_rapor_page():
    st.header("Ders Basari Raporlari & Istatistikler (Seyda)")
    st.info("Istatistik ve rapor sorgulari buraya eklenecek.")