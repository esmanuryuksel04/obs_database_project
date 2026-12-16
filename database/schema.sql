 CREATE TABLE USERS (
    user_id_ INT IDENTITY(1,1) PRIMARY KEY,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(50) NOT NULL,
    role_ VARCHAR(50) NOT NULL,

    CONSTRAINT CK_Users_Role
        CHECK (role_ IN ('admin', 'instructor', 'student'))
);

CREATE TABLE DEPARTMENTS (
    department_id INT IDENTITY(1,1) PRIMARY KEY,
    department_name VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE COURSES (
    course_id INT IDENTITY(1,1) PRIMARY KEY,
    department_id INT NOT NULL,
    course_code VARCHAR(20) NOT NULL UNIQUE,
    course_name VARCHAR(100) NOT NULL,
    credits DECIMAL(3,1) NOT NULL,
    ects INT NOT NULL,

    CONSTRAINT FK_Courses_Departments
        FOREIGN KEY (department_id) REFERENCES DEPARTMENTS(department_id),
    CONSTRAINT CK_Courses_Credits CHECK (credits > 0),
    CONSTRAINT CK_Courses_Ects CHECK (ects > 0)
);

CREATE TABLE TERMS (
    term_id INT IDENTITY(1,1) PRIMARY KEY,
    academic_year DATE NOT NULL,
    semester VARCHAR(20) NOT NULL,
    is_active BIT NOT NULL DEFAULT 0,

    CONSTRAINT UQ_Terms_Year_Semester
        UNIQUE (academic_year, semester),
    CONSTRAINT CK_Terms_Semester
        CHECK (semester IN ('Fall', 'Spring', 'Summer'))
);

CREATE TABLE INSTRUCTORS (
    instructor_id INT IDENTITY(1,1) PRIMARY KEY,
    user_id_ INT NOT NULL UNIQUE,
    department_id INT NOT NULL,
    title VARCHAR(50) NULL,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,

    CONSTRAINT FK_Instructors_Users
        FOREIGN KEY (user_id_) REFERENCES USERS(user_id_),
    CONSTRAINT FK_Instructors_Departments
        FOREIGN KEY (department_id) REFERENCES DEPARTMENTS(department_id)
);

CREATE TABLE STUDENTS (
    student_id INT IDENTITY(1,1) PRIMARY KEY,
    user_id_ INT NOT NULL UNIQUE,
    department_id INT NOT NULL,
    student_number INT NOT NULL UNIQUE,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    enrollment_year INT NOT NULL,

    CONSTRAINT FK_Students_Users
        FOREIGN KEY (user_id_) REFERENCES USERS(user_id_),
    CONSTRAINT FK_Students_Departments
        FOREIGN KEY (department_id) REFERENCES DEPARTMENTS(department_id),
    CONSTRAINT CK_Students_EnrollmentYear
        CHECK (enrollment_year BETWEEN 1990 AND 2100)
);

CREATE TABLE COURSE_OFFERINGS (
    offering_id INT IDENTITY(1,1) PRIMARY KEY,
    course_id INT NOT NULL,
    term_id INT NOT NULL,
    instructor_id INT NOT NULL,
    capacity INT NOT NULL DEFAULT 30,

    CONSTRAINT FK_CourseOfferings_Courses
        FOREIGN KEY (course_id) REFERENCES COURSES(course_id),
    CONSTRAINT FK_CourseOfferings_Terms
        FOREIGN KEY (term_id) REFERENCES TERMS(term_id),
    CONSTRAINT FK_CourseOfferings_Instructors
        FOREIGN KEY (instructor_id) REFERENCES INSTRUCTORS(instructor_id),
    CONSTRAINT CK_CourseOfferings_Capacity CHECK (capacity > 0)
);

CREATE TABLE ENROLLMENTS (
    enrollment_id INT IDENTITY(1,1) PRIMARY KEY,
    student_id INT NOT NULL,
    offering_id INT NOT NULL,
    enrolled_at DATETIME2 NOT NULL DEFAULT GETDATE(),
    status_ VARCHAR(20) NOT NULL DEFAULT 'enrolled',

    CONSTRAINT UQ_Enrollments_Student_Offering
        UNIQUE (student_id, offering_id),
    CONSTRAINT FK_Enrollments_Students
        FOREIGN KEY (student_id) REFERENCES STUDENTS(student_id),
    CONSTRAINT FK_Enrollments_CourseOfferings
        FOREIGN KEY (offering_id) REFERENCES COURSE_OFFERINGS(offering_id),
    CONSTRAINT CK_Enrollments_Status
        CHECK (status_ IN ('enrolled', 'dropped'))
);

CREATE TABLE GRADES (
    grade_id INT IDENTITY(1,1) PRIMARY KEY,
    enrollment_id INT NOT NULL UNIQUE,
    midterm_score DECIMAL(5,2) NULL,
    final_score DECIMAL(5,2) NULL,
    average_score DECIMAL(5,2) NULL,
    letter_grade VARCHAR(2) NULL,
    pass_status VARCHAR(20) NULL,

    CONSTRAINT FK_Grades_Enrollments
        FOREIGN KEY (enrollment_id) REFERENCES ENROLLMENTS(enrollment_id),
    CONSTRAINT CK_Grades_Midterm CHECK (midterm_score BETWEEN 0 AND 100),
    CONSTRAINT CK_Grades_Final CHECK (final_score BETWEEN 0 AND 100),
    CONSTRAINT CK_Grades_Average CHECK (average_score BETWEEN 0 AND 100),
    CONSTRAINT CK_Grades_Letter
        CHECK (letter_grade IN ('AA', 'BA', 'BB', 'CB', 'CC', 'DC', 'DD', 'FD', 'FF')),
    CONSTRAINT CK_Grades_PassStatus
        CHECK (pass_status IN ('Passed', 'Failed'))
);
GO
--MS SQL Server'da CREATE PROCEDURE üstteki başka bir SQL koduyla aynı pakette çalışamaz,
--aralrına GO koy.

CREATE OR ALTER PROCEDURE sp_add_student
--Disaridan(Python'dan veya EXEC ie' verilecek parametreler
  @email VARCHAR(100),
  @password_hash VARCHAR(50),
  @department_id INT,
  @student_number INT,
  @first_name VARCHAR(50),
  @last_name VARCHAR(50),
  @enrollment_year INT
AS
BEGIN
   SET NOCOUNT ON;
   BEGIN TRY
      BEGIN TRANSACTION; -- ya hep ya hiç
         INSERT INTO USERS(email, password_hash, role_)
                   VALUES(@email, @password_hash, 'student');
         --Az önce USERS'a otomatik verilen yeni user_id_ numarasını yakalar.
         DECLARE @new_user_id INT = SCOPE_IDENTITY();
         --YakalaN id ile STUDENTS tablosune profil eklenir
         INSERT INTO STUDENTS (user_id_, department_id, student_number, first_name, last_name, enrollment_year)
                    VALUES(@new_user_id, @department_id, @student_number, @first_name, @last_name, @enrollment_year);

        COMMIT TRANSACTION; --kalıcı kaydetme

   END TRY
   BEGIN CATCH
       --Açık bir transaction (@@TRANCOUNT > 0) olursa, başa dön
       IF @@TRANCOUNT > 0 
           ROLLBACK TRANSACTION;
       THROW;
   END CATCH;
END;
GO

CREATE OR ALTER PROCEDURE sp_add_instructor
  @email VARCHAR(100),
  @password_hash VARCHAR(50),
  @department_id INT,
  @title VARCHAR(50),
  @first_name VARCHAR(50),
  @last_name VARCHAR(50)
AS
BEGIN
  SET NOCOUNT ON;
  BEGIN TRY
     BEGIN TRANSACTION;

     INSERT INTO USERS(email, password_hash, role_)
                 VALUES(@email, @password_hash, 'instructor');
     DECLARE @new_user_id INT = SCOPE_IDENTITY();
     INSERT INTO INSTRUCTORS(user_id_, department_id, title, first_name, last_name)
                 VALUES(@new_user_id, @department_id, @title, @first_name, @last_name);
     
     COMMIT TRANSACTION;
   END TRY
   BEGIN CATCH
       IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
       THROW;
   END CATCH
END;
GO

CREATE OR ALTER PROCEDURE sp_set_active_term
  @term_id INT
AS
BEGIN
  SET NOCOUNT ON;
  BEGIN TRY
    BEGIN TRANSACTION;
    
    UPDATE TERMS SET is_active = 0
    UPDATE TERMS SET is_active = 1 WHERE term_id = @term_id

    COMMIT TRANSACTION;
  END TRY
  BEGIN CATCH
    IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
    THROW
  END CATCH
END;



--DROP PROCEDURE IF EXISTS sp_add_student
--DROP PROCEDURE IF EXISTS sp_add_instructor
--DROP PROCEDURE IF EXISTS sp_set_active_term

