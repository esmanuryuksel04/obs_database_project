
    ------------------------------------------------
    -- 2. DEPARTMENTS
    ------------------------------------------------

    INSERT INTO DEPARTMENTS (department_name)
    VALUES ('Computer Engineering');

    ------------------------------------------------
    -- 3. USERS
    ------------------------------------------------

    INSERT INTO USERS (email, password_hash, role_) VALUES
    ('hoca.test@uni.edu',   'hash_test', 'instructor'),
    ('ali.test@uni.edu',    'hash_test', 'student'),
    ('zeynep.test@uni.edu', 'hash_test', 'student'),
    ('mert.test@uni.edu',   'hash_test', 'student'),
    ('elif.test@uni.edu',   'hash_test', 'student'),
    ('can.test@uni.edu',    'hash_test', 'student'),
    ('selin.test@uni.edu',  'hash_test', 'student'),
    ('burak.test@uni.edu',  'hash_test', 'student'),
    ('deniz.test@uni.edu',  'hash_test', 'student'),
    ('ece.test@uni.edu',    'hash_test', 'student'),
    ('kerem.test@uni.edu',  'hash_test', 'student'),
    ('admin@uni.edu', 'hash_test', 'admin');

    -- Admin hesabına giriş yapmak için yukarıya tekrardan komple taratmayın!
     --INSERT INTO USERS (email, password_hash, role_) 
          --VALUES ('admin@uni.edu', 'hash_test', 'admin');

    ------------------------------------------------
    -- 4. INSTRUCTORS
    ------------------------------------------------

    INSERT INTO INSTRUCTORS
    (user_id_, department_id, title, first_name, last_name)
    VALUES
    (1, 1, 'Dr.', 'Ayşe', 'Yılmaz');

    ------------------------------------------------
    -- 5. STUDENTS
    ------------------------------------------------

    INSERT INTO STUDENTS
    (user_id_, department_id, student_number,
     first_name, last_name, enrollment_year)
    VALUES
    (2,  1, 9001, 'Ali',    'Kaya',   2023),
    (3,  1, 9002, 'Zeynep', 'Demir',  2023),
    (4,  1, 9003, 'Mert',   'Şahin',  2023),
    (5,  1, 9004, 'Elif',   'Çelik',  2023),
    (6,  1, 9005, 'Can',    'Aydın',  2023),
    (7,  1, 9006, 'Selin',  'Arslan', 2023),
    (8,  1, 9007, 'Burak',  'Koç',    2023),
    (9,  1, 9008, 'Deniz',  'Yıldız', 2023),
    (10, 1, 9009, 'Ece',    'Polat',  2023),
    (11, 1, 9010, 'Kerem',  'Öztürk', 2023);

    ------------------------------------------------
    -- 6. TERMS
    ------------------------------------------------

    INSERT INTO TERMS (academic_year, semester, is_active)
    VALUES
    ('2026-09-09', 'Fall', 0),
    ('2027-02-08', 'Spring', 1);

    ------------------------------------------------
    -- 7. COURSES
    ------------------------------------------------

    INSERT INTO COURSES
    (department_id, course_code, course_name, credits, ects)
    VALUES
    (1, 'CENG101', 'Introduction to Computer Engineering', 4, 6),
    (1, 'MAT101',  'Mathematics I', 4, 5),
    (1, 'PHY101',  'Physics I', 3, 4),
    (1, 'ENG101',  'English I', 2, 2),
    (1, 'CENG102', 'Data Structures', 3, 5),
    (1, 'CENG201', 'Database Management Systems', 3, 6);

    ------------------------------------------------
    -- 8. COURSE OFFERINGS
    ------------------------------------------------

    INSERT INTO COURSE_OFFERINGS
    (course_id, term_id, instructor_id, capacity)
    VALUES
    (1, 1, 1, 40),  -- CENG101 Fall
    (2, 1, 1, 40),  -- MAT101 Fall
    (3, 1, 1, 40),  -- PHY101 Fall
    (4, 1, 1, 40),  -- ENG101 Fall
    (5, 2, 1, 40),  -- CENG102 Spring
    (6, 2, 1, 40),  -- CENG201 Spring
    (2, 2, 1, 40);  -- MAT101 Spring

    ------------------------------------------------
    -- 9. ENROLLMENTS
    -- 36 öğrenci-ders kaydı
    ------------------------------------------------

    INSERT INTO ENROLLMENTS
    (student_id, offering_id, enrolled_at, status_)
    VALUES

    -- Ali (1)
    (1, 1, '20250915', 'enrolled'),
    (1, 2, '20250915', 'enrolled'),
    (1, 3, '20250915', 'enrolled'),
    (1, 5, '20260216', 'enrolled'),
    (1, 6, '20260216', 'enrolled'),

    -- Zeynep (2)
    (2, 1, '20250915', 'enrolled'),
    (2, 2, '20250915', 'enrolled'),
    (2, 4, '20250915', 'enrolled'),
    (2, 5, '20260216', 'enrolled'),

    -- Mert (3): MAT101 tekrar
    (3, 2, '20250915', 'enrolled'),
    (3, 7, '20260216', 'enrolled'),

    -- Elif (4)
    (4, 1, '20250915', 'enrolled'),
    (4, 3, '20250915', 'enrolled'),
    (4, 5, '20260216', 'enrolled'),
    (4, 6, '20260216', 'enrolled'),

    -- Can (5): kaydı yok

    -- Selin (6)
    (6, 1, '20250915', 'enrolled'),
    (6, 2, '20250915', 'enrolled'),
    (6, 3, '20250915', 'enrolled'),
    (6, 5, '20260216', 'enrolled'),
    (6, 6, '20260216', 'enrolled'),

    -- Burak (7)
    (7, 1, '20250915', 'enrolled'),
    (7, 2, '20250915', 'enrolled'),
    (7, 4, '20250915', 'enrolled'),
    (7, 5, '20260216', 'enrolled'),

    -- Deniz (8)
    (8, 1, '20250915', 'enrolled'),
    (8, 3, '20250915', 'enrolled'),
    (8, 5, '20260216', 'enrolled'),
    (8, 7, '20260216', 'enrolled'),

    -- Ece (9): bir ders bırakıldı
    (9, 4, '20250915', 'enrolled'),
    (9, 3, '20250915', 'enrolled'),
    (9, 2, '20250915', 'enrolled'),
    (9, 1, '20250915', 'dropped'),

    -- Kerem (10): MAT101 tekrar
    (10, 2, '20250915', 'enrolled'),
    (10, 7, '20260216', 'enrolled'),
    (10, 5, '20260216', 'enrolled'),
    (10, 6, '20260216', 'enrolled');

    ------------------------------------------------
    -- 10. GRADES
    -- 30 not kaydı
    -- Ortalama = %40 vize + %60 final
    ------------------------------------------------

    INSERT INTO GRADES
    (enrollment_id, midterm_score, final_score,
     average_score, letter_grade, pass_status)
    VALUES

    (1,  90, 95, 93.00, 'AA', 'Passed'),
    (2,  85, 80, 82.00, 'BB', 'Passed'),
    (3,  78, 82, 80.40, 'BB', 'Passed'),
    (4,  88, 92, 90.40, 'AA', 'Passed'),
    (5,  95, 90, 92.00, 'AA', 'Passed'),

    (6,  70, 65, 67.00, 'CC', 'Passed'),
    (7,  30, 40, 36.00, 'FF', 'Failed'),
    (8,  80, 85, 83.00, 'BB', 'Passed'),
    (9,  45, 50, 48.00, 'FD', 'Failed'),

    (10, 20, 35, 29.00, 'FF', 'Failed'),
    (11, 60, 72, 67.20, 'CC', 'Passed'),
    (12, 75, 80, 78.00, 'CB', 'Passed'),
    (13, 45, 50, 48.00, 'FD', 'Failed'),

    -- 14, 15 notsuz

    (16, 95, 96, 95.60, 'AA', 'Passed'),
    (17, 92, 94, 93.20, 'AA', 'Passed'),
    (18, 85, 88, 86.80, 'BA', 'Passed'),
    (19, 97, 93, 94.60, 'AA', 'Passed'),
    (20, 86, 87, 86.60, 'BA', 'Passed'),

    (21, 66, 70, 68.40, 'CC', 'Passed'),
    (22, 68, 72, 70.40, 'CC', 'Passed'),
    (23, 58, 62, 60.40, 'DC', 'Passed'),
    (24, 52, 55, 53.80, 'DD', 'Passed'),

    (25, 25, 30, 28.00, 'FF', 'Failed'),
    (26, 35, 28, 30.80, 'FF', 'Failed'),

    -- 27, 28 notsuz

    -- 29-31
    (29, 78, 82, 80.40, 'BB', 'Passed'),
    (30, 75, 78, 76.80, 'CB', 'Passed'),
    (31, 65, 68, 66.80, 'CC', 'Passed'),

    -- 32 dropped olduğu için not yok

    (33, 48, 50, 49.20, 'FD', 'Failed'),
    (34, 80, 84, 82.40, 'BB', 'Passed'),
    (35, 90, 88, 88.80, 'BA', 'Passed');



    select * from STUDENTS
    SELECT * FROM USERS
    SELECT * FROM INSTRUCTORS
    SELECT * FROM TERMS
    SELECT * FROM GRADES
    SELECT * FROM ENROLLMENTS
    SELECT * FROM DEPARTMENTS
    SELECT * FROM COURSES
    SELECT * FROM COURSE_OFFERINGS
