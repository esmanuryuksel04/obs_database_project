import pandas as pd
import streamlit as st
from db import run_query, run_execute


def render_not_giris_page():
    st.header("Instructor Grade Entry Module")

    user = st.session_state.get("user", {})
    instructor_id = user.get("profile_id")

    if not instructor_id:
        st.error("Instructor profile information not found.")
        return

    # 1. Fetch courses taught by the instructor (active term first, then other terms)
    courses_sql = """
        SELECT 
            co.offering_id,
            c.course_code,
            c.course_name,
            co.capacity,
            t.academic_year,
            t.semester,
            t.is_active
        FROM COURSE_OFFERINGS co
        INNER JOIN COURSES c ON co.course_id = c.course_id
        INNER JOIN TERMS t ON co.term_id = t.term_id
        WHERE co.instructor_id = ?
        ORDER BY t.is_active DESC, t.term_id DESC, c.course_code ASC
    """
    df_courses = run_query(courses_sql, (int(instructor_id),))

    if df_courses.empty:
        st.warning("No courses are currently assigned to your account.")
        return

    # Course selection dropdown
    course_options = {
        row["offering_id"]: (
            f"{row['course_code']} - {row['course_name']} "
            f"({row['academic_year']} {row['semester']}"
            f"{' - Active' if row['is_active'] else ''})"
        )
        for _, row in df_courses.iterrows()
    }

    selected_offering_id = st.selectbox(
        "Select a Course:",
        options=list(course_options.keys()),
        format_func=lambda x: course_options[x],
    )

    st.divider()

    # 2. Fetch enrolled students and their current grades for the selected course
    students_sql = """
        SELECT 
            e.enrollment_id,
            s.student_number AS [Student Number],
            s.first_name + ' ' + s.last_name AS [Full Name],
            g.grade_id,
            g.midterm_score AS [Midterm],
            g.final_score AS [Final],
            g.average_score AS [Average],
            g.letter_grade AS [Letter Grade],
            g.pass_status AS [Status]
        FROM ENROLLMENTS e
        INNER JOIN STUDENTS s ON e.student_id = s.student_id
        LEFT JOIN GRADES g ON e.enrollment_id = g.enrollment_id
        WHERE e.offering_id = ? AND e.status_ = 'enrolled'
        ORDER BY s.student_number ASC
    """
    df_students = run_query(students_sql, (int(selected_offering_id),))

    if df_students.empty:
        st.info("No active students are enrolled in this course.")
        return

    # --- Class Summary Metrics (Class Average & Failed Count) ---
    valid_averages = pd.to_numeric(df_students["Average"], errors="coerce").dropna()
    class_avg_text = f"{valid_averages.mean():.2f}" if not valid_averages.empty else "N/A"
    failed_count = int(df_students["Letter Grade"].isin(["FF", "FD"]).sum())

    m1, m2, m3 = st.columns(3)
    m1.metric("Enrolled Students", len(df_students))
    m2.metric("Class Average", class_avg_text)
    m3.metric("Failed Students (FF / FD)", failed_count)

    st.subheader("Enrolled Students and Grade List")

    # Hide technical ID columns and style failed (FF/FD) rows in red
    display_cols = [
        "Student Number",
        "Full Name",
        "Midterm",
        "Final",
        "Average",
        "Letter Grade",
        "Status",
    ]
    df_display = df_students[display_cols].copy()

    def highlight_failed_rows(row):
        if row["Letter Grade"] in ("FF", "FD"):
            return ["background-color: #5c1a1a; color: #ffcccc; font-weight: 600"] * len(row)
        return [""] * len(row)

    styled_df = (
        df_display.style
        .apply(highlight_failed_rows, axis=1)
        .format(
            {
                "Midterm": lambda x: f"{x:.1f}" if pd.notnull(x) else "None",
                "Final": lambda x: f"{x:.1f}" if pd.notnull(x) else "None",
                "Average": lambda x: f"{x:.2f}" if pd.notnull(x) else "None",
            }
        )
    )

    st.dataframe(styled_df, use_container_width=True, hide_index=True)

    st.divider()

    # 3. Midterm / Final Grade Entry and Update Form
    st.subheader("Enter or Update Midterm / Final Grades")

    student_options = {
        row["enrollment_id"]: f"{row['Student Number']} - {row['Full Name']}"
        for _, row in df_students.iterrows()
    }

    selected_enrollment_id = st.selectbox(
        "Select a Student:",
        options=list(student_options.keys()),
        format_func=lambda x: student_options[x],
    )

    # Load the selected student's existing grades as default form values
    selected_row = df_students[df_students["enrollment_id"] == selected_enrollment_id].iloc[0]
    current_midterm = (
        float(selected_row["Midterm"])
        if pd.notnull(selected_row["Midterm"])
        else 0.0
    )
    current_final = (
        float(selected_row["Final"])
        if pd.notnull(selected_row["Final"])
        else 0.0
    )
    has_grade_record = pd.notnull(selected_row["grade_id"])

    with st.form("grade_entry_form"):
        col1, col2 = st.columns(2)
        with col1:
            midterm_input = st.number_input(
                "Midterm Score (0 - 100)",
                min_value=0.0,
                max_value=100.0,
                value=current_midterm,
                step=1.0,
            )
        with col2:
            final_input = st.number_input(
                "Final Score (0 - 100)",
                min_value=0.0,
                max_value=100.0,
                value=current_final,
                step=1.0,
            )

        leave_final_empty = st.checkbox(
            "Final exam not graded yet (leave Final score as NULL)",
            value=pd.isna(selected_row["Final"]),
        )

        submitted = st.form_submit_button("Save Grade")

    if submitted:
        final_val = None if leave_final_empty else float(final_input)
        midterm_val = float(midterm_input)

        try:
            if has_grade_record:
                run_execute(
                    "UPDATE GRADES SET midterm_score = ?, final_score = ? WHERE enrollment_id = ?",
                    (midterm_val, final_val, int(selected_enrollment_id)),
                )
            else:
                run_execute(
                    "INSERT INTO GRADES (enrollment_id, midterm_score, final_score) VALUES (?, ?, ?)",
                    (int(selected_enrollment_id), midterm_val, final_val),
                )

            st.success("Grade saved successfully! Average and letter grade were updated automatically by the trigger.")
            st.rerun()
        except Exception as e:
            st.error(f"Database error while saving grade: {e}")