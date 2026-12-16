CREATE OR ALTER VIEW dbo.vw_course_stats
AS
SELECT
    t.term_id,
    t.academic_year,
    t.semester,
    c.course_id,
    c.course_code,
    c.course_name,
    COUNT(e.enrollment_id) AS enrolled_count,
    COUNT(g.grade_id)      AS graded_count,
    CAST(AVG(g.average_score) AS DECIMAL(5, 2)) AS avg_score,
    SUM(CASE WHEN g.pass_status = 'Passed' THEN 1 ELSE 0 END) AS passed_count,
    SUM(CASE WHEN g.pass_status = 'Failed' THEN 1 ELSE 0 END) AS failed_count
FROM dbo.COURSE_OFFERINGS o
INNER JOIN dbo.COURSES c ON o.course_id = c.course_id
INNER JOIN dbo.TERMS t   ON o.term_id = t.term_id
LEFT JOIN  dbo.ENROLLMENTS e
       ON e.offering_id = o.offering_id AND e.status_ = 'enrolled'
LEFT JOIN  dbo.GRADES g  ON g.enrollment_id = e.enrollment_id
GROUP BY t.term_id, t.academic_year, t.semester,
         c.course_id, c.course_code, c.course_name;
GO