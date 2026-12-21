import streamlit as st
from modules.transkript.queries import (
    get_students,
    get_instructor_students,
    get_transcript,
    get_agno,
    get_course_stats,
)

VALID_ROLES = ("student", "instructor", "admin")

TRANSCRIPT_COLUMNS = {
    "academic_year": "Academic Year",
    "semester": "Semester",
    "course_code": "Course Code",
    "course_name": "Course Name",
    "ects": "ECTS",
    "midterm_score": "Midterm",
    "final_score": "Final",
    "average_score": "Average",
    "letter_grade": "Letter Grade",
    "enrollment_status": "Status",
}

STATS_COLUMNS = {
    "academic_year": "Academic Year",
    "semester": "Semester",
    "course_code": "Course Code",
    "course_name": "Course Name",
    "enrolled_count": "Enrolled",
    "graded_count": "Graded",
    "avg_score": "Average Score",
    "passed_count": "Passed",
    "failed_count": "Failed",
}


def _prepare(df, column_names):
    """English headers and '-' for missing values (used for screen and CSV)."""
    return df.rename(columns=column_names).fillna("-")

def _current_user():
    """Logged-in user dict saved by app.py (keys: user_id, role, profile_id)."""
    return st.session_state.get("user") or {}

def _show_table(df, column_names):
    st.dataframe(_prepare(df, column_names), hide_index=True)


def _download_button(df, column_names, file_name, key):
    """CSV download of exactly what is shown on screen."""
    csv_data = _prepare(df, column_names).to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "Download CSV",
        data=csv_data,
        file_name=file_name,
        mime="text/csv",
        key=key,
    )

def _resolve_student_id(user, key):
    """
    student    -> own student_id (saved at login as profile_id)
    instructor -> selection box: students enrolled in the instructor's courses
    admin      -> selection box: all students
    """
    role = user.get("role")

    if role == "student":
        return user.get("profile_id")

    if role == "instructor":
        if user.get("user_id") is None:
            return None
        students = get_instructor_students(user["user_id"])
    elif role == "admin":
        students = get_students()
    else:
        return None

    if students is None or students.empty:
        return None

    labels = {
        int(row["student_id"]): f'{row["student_number"]} - {row["student_name"]}'
        for _, row in students.iterrows()
    }
    return st.selectbox(
        "Select a student",
        options=list(labels.keys()),
        format_func=lambda sid: labels[sid],
        key=key,
    )

def _show_student_transcript(student_id, download_key=None):
    """CGPA + transcript table of one student (optional CSV download)."""
    agno = get_agno(student_id)
    st.metric("CGPA", f"{agno:.2f}" if agno is not None else "-")

    df = get_transcript(student_id)
    if df is None or df.empty:
        st.info("No transcript record found for this student.")
        return

    _show_table(df, TRANSCRIPT_COLUMNS)
    if download_key:
        _download_button(
            df, TRANSCRIPT_COLUMNS, f"transcript_{student_id}.csv", download_key
        )


def render_transkript_page():
    st.header("Transcript & Grades")

    user = _current_user()
    if user.get("role") not in VALID_ROLES:
        st.warning("No valid role found.")
        return

    student_id = _resolve_student_id(user, key="transcript_student_select")
    if student_id is None:
        st.info("No student record found to display.")
        return

    _show_student_transcript(student_id)


def render_rapor_page():
    st.header("Course Performance Reports")

    user = _current_user()
    if user.get("role") not in VALID_ROLES:
        st.warning("No valid role found.")
        return

    st.subheader("Course Statistics")
    stats_df = get_course_stats()
    if stats_df is None or stats_df.empty:
        st.info("No course statistics found.")
    else:
        _show_table(stats_df, STATS_COLUMNS)
        _download_button(stats_df, STATS_COLUMNS, "course_statistics.csv", "stats_csv")

    st.subheader("Student-Based Transcript Report")
    student_id = _resolve_student_id(user, key="report_student_select")
    if student_id is None:
        st.info("No student record found to display.")
        return

    _show_student_transcript(student_id, download_key="report_csv")

    