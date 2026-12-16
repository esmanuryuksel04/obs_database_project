import pandas as pd
from db import run_query


def get_students():
    """Tüm öğrencilerin listesi."""
    return run_query(
        "SELECT student_id, user_id_, student_number, "
        "first_name + ' ' + last_name AS student_name "
        "FROM STUDENTS ORDER BY student_number"
    )

def get_course_stats():
    """Ders istatistikleri."""
    return run_query("""
        SELECT academic_year, semester, course_code, course_name,
               enrolled_count, graded_count, avg_score,
               passed_count, failed_count
        FROM vw_course_stats
        ORDER BY academic_year, semester, course_code
    """)


def get_transcript(student_id):
    """Bir öğrencinin transkript satırları."""
    student_id = int(student_id) 
    sql = f"""
        SELECT academic_year, semester, course_code, course_name, ects,
               midterm_score, final_score, average_score, letter_grade,
               enrollment_status
        FROM vw_student_transcript
        WHERE student_id = {student_id}
        ORDER BY academic_year, semester, course_code
    """
    return run_query(sql)


def get_agno(student_id):
    """Bir öğrencinin AGNO'su. Notlu dersi yoksa None."""
    student_id = int(student_id)
    df = run_query(f"SELECT dbo.fn_calculate_agno({student_id}) AS agno")
    value = df.iloc[0, 0]
    if pd.isna(value):
        return None
    return float(value)

def get_instructor_students(user_id_):
    """Giriş yapan hocanın (USERS.user_id_) derslerine kayıtlı öğrenciler."""
    user_id_ = int(user_id_)
    sql = f"""
        SELECT DISTINCT
            s.student_id,
            s.user_id_,
            s.student_number,
            s.first_name + ' ' + s.last_name AS student_name
        FROM dbo.INSTRUCTORS i
        INNER JOIN dbo.COURSE_OFFERINGS co
            ON i.instructor_id = co.instructor_id
        INNER JOIN dbo.ENROLLMENTS e
            ON co.offering_id = e.offering_id
        INNER JOIN dbo.STUDENTS s
            ON e.student_id = s.student_id
        WHERE i.user_id_ = {user_id_}
          AND e.status_ = 'enrolled'
        ORDER BY s.student_number
    """
    return run_query(sql)