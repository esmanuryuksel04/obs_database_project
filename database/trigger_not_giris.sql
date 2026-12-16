CREATE OR ALTER TRIGGER TR_Grades_Calculate
ON GRADES
AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    
    IF NOT (UPDATE(midterm_score) OR UPDATE(final_score))
        RETURN;

    UPDATE g
    SET
        average_score = CASE
            WHEN i.midterm_score IS NOT NULL AND i.final_score IS NOT NULL
                THEN ROUND((i.midterm_score * 0.40) + (i.final_score * 0.60), 2)
            ELSE NULL
        END,
        letter_grade = CASE
            WHEN i.midterm_score IS NULL OR i.final_score IS NULL THEN NULL
            WHEN (i.midterm_score * 0.40) + (i.final_score * 0.60) >= 90 THEN 'AA'
            WHEN (i.midterm_score * 0.40) + (i.final_score * 0.60) >= 85 THEN 'BA'
            WHEN (i.midterm_score * 0.40) + (i.final_score * 0.60) >= 80 THEN 'BB'
            WHEN (i.midterm_score * 0.40) + (i.final_score * 0.60) >= 75 THEN 'CB'
            WHEN (i.midterm_score * 0.40) + (i.final_score * 0.60) >= 65 THEN 'CC'
            WHEN (i.midterm_score * 0.40) + (i.final_score * 0.60) >= 58 THEN 'DC'
            WHEN (i.midterm_score * 0.40) + (i.final_score * 0.60) >= 50 THEN 'DD'
            WHEN (i.midterm_score * 0.40) + (i.final_score * 0.60) >= 40 THEN 'FD'
            ELSE 'FF'
        END,
        pass_status = CASE
            WHEN i.midterm_score IS NULL OR i.final_score IS NULL THEN NULL
            WHEN (i.midterm_score * 0.40) + (i.final_score * 0.60) >= 50 THEN 'Passed'
            ELSE 'Failed'
        END
    FROM GRADES g
    INNER JOIN inserted i ON g.grade_id = i.grade_id;
END;