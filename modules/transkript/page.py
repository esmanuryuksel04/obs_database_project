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

def _resolve_student_id(role_, user_id_, key):
    """
    student    -> own student_id (no selection box)
    instructor -> selection box: students enrolled in the instructor's courses
    admin      -> selection box: all students
    """
    if user_id_ is None:
        return None
    user_id_ = int(user_id_)

    if role_ == "student":
        students = get_students()
        if students is None or students.empty:
            return None
        matched = students[students["user_id_"] == user_id_]
        if matched.empty:
            return None
        return int(matched.iloc[0]["student_id"])

    if role_ == "instructor":
        students = get_instructor_students(user_id_)
    elif role_ == "admin":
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
    st.header("Student Transcript")

    user_id_ = st.session_state.get("user_id_")
    role_ = st.session_state.get("role_")

    if role_ not in VALID_ROLES:
        st.warning("No valid role found.")
        return

    student_id = _resolve_student_id(role_, user_id_, key="transcript_student_select")
    if student_id is None:
        st.info("No student record found to display.")
        return

    _show_student_transcript(student_id)


def render_rapor_page():
    st.header("Reports and Statistics")

    user_id_ = st.session_state.get("user_id_")
    role_ = st.session_state.get("role_")

    if role_ not in VALID_ROLES:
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
    student_id = _resolve_student_id(role_, user_id_, key="report_student_select")
    if student_id is None:
        st.info("No student record found to display.")
        return

    _show_student_transcript(student_id, download_key="report_csv")