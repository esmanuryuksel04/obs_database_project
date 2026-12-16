-- ==========================================
-- 1. Öğrenci Transkript View'ı
-- ==========================================
CREATE OR ALTER VIEW dbo.vw_student_transcript
AS
SELECT
    s.student_id,
    s.student_number,
    s.first_name + ' ' + s.last_name AS student_name,
    d.department_name,
    t.term_id,
    t.academic_year,
    t.semester,
    c.course_id,
    c.course_code,
    c.course_name,
    c.credits,
    c.ects,
    e.status_ AS enrollment_status,
    g.midterm_score,
    g.final_score,
    g.average_score,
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
    CASE g.pass_status
        WHEN 'Passed' THEN 1
        WHEN 'Failed' THEN 0
        ELSE NULL            -- not girilmemiş / bırakılmış
    END AS is_passed
FROM dbo.STUDENTS s
INNER JOIN dbo.DEPARTMENTS d       ON s.department_id = d.department_id
INNER JOIN dbo.ENROLLMENTS e       ON s.student_id = e.student_id
INNER JOIN dbo.COURSE_OFFERINGS o  ON e.offering_id = o.offering_id
INNER JOIN dbo.TERMS t             ON o.term_id = t.term_id
INNER JOIN dbo.COURSES c           ON o.course_id = c.course_id
LEFT JOIN  dbo.GRADES g            ON e.enrollment_id = g.enrollment_id;
GO

-- ==========================================
-- 2. Öğrenci AGNO Fonksiyonu (AKTS ağırlıklı)
-- ==========================================
CREATE OR ALTER FUNCTION dbo.fn_calculate_agno
(
    @student_id INT
)
RETURNS DECIMAL(4, 2)
AS
BEGIN
    DECLARE @agno DECIMAL(4, 2);

    SELECT @agno = CAST(SUM(ects * grade_point) / SUM(ects) AS DECIMAL(4, 2))
    FROM dbo.vw_student_transcript
    WHERE student_id = @student_id
      AND grade_point IS NOT NULL;

    RETURN @agno;   -- notlu dersi yoksa NULL
END;
GO