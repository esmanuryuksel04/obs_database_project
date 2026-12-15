import streamlit as st
from db import run_query
from modules.admin.page import render_admin_page
from modules.ders_kayit.page import render_ders_kayit_page
from modules.not_giris.page import render_not_giris_page
from modules.transkript.page import render_transkript_page, render_rapor_page

st.set_page_config(page_title="OBS - Ogrenci Bilgi Sistemi", layout="wide")


def login_user(email, password):
    df = run_query(
        "SELECT user_id_, email, role_ FROM USERS WHERE email = ? AND password_hash = ?",
        (email, password),
    )
    if df.empty:
        return None

    row = df.iloc[0]
    user = {
        "user_id": int(row["user_id_"]),
        "email": row["email"],
        "role": row["role_"],
        "profile_id": None,
        "full_name": row["email"],
    }

    if user["role"] == "student":
        stu = run_query(
            "SELECT student_id, first_name, last_name, student_number FROM STUDENTS WHERE user_id_ = ?",
            (user["user_id"],),
        )
        if not stu.empty:
            user["profile_id"] = int(stu.iloc[0]["student_id"])
            user["full_name"] = f"{stu.iloc[0]['first_name']} {stu.iloc[0]['last_name']}"
            user["student_number"] = stu.iloc[0]["student_number"]

    elif user["role"] == "instructor":
        ins = run_query(
            "SELECT instructor_id, title, first_name, last_name FROM INSTRUCTORS WHERE user_id_ = ?",
            (user["user_id"],),
        )
        if not ins.empty:
            user["profile_id"] = int(ins.iloc[0]["instructor_id"])
            title = ins.iloc[0]["title"] or ""
            user["full_name"] = f"{title} {ins.iloc[0]['first_name']} {ins.iloc[0]['last_name']}".strip()

    return user


def show_login_page():
    st.title("Ogrenci Bilgi Sistemi (OBS)")
    st.subheader("Giris Yap")

    with st.form("login_form"):
        email = st.text_input("E-posta")
        password = st.text_input("Sifre", type="password")
        submitted = st.form_submit_button("Giris")

    if submitted:
        try:
            user = login_user(email.strip(), password)
            if user:
                st.session_state["user"] = user
                st.rerun()
            else:
                st.error("E-posta veya sifre hatali.")
        except Exception as e:
            st.error(f"Veritabani baglanti hatasi: {e}")


# ---- ANA AKIS ----
if "user" not in st.session_state:
    show_login_page()
else:
    user = st.session_state["user"]
    role = user["role"]

    st.sidebar.title("OBS Menusu")
    st.sidebar.write(f"**{user['full_name']}**")
    st.sidebar.caption(f"Rol: {role.upper()}")

    if role == "admin":
        pages = {
            "Admin Paneli": render_admin_page,
            "Ders Basari Raporlari": render_rapor_page,
        }
    elif role == "student":
        pages = {
            "Ders Kayit": render_ders_kayit_page,
            "Transkript & Notlarim": render_transkript_page,
        }
    elif role == "instructor":
        pages = {
            "Not Girisi": render_not_giris_page,
            "Ders Basari Raporlari": render_rapor_page,
        }
    else:
        pages = {}

    selected = st.sidebar.radio("Sayfalar", list(pages.keys()))

    if st.sidebar.button("Cikis Yap"):
        del st.session_state["user"]
        st.rerun()

    pages[selected]()