-- ==========================================
-- 1. Öğrenci Transkript View'ı
-- ==========================================
CREATE OR ALTER VIEW dbo.vw_student_transcript
AS
SELECT
    s.student_id,
    s.student_number,
    s.full_name AS student_name,
    d.department_name,
    t.term_id,
    t.term_name,
    c.course_id,
    c.course_code,
    c.course_name,
    c.credits,
    c.ects,
    g.midterm_score,
    g.final_score,
    g.numeric_grade,
    g.letter_grade,
    CASE g.letter_grade
        WHEN 'AA' THEN 4.00
        WHEN 'BA' THEN 3.50
        WHEN 'BB' THEN 3.00
        WHEN 'CB' THEN 2.50
        WHEN 'CC' THEN 2.00
        WHEN 'DC' THEN 1.50
        WHEN 'DD' THEN 1.00
        WHEN 'FD' THEN 0.50
        WHEN 'FF' THEN 0.00
        ELSE NULL
    END AS grade_point,
    CASE
        WHEN g.letter_grade IN ('AA', 'BA', 'BB', 'CB', 'CC', 'DC', 'DD') THEN 1
        ELSE 0
    END AS is_passed
FROM dbo.STUDENTS s
INNER JOIN dbo.DEPARTMENTS d
    ON s.department_id = d.department_id
INNER JOIN dbo.ENROLLMENTS e
    ON s.student_id = e.student_id
INNER JOIN dbo.TERMS t
    ON e.term_id = t.term_id
INNER JOIN dbo.COURSES c
    ON e.course_id = c.course_id
LEFT JOIN dbo.GRADES g
    ON e.enrollment_id = g.enrollment_id;
GO

-- ==========================================
-- 2. Öğrenci AGNO (GPA) Fonksiyonu
-- ==========================================
CREATE OR ALTER FUNCTION dbo.fn_calculate_agno
(
    @student_id INT
)
RETURNS DECIMAL(4, 2)
AS
BEGIN
    DECLARE @agno DECIMAL(4, 2);

    ;WITH GradedCourses AS (
        SELECT
            vt.credits,
            vt.grade_point
        FROM dbo.vw_student_transcript vt
        WHERE vt.student_id = @student_id
          AND vt.grade_point IS NOT NULL
          AND vt.letter_grade <> 'NA' -- varsa sınava girmediği/muaf dersleri hariç tutmak için
    )
    SELECT
        @agno = CASE
            WHEN SUM(credits) IS NULL OR SUM(credits) = 0 THEN 0.00
            ELSE CAST(SUM(credits * grade_point) / SUM(credits) AS DECIMAL(4, 2))
        END
    FROM GradedCourses;

    RETURN ISNULL(@agno, 0.00);
END;
GO