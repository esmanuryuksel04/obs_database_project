import streamlit as st
from db import run_query
from modules.admin.page import render_admin_page
from modules.ders_kayit.page import render_ders_kayit_page
from modules.not_giris.page import render_not_giris_page
from modules.transkript.page import render_transkript_page, render_rapor_page

st.set_page_config(page_title="SIS - Student Information System", layout="wide")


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
    st.title("Student Information System (SIS)")
    st.subheader("Sign In")

    with st.form("login_form"):
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login")

    if submitted:
        try:
            user = login_user(email.strip(), password)
            if user:
                st.session_state["user"] = user
                st.rerun()
            else:
                st.error("Invalid email or password.")
        except Exception as e:
            st.error(f"Database connection error: {e}")


# ---- MAIN FLOW ----
if "user" not in st.session_state:
    show_login_page()
else:
    user = st.session_state["user"]
    role = user["role"]

    st.sidebar.title("SIS Menu")
    st.sidebar.write(f"**{user['full_name']}**")
    st.sidebar.caption(f"Role: {role.upper()}")

    if role == "admin":
        pages = {
            "Admin Panel": render_admin_page,
            "Course Performance Reports": render_rapor_page,
        }
    elif role == "student":
        pages = {
            "Course Registration": render_ders_kayit_page,
            "Transcript & Grades": render_transkript_page,
        }
    elif role == "instructor":
        pages = {
            "Grade Entry": render_not_giris_page,
            "Course Performance Reports": render_rapor_page,
        }
    else:
        pages = {}

    selected = st.sidebar.radio("Pages", list(pages.keys()))

    if st.sidebar.button("Logout"):
        del st.session_state["user"]
        st.rerun()

    pages[selected]()