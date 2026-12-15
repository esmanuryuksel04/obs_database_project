import streamlit as st

def render_not_giris_page():
    st.header("Akademisyen Not Girisi (Sevval)")
    instructor_id = st.session_state["user"]["profile_id"]
    st.info(f"Giris yapan instructor_id: {instructor_id} — Not giris modulu buraya eklenecek.")