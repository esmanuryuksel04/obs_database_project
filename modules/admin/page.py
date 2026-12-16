import streamlit as st
from db import run_query, run_execute


def render_admin_page():
    st.header("Admin Dashboard")

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Departments",
        "Terms",
        "Courses",
        "Course Offerings",
        "Students & Instructors",
    ])

    # 1. DEPARTMENTS
    with tab1:
        st.subheader("Add New Department")
        with st.form("add_department_form"):
            dept_name = st.text_input("Department name (e.g. Software Engineering)")
            if st.form_submit_button("Add Department"):
                if not dept_name.strip():
                    st.warning("Department name cannot be empty.")
                else:
                    try:
                        run_execute(
                            "INSERT INTO DEPARTMENTS (department_name) VALUES (?)",
                            (dept_name.strip(),),
                        )
                        st.success(f"Department '{dept_name.strip()}' added successfully!")
                    except Exception as e:
                        st.error(f"Error: {e}")

        st.subheader("Existing Departments")
        df_depts = run_query(
            "SELECT department_id, department_name "
            "FROM DEPARTMENTS ORDER BY department_id"
        )
        st.dataframe(df_depts, use_container_width=True, hide_index=True)

    # 2. TERMS
    with tab2:
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Add New Term")
            with st.form("add_term_form"):
                academic_year = st.date_input("Term Start Date (Academic Year)")
                semester = st.selectbox("Semester", ["Fall", "Spring", "Summer"])
                if st.form_submit_button("Add Term"):
                    try:
                        run_execute(
                            "INSERT INTO TERMS (academic_year, semester, is_active) VALUES (?, ?, 0)",
                            (academic_year, semester),
                        )
                        st.success("New term added successfully.")
                    except Exception as e:
                        st.error(f"Error: {e}")

        with col2:
            st.subheader("Set Active Term")
            df_terms_opt = run_query(
                "SELECT term_id, academic_year, semester, is_active "
                "FROM TERMS ORDER BY term_id"
            )
            if not df_terms_opt.empty:
                term_options = {
                    f"{row['term_id']} - {row['academic_year']} ({row['semester']})": int(row["term_id"])
                    for _, row in df_terms_opt.iterrows()
                }
                chosen_label = st.selectbox("Select Term to Activate", list(term_options.keys()))
                if st.button("Set as Active Term"):
                    try:
                        run_execute("EXEC sp_set_active_term ?", (term_options[chosen_label],))
                        st.success("Active term updated successfully.")
                    except Exception as e:
                        st.error(f"Error: {e}")

        st.subheader("Existing Terms")
        df_terms = run_query(
            "SELECT term_id, academic_year, semester, is_active "
            "FROM TERMS ORDER BY term_id"
        )
        st.dataframe(df_terms, use_container_width=True, hide_index=True)

    # 3. COURSES
    with tab3:
        df_d = run_query(
            "SELECT department_id, department_name "
            "FROM DEPARTMENTS ORDER BY department_name"
        )
        dept_map = {row["department_name"]: int(row["department_id"]) for _, row in df_d.iterrows()}

        st.subheader("Add New Course")
        if not dept_map:
            st.warning("Please add at least one department first.")
        else:
            with st.form("add_course_form"):
                c1, c2 = st.columns(2)
                dept_choice = c1.selectbox("Department", list(dept_map.keys()))
                course_code = c2.text_input("Course Code (e.g. CENG301)")
                course_name = st.text_input("Course Name (e.g. Operating Systems)")
                c3, c4 = st.columns(2)
                credits = c3.number_input("Credits", min_value=0.5, max_value=10.0, value=3.0, step=0.5)
                ects = c4.number_input("ECTS", min_value=1, max_value=15, value=5, step=1)

                if st.form_submit_button("Add Course"):
                    if not course_code.strip() or not course_name.strip():
                        st.warning("Course code and course name cannot be empty.")
                    else:
                        try:
                            run_execute(
                                "INSERT INTO COURSES (department_id, course_code, course_name, credits, ects) VALUES (?, ?, ?, ?, ?)",
                                (dept_map[dept_choice], course_code.strip().upper(), course_name.strip(), float(credits), int(ects)),
                            )
                            st.success(f"Course '{course_code.strip().upper()}' added successfully.")
                        except Exception as e:
                            st.error(f"Error: {e}")

        st.subheader("Course Catalog")
        df_courses = run_query("""
            SELECT c.course_id, c.course_code, c.course_name, d.department_name, c.credits, c.ects
            FROM COURSES c
            JOIN DEPARTMENTS d ON c.department_id = d.department_id
            ORDER BY c.course_code
        """)
        st.dataframe(df_courses, use_container_width=True, hide_index=True)

    # 4. COURSE OFFERINGS
    with tab4:
        df_c = run_query(
            "SELECT course_id, course_code, course_name "
            "FROM COURSES ORDER BY course_code"
        )
        df_t = run_query(
            "SELECT term_id, academic_year, semester "
            "FROM TERMS ORDER BY term_id DESC"
        )
        df_i = run_query(
            "SELECT instructor_id, title, first_name, last_name "
            "FROM INSTRUCTORS ORDER BY first_name"
        )

        st.subheader("Open New Course Offering")
        if df_c.empty or df_t.empty or df_i.empty:
            st.warning("At least one course, term, and instructor are required to open a course offering.")
        else:
            course_map = {
                f"{r['course_code']} - {r['course_name']}": int(r["course_id"])
                for _, r in df_c.iterrows()
            }
            term_map = {
                f"{r['academic_year']} ({r['semester']})": int(r["term_id"])
                for _, r in df_t.iterrows()
            }
            inst_map = {
                f"{r['title'] or ''} {r['first_name']} {r['last_name']}".strip(): int(r["instructor_id"])
                for _, r in df_i.iterrows()
            }

            with st.form("add_offering_form"):
                sel_course = st.selectbox("Course", list(course_map.keys()))
                c1, c2, c3 = st.columns(3)
                sel_term = c1.selectbox("Term", list(term_map.keys()))
                sel_inst = c2.selectbox("Instructor", list(inst_map.keys()))
                capacity = c3.number_input("Capacity", min_value=1, max_value=300, value=30, step=1)

                if st.form_submit_button("Open Course"):
                    try:
                        run_execute(
                            "INSERT INTO COURSE_OFFERINGS (course_id, term_id, instructor_id, capacity) VALUES (?, ?, ?, ?)",
                            (course_map[sel_course], term_map[sel_term], inst_map[sel_inst], int(capacity)),
                        )
                        st.success("Course offering opened successfully.")
                    except Exception as e:
                        st.error(f"Error: {e}")

        st.subheader("Course Offerings List")
        df_offerings = run_query("""
            SELECT
                co.offering_id,
                c.course_code,
                c.course_name,
                t.academic_year,
                t.semester,
                CONCAT(ISNULL(i.title, ''), ' ', i.first_name, ' ', i.last_name) AS instructor,
                co.capacity
            FROM COURSE_OFFERINGS co
            JOIN COURSES c ON co.course_id = c.course_id
            JOIN TERMS t ON co.term_id = t.term_id
            JOIN INSTRUCTORS i ON co.instructor_id = i.instructor_id
            ORDER BY co.offering_id DESC
        """)
        st.dataframe(df_offerings, use_container_width=True, hide_index=True)

    # 5. STUDENTS & INSTRUCTORS
    with tab5:
        df_d2 = run_query(
            "SELECT department_id, department_name "
            "FROM DEPARTMENTS ORDER BY department_name"
        )
        dept_map2 = {
            row["department_name"]: int(row["department_id"])
            for _, row in df_d2.iterrows()
        }

        col_stu, col_ins = st.columns(2)

        with col_stu:
            st.subheader("Add New Student")
            with st.form("add_student_form"):
                s_email = st.text_input("Email (e.g. student@uni.edu)")
                s_pass = st.text_input("Password", value="hash_test")
                s_dept = st.selectbox("Department", list(dept_map2.keys()), key="stu_dept")
                s_num = st.number_input("Student Number", min_value=1, value=9011, step=1)
                s_fname = st.text_input("First Name")
                s_lname = st.text_input("Last Name")
                s_year = st.number_input("Enrollment Year", min_value=1990, max_value=2100, value=2025, step=1)

                if st.form_submit_button("Add Student"):
                    if not s_email.strip() or not s_fname.strip() or not s_lname.strip():
                        st.warning("Email, first name, and last name cannot be empty.")
                    else:
                        try:
                            run_execute(
                                "EXEC sp_add_student ?, ?, ?, ?, ?, ?, ?",
                                (s_email.strip(), s_pass, dept_map2[s_dept], int(s_num), s_fname.strip(), s_lname.strip(), int(s_year)),
                            )
                            st.success(f"Student {s_fname.strip()} {s_lname.strip()} added successfully.")
                        except Exception as e:
                            st.error(f"Error: {e}")

        with col_ins:
            st.subheader("Add New Instructor")
            with st.form("add_instructor_form"):
                i_email = st.text_input("Email (e.g. instructor@uni.edu)")
                i_pass = st.text_input("Password", value="hash_test", key="ins_pass")
                i_dept = st.selectbox("Department", list(dept_map2.keys()), key="ins_dept")
                i_title = st.text_input("Title (e.g. Prof. Dr., Dr.)", value="Dr.")
                i_fname = st.text_input("First Name", key="ins_fn")
                i_lname = st.text_input("Last Name", key="ins_ln")

                if st.form_submit_button("Add Instructor"):
                    if not i_email.strip() or not i_fname.strip() or not i_lname.strip():
                        st.warning("Email, first name, and last name cannot be empty.")
                    else:
                        try:
                            run_execute(
                                "EXEC sp_add_instructor ?, ?, ?, ?, ?, ?",
                                (i_email.strip(), i_pass, dept_map2[i_dept], i_title.strip(), i_fname.strip(), i_lname.strip()),
                            )
                            st.success(f"Instructor {i_title.strip()} {i_fname.strip()} {i_lname.strip()} added successfully.")
                        except Exception as e:
                            st.error(f"Error: {e}")

        st.divider()
        st.subheader("Registered Students")
        df_students = run_query("""
            SELECT s.student_id, s.student_number, s.first_name, s.last_name, d.department_name, s.enrollment_year, u.email
            FROM STUDENTS s
            JOIN DEPARTMENTS d ON s.department_id = d.department_id
            JOIN USERS u ON s.user_id_ = u.user_id_
            ORDER BY s.student_id
        """)
        st.dataframe(df_students, use_container_width=True, hide_index=True)

        st.subheader("Registered Instructors")
        df_instructors = run_query("""
            SELECT i.instructor_id, i.title, i.first_name, i.last_name, d.department_name, u.email
            FROM INSTRUCTORS i
            JOIN DEPARTMENTS d ON i.department_id = d.department_id
            JOIN USERS u ON i.user_id_ = u.user_id_
            ORDER BY i.instructor_id
        """)
        st.dataframe(df_instructors, use_container_width=True, hide_index=True)