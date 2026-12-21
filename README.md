# 🎓 Student Information System (SIS) — Database Management Project

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python&logoColor=white)
![SQL Server](https://img.shields.io/badge/Microsoft%20SQL%20Server-2022-CC2927?logo=microsoftsqlserver&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Web%20UI-FF4B4B?logo=streamlit&logoColor=white)
![Normalization](https://img.shields.io/badge/Database-3NF-success)

A full-stack **Student Information System (SIS)** built for our Database Systems course to manage **academic departments, terms, course catalogs, course offerings, student course registrations, automated grade calculations, ECTS-weighted CGPA transcripts, and course performance reports**.

---

## ✨ Features by Role

### 🛠️ Administrator (`Admin Panel` & `Course Performance Reports`)
* **Departments:** Add and view academic departments (`DEPARTMENTS`) with `UNIQUE` validation.
* **Terms:** Create academic terms (`Fall`, `Spring`, `Summer`) and switch the single active term atomically via `sp_set_active_term`.
* **Course Catalog:** Add departmental courses (`course_code`, `course_name`, `credits`, `ects`) and view them joined with department names.
* **Course Offerings:** Open catalog courses for a specific term with an assigned instructor and seat capacity (`COURSE_OFFERINGS`).
* **Students & Instructors:** Onboard new students and instructors atomically (creating both `USERS` credentials and `STUDENTS` / `INSTRUCTORS` profiles in one transaction via `sp_add_student` and `sp_add_instructor`) and browse complete rosters.

### 🎓 Student (`Course Registration` & `Transcript & Grades`)
* **Live Active Offerings:** Browse courses offered in the active term with real-time enrolled counts and remaining seats (`vw_active_offerings`).
* **ECTS & Capacity Enforcement:** Track active-term ECTS (`e.g., 11 / 30 ECTS`), enroll via `sp_enroll_course` (enforcing active term, duplicate enrollment, remaining capacity, and the **30 ECTS/term** limit, plus re-enrolling previously dropped courses), and soft-drop courses via `sp_drop_course` (blocked once grades are entered).
* **Transcript & CGPA:** View term-by-term course history, midterm/final/average scores, letter grades, enrollment status (`vw_student_transcript`), and ECTS-weighted **CGPA** (`dbo.fn_calculate_agno`).

### 👨‍🏫 Instructor (`Grade Entry` & `Course Performance Reports`)
* **Course Summary Metrics:** View enrolled student count, live class average, and failed student count (`FF / FD`) with red visual row highlighting for failing students.
* **Automated Grade Calculation:** Enter or update Midterm & Final scores (including an option to leave Final as `NULL` until graded); the `TR_Grades_Calculate` trigger automatically computes `average_score`, `letter_grade`, and `pass_status`.
* **Student Roster Filtering:** View performance reports and transcripts scoped to students enrolled in the instructor's own courses.

### 📊 Analytics & Export (`Course Performance Reports`)
* **Course Statistics:** Term- and course-level aggregations (`enrolled_count`, `graded_count`, `avg_score`, `passed_count`, `failed_count`) powered by `dbo.vw_course_stats` with **CSV export**.
* **Student-Based Transcript Reports:** Inspect any authorized student's transcript and CGPA with one-click **CSV export** (`utf-8-sig`).

---

## 🧱 Project Structure & Architecture

```text
obs_database_project/
├── app.py                              # Shared entry point: Login UI, Session State & RBAC Sidebar Router
├── db.py                               # Shared pyodbc connection factory, run_query() & run_execute()
├── requirements.txt                    # streamlit, pyodbc, python-dotenv, pandas
├── .env.example                        # Template for local SQL Server configuration (.env is gitignored)
├── .gitignore
├── database/
│   ├── schema.sql                      # 9 normalized tables (3NF) + Admin Stored Procedures
│   ├── seed_data.sql                   # Sample data (12 users, 6 courses, 7 offerings, 36 enrollments, 30 grades)
│   └── trigger_not_giris.sql           # TR_Grades_Calculate trigger (40% Midterm + 60% Final)
├── modules/
│   ├── admin/
│   │   └── page.py                     # Esma  — 5-tab Admin Dashboard
│   ├── ders_kayit/
│   │   ├── ders_kayıt.sql              # Yusuf — vw_active_offerings, sp_enroll_course, sp_drop_course
│   │   └── page.py                     # Yusuf — Student Course Registration UI
│   ├── not_giris/
│   │   └── page.py                     # Şevval — Instructor Grade Entry UI & Class KPIs
│   └── transkript/
│       ├── tr_view_agno.sql            # Şeyda — vw_student_transcript & fn_calculate_agno
│       ├── tr_istatistik.sql           # Şeyda — vw_course_stats
│       ├── queries.py                  # Şeyda — Data access helpers for transcripts & reports
│       └── page.py                     # Şeyda — Transcript, CGPA & Performance Reports UI (CSV export)
└── screenshots/                        # Application UI screenshots
```

---

## 🗄️ Database Design (3NF)

Our Microsoft SQL Server database consists of **9 normalized tables in Third Normal Form (3NF)** enforcing `PRIMARY KEY`, `FOREIGN KEY`, `UNIQUE`, `NOT NULL`, `DEFAULT`, and `CHECK` constraints:

```mermaid
erDiagram
    DEPARTMENTS ||--o{ COURSES : "offers"
    DEPARTMENTS ||--o{ INSTRUCTORS : "employs"
    DEPARTMENTS ||--o{ STUDENTS : "has"

    USERS ||--|| INSTRUCTORS : "has_account"
    USERS ||--|| STUDENTS : "has_account"

    COURSES ||--o{ COURSE_OFFERINGS : "opened_as"
    TERMS ||--o{ COURSE_OFFERINGS : "includes"
    INSTRUCTORS ||--o{ COURSE_OFFERINGS : "teaches"

    COURSE_OFFERINGS ||--o{ ENROLLMENTS : "enrolls"
    STUDENTS ||--o{ ENROLLMENTS : "registers_in"

    ENROLLMENTS ||--|| GRADES : "receives"
```

### Database Objects Implemented (T-SQL)

| Type | Object Name | File | Description |
| :--- | :--- | :--- | :--- |
| **Stored Procedure** | `sp_add_student` | `database/schema.sql` | Atomically inserts into `USERS` and `STUDENTS` using `SCOPE_IDENTITY()`, `BEGIN TRANSACTION`, `COMMIT`, and `ROLLBACK`. |
| **Stored Procedure** | `sp_add_instructor` | `database/schema.sql` | Atomically inserts into `USERS` and `INSTRUCTORS` inside a transaction. |
| **Stored Procedure** | `sp_set_active_term` | `database/schema.sql` | Resets all terms to inactive and activates a single chosen `term_id` atomically. |
| **Stored Procedure** | `sp_enroll_course` | `modules/ders_kayit/ders_kayıt.sql` | Enrolls a student after verifying active term, duplicate enrollment, remaining capacity, and the **30 ECTS** limit (`THROW 50000–50003`). |
| **Stored Procedure** | `sp_drop_course` | `modules/ders_kayit/ders_kayıt.sql` | Soft-drops an enrollment (`status_ = 'dropped'`); blocks dropping if grades exist (`THROW 50004`). |
| **Trigger** | `TR_Grades_Calculate` | `database/trigger_not_giris.sql` | `AFTER INSERT, UPDATE ON GRADES` — computes `average_score` (`0.40 * Midterm + 0.60 * Final`), `letter_grade`, and `pass_status`. |
| **View** | `vw_active_offerings` | `modules/ders_kayit/ders_kayıt.sql` | Active-term offerings with live `enrolled_count` and `remaining_capacity`. |
| **View** | `dbo.vw_student_transcript` | `modules/transkript/tr_view_agno.sql` | 7-table join providing complete student transcripts, 4.00-scale `grade_point`, and `is_passed`. |
| **View** | `dbo.vw_course_stats` | `modules/transkript/tr_istatistik.sql` | Course-level statistics: enrolled count, graded count, average score, passed count, and failed count. |
| **Scalar Function** | `dbo.fn_calculate_agno` | `modules/transkript/tr_view_agno.sql` | Calculates ECTS-weighted CGPA (`SUM(ects * grade_point) / SUM(ects)`). |

### Grading Scale (`TR_Grades_Calculate` & `vw_student_transcript`)

| Average Score (`40% Midterm + 60% Final`) | Letter Grade | Grade Point (4.00) | Pass Status |
| :---: | :---: | :---: | :---: |
| `90 – 100` | `AA` | `4.00` | Passed |
| `85 – 89.99` | `BA` | `3.50` | Passed |
| `80 – 84.99` | `BB` | `3.00` | Passed |
| `75 – 79.99` | `CB` | `2.50` | Passed |
| `65 – 74.99` | `CC` | `2.00` | Passed |
| `58 – 64.99` | `DC` | `1.50` | Passed |
| `50 – 57.99` | `DD` | `1.00` | Passed |
| `40 – 49.99` | `FD` | `0.50` | Failed |
| `0 – 39.99` | `FF` | `0.00` | Failed |

---

## 📸 Application Screenshots

### 1. Login Portal
![Login Page](screenshots/01_login.png)

### 2. Administrator Dashboard
| Departments | Terms & Active Term |
| :---: | :---: |
| ![Admin Departments](screenshots/02_admin_departments.png) | ![Admin Terms](screenshots/03_admin_terms.png) |

| Course Catalog | Course Offerings |
| :---: | :---: |
| ![Admin Courses](screenshots/04_admin_courses.png) | ![Admin Offerings](screenshots/05_admin_offerings.png) |

| Add Student & Instructor | Registered Users Roster |
| :---: | :---: |
| ![Admin User Forms](screenshots/06_admin_users_forms.png) | ![Admin User Lists](screenshots/07_admin_users_lists.jpg) |

### 3. Student Portal (Course Registration & Transcript)
| Courses Offered & Active Term ECTS | Add / My Courses / Drop |
| :---: | :---: |
| ![Student Registration](screenshots/08_student_registration_list.png) | ![Student Actions](screenshots/09_student_registration_actions.png) |

![Student Transcript & CGPA](screenshots/10_student_transcript.png)

### 4. Instructor Portal (Grade Entry)
| Enrolled Students & Class KPIs | Enter / Update Midterm & Final |
| :---: | :---: |
| ![Instructor Grade List](screenshots/11_instructor_grade_list.png) | ![Instructor Grade Form](screenshots/12_instructor_grade_form.png) |

### 5. Performance Reports & CSV Export
| Course Performance Statistics | Student-Based Transcript Report |
| :---: | :---: |
| ![Course Stats](screenshots/13_reports_course_stats.png) | ![Student Report](screenshots/14_reports_student_transcript.png) |

---

## ⚙️ Installation & Setup

### Prerequisites
* **Python 3.10+**
* **Microsoft SQL Server 2022** (or SQL Server Express) + **ODBC Driver 17 for SQL Server**
* **SQL Server Management Studio (SSMS)**

### 1. Clone the Repository
```bash
git clone https://github.com/esmanuryuksel04/obs_database_project.git
cd obs_database_project
```

### 2. Initialize the SQL Server Database (in Exact Order)
Create a new database in **SSMS** (e.g., `proje`), select it (`USE proje; GO`), and run the SQL scripts in this order:
1. `database/schema.sql` *(creates all 9 tables + admin stored procedures)*
2. `database/trigger_not_giris.sql` *(creates `TR_Grades_Calculate`)*
3. `modules/ders_kayit/ders_kayıt.sql` *(creates `vw_active_offerings`, `sp_enroll_course`, `sp_drop_course`)*
4. `modules/transkript/tr_view_agno.sql` *(creates `vw_student_transcript` and `fn_calculate_agno`)*
5. `modules/transkript/tr_istatistik.sql` *(creates `vw_course_stats`)*
6. `database/seed_data.sql` *(inserts sample departments, users, courses, offerings, enrollments, and grades)*

### 3. Configure `.env`
Copy `.env.example` to `.env` in the project root and update with your local SQL Server instance:
```env
DB_SERVER=localhost\SQLEXPRESS
DB_NAME=proje
DB_DRIVER=ODBC Driver 17 for SQL Server
DB_TRUSTED=yes
DB_USER=
DB_PASSWORD=
```

### 4. Install Python Packages & Run
```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
The web portal opens automatically at `http://localhost:8501`.

---

## 🔑 Demo Accounts (`database/seed_data.sql`)

| Role | Email | Password |
| :--- | :--- | :--- |
| **Administrator** | `admin@uni.edu` | `hash_test` |
| **Instructor** (`Dr. Ayşe Yılmaz`) | `hoca.test@uni.edu` | `hash_test` |
| **Student** (`Ali Kaya — 9001`) | `ali.test@uni.edu` | `hash_test` |

---

## 👥 Team Members & Contributions

| Member | Branch | Module & Responsibilities |
| :--- | :--- | :--- |
| **Esma** | `esma-admin` | Core Architecture, GitHub Workflow, `db.py`, `app.py` (Auth & RBAC), 5-Tab Admin Dashboard & Admin Stored Procedures (`sp_add_student`, `sp_add_instructor`, `sp_set_active_term`) |
| **Yusuf** | `yusuf-ders-kayit` | Student Course Registration UI, `vw_active_offerings`, `sp_enroll_course` (capacity & 30 ECTS validation), and `sp_drop_course` |
| **Şevval** | `sevval-not-giris` | Instructor Grade Entry UI, Class Summary Metrics, Failed-Row Highlighting & `TR_Grades_Calculate` Trigger |
| **Şeyda** | `seyda-transkript` | Student Transcript & Reports UI, `vw_student_transcript`, `fn_calculate_agno` (CGPA), `vw_course_stats` & CSV Export |
