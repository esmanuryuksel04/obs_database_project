
-- ------------------------------------------------------------
-- 1. VIEW: Aktif donemde acilan dersler ve kalan kontenjan
-- ------------------------------------------------------------
CREATE OR ALTER VIEW vw_active_offerings
AS
SELECT
    co.offering_id,
    c.course_code,
    c.course_name,
    c.ects,
    i.first_name + ' ' + i.last_name AS instructor_name,
    co.capacity,
    -- Kayitli ogrenci sayisi (birakanlar sayilmaz)
    (SELECT COUNT(*) FROM ENROLLMENTS e
     WHERE e.offering_id = co.offering_id AND e.status_ = 'enrolled') AS enrolled_count,
    -- Kalan kontenjan = kapasite - kayitli ogrenci
    co.capacity - (SELECT COUNT(*) FROM ENROLLMENTS e
                   WHERE e.offering_id = co.offering_id AND e.status_ = 'enrolled') AS remaining_capacity
FROM COURSE_OFFERINGS co
JOIN COURSES c     ON co.course_id = c.course_id
JOIN TERMS t       ON co.term_id = t.term_id
JOIN INSTRUCTORS i ON co.instructor_id = i.instructor_id
WHERE t.is_active = 1;
GO


-- ------------------------------------------------------------
-- 2. PROCEDURE: Ders ekleme
--    Kontrol 0: Ders aktif donemde acilmis mi?
--    Kontrol 1: Ogrenci bu derse zaten kayitli mi?
--    Kontrol 2: Kontenjan dolu mu?
--    Kontrol 3: AKTS limiti (30) asiliyor mu?
-- ------------------------------------------------------------
CREATE OR ALTER PROCEDURE sp_enroll_course
    @student_id  INT,
    @offering_id INT
AS
BEGIN
    SET NOCOUNT ON;
    BEGIN TRY
        BEGIN TRANSACTION;

        -- Kontrol 0: ders aktif donemde mi?
        IF NOT EXISTS (SELECT 1 FROM vw_active_offerings WHERE offering_id = @offering_id)
            THROW 50000, 'This course is not offered in the active term.', 1;

        -- Kontrol 1: zaten kayitli mi?
        IF EXISTS (SELECT 1 FROM ENROLLMENTS
                   WHERE student_id = @student_id
                     AND offering_id = @offering_id
                     AND status_ = 'enrolled')
            THROW 50001, 'You are already enrolled in this course.', 1;

        -- Kontrol 2: kontenjan dolu mu?
        IF (SELECT remaining_capacity FROM vw_active_offerings
            WHERE offering_id = @offering_id) <= 0
            THROW 50002, 'This course is full.', 1;

        -- Kontrol 3: AKTS limiti
        -- (ogrencinin aktif donemdeki toplam AKTS'si + yeni dersin AKTS'si) > 30 ise hata
        DECLARE @current_ects INT = (
            SELECT ISNULL(SUM(o.ects), 0)
            FROM ENROLLMENTS e
            JOIN vw_active_offerings o ON e.offering_id = o.offering_id
            WHERE e.student_id = @student_id AND e.status_ = 'enrolled'
        );
        DECLARE @new_ects INT = (SELECT ects FROM vw_active_offerings
                                 WHERE offering_id = @offering_id);

        IF @current_ects + @new_ects > 30
            THROW 50003, 'ECTS limit exceeded! You can take at most 30 ECTS per term.', 1;

        -- Tum kontroller gecti -> kaydi yap
        -- Ogrenci bu dersi daha once biraktiysa satir zaten var: tekrar 'enrolled' yap
        IF EXISTS (SELECT 1 FROM ENROLLMENTS
                   WHERE student_id = @student_id AND offering_id = @offering_id)
            UPDATE ENROLLMENTS
            SET status_ = 'enrolled', enrolled_at = GETDATE()
            WHERE student_id = @student_id AND offering_id = @offering_id;
        ELSE
            INSERT INTO ENROLLMENTS (student_id, offering_id, status_)
            VALUES (@student_id, @offering_id, 'enrolled');

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END;
GO


-- ------------------------------------------------------------
-- 3. PROCEDURE: Ders birakma
--    Kontrol: Derse not girildiyse birakilamaz.
--    Kayit silinmez, durumu 'dropped' yapilir.
-- ------------------------------------------------------------
CREATE OR ALTER PROCEDURE sp_drop_course
    @student_id  INT,
    @offering_id INT
AS
BEGIN
    SET NOCOUNT ON;
    BEGIN TRY
        BEGIN TRANSACTION;

        -- Kontrol: bu derse not girilmis mi?
        IF EXISTS (SELECT 1
                   FROM ENROLLMENTS e
                   JOIN GRADES g ON g.enrollment_id = e.enrollment_id
                   WHERE e.student_id = @student_id
                     AND e.offering_id = @offering_id)
            THROW 50004, 'You cannot drop this course because grades have been entered.', 1;

        UPDATE ENROLLMENTS
        SET status_ = 'dropped'
        WHERE student_id = @student_id
          AND offering_id = @offering_id
          AND status_ = 'enrolled';

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END;
GO


-- ------------------------------------------------------------
-- TEST (seed_data.sql verisiyle, aktif donem = Spring)
-- ------------------------------------------------------------
-- SELECT * FROM vw_active_offerings;
-- EXEC sp_enroll_course 5, 5;   -- Can -> CENG102 : basarili
-- EXEC sp_enroll_course 5, 5;   -- tekrar        : 'already enrolled' hatasi
-- EXEC sp_drop_course   1, 5;   -- Ali -> CENG102: notu var, birakilamaz
-- EXEC sp_drop_course   5, 5;   -- Can -> CENG102: basarili (dropped)
