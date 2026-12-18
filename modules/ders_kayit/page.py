import streamlit as st
from db import run_query, run_execute

MAX_ECTS = 30  # donemlik AKTS limiti (asil kontrol sp_enroll_course icinde)


def clean_error(e):
    """SQL Server hata metninden sadece bizim THROW mesajimizi alir."""
    return str(e).split("[SQL Server]")[-1].split(" (")[0]


def render_ders_kayit_page():
    st.header("Course Registration")
    student_id = st.session_state["user"]["profile_id"]

    # Bir onceki islemden kalan basari mesajini goster (st.rerun sonrasi kaybolmasin diye)
    if "dk_message" in st.session_state:
        st.success(st.session_state.pop("dk_message"))

    # ---------------- VERILERI CEK ----------------
    # Aktif donemde acilan dersler (view'dan)
    offerings = run_query("""
        SELECT offering_id, course_code, course_name, instructor_name,
               ects, capacity, enrolled_count, remaining_capacity
        FROM vw_active_offerings
        ORDER BY course_code
    """)

    # Ogrencinin aktif donemde kayitli oldugu dersler
    my_courses = run_query("""
        SELECT o.offering_id, o.course_code, o.course_name, o.instructor_name, o.ects
        FROM ENROLLMENTS e
        JOIN vw_active_offerings o ON e.offering_id = o.offering_id
        WHERE e.student_id = ? AND e.status_ = 'enrolled'
        ORDER BY o.course_code
    """, (student_id,))

    total_ects = int(my_courses["ects"].sum()) if not my_courses.empty else 0
    st.metric("My Total ECTS This Term", f"{total_ects} / {MAX_ECTS}")

    # ---------------- 1. ACILAN DERSLER ----------------
    st.subheader("1. Courses Offered This Term")
    if offerings.empty:
        st.info("No courses are offered in the active term.")
        return

    st.dataframe(
        offerings.drop(columns="offering_id").rename(columns={
            "course_code": "Code",
            "course_name": "Course",
            "instructor_name": "Instructor",
            "ects": "ECTS",
            "capacity": "Capacity",
            "enrolled_count": "Enrolled",
            "remaining_capacity": "Remaining Seats",
        }),
        use_container_width=True,
        hide_index=True,
    )

    # ---------------- 2. DERS EKLE ----------------
    st.subheader("2. Add a Course")
    add_options = {
        int(r["offering_id"]): f"{r['course_code']} - {r['course_name']} ({r['ects']} ECTS)"
        for _, r in offerings.iterrows()
    }
    add_id = st.selectbox("Select a course", list(add_options.keys()),
                          format_func=lambda x: add_options[x])

    if st.button("Enroll", type="primary"):
        try:
            # Kontenjan ve AKTS kontrolunu veritabanindaki procedure yapar
            run_execute("EXEC sp_enroll_course ?, ?", (student_id, add_id))
            st.session_state["dk_message"] = f"Enrolled in {add_options[add_id]}."
        except Exception as e:
            st.error(clean_error(e))
        if "dk_message" in st.session_state:
            st.rerun()

    # ---------------- 3. KAYITLI DERSLERIM ----------------
    st.subheader("3. My Courses")
    if my_courses.empty:
        st.info("You are not enrolled in any course this term.")
        return

    st.dataframe(
        my_courses.drop(columns="offering_id").rename(columns={
            "course_code": "Code",
            "course_name": "Course",
            "instructor_name": "Instructor",
            "ects": "ECTS",
        }),
        use_container_width=True,
        hide_index=True,
    )

    # ---------------- 4. DERS BIRAK ----------------
    st.subheader("4. Drop a Course")
    drop_options = {
        int(r["offering_id"]): f"{r['course_code']} - {r['course_name']}"
        for _, r in my_courses.iterrows()
    }
    drop_id = st.selectbox("Select a course to drop", list(drop_options.keys()),
                           format_func=lambda x: drop_options[x])

    if st.button("Drop Course"):
        try:
            # Not girilmis mi kontrolunu veritabanindaki procedure yapar
            run_execute("EXEC sp_drop_course ?, ?", (student_id, drop_id))
            st.session_state["dk_message"] = f"Dropped {drop_options[drop_id]}."
        except Exception as e:
            st.error(clean_error(e))
        if "dk_message" in st.session_state:
            st.rerun()
