CREATE DATABASE IF NOT EXISTS college_management;

USE college_management;

CREATE TABLE department (
    d_id INT PRIMARY KEY,
    d_name VARCHAR(50) UNIQUE NOT NULL
);

CREATE TABLE course (
    c_id INT PRIMARY KEY,
    c_name VARCHAR(50) NOT NULL,
    d_id INT,
    FOREIGN KEY (d_id) REFERENCES department(d_id)
);

CREATE TABLE student (
    s_id INT PRIMARY KEY,
    s_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE,
    age INT,
    d_id INT,
    FOREIGN KEY (d_id) REFERENCES department(d_id)
);

CREATE TABLE enrollment (
    s_id INT,
    c_id INT,
    enrollment_date DATE,
    PRIMARY KEY (s_id, c_id),
    FOREIGN KEY (s_id) REFERENCES student(s_id),
    FOREIGN KEY (c_id) REFERENCES course(c_id)
);

CREATE TABLE attendance (
    attendance_id INT PRIMARY KEY AUTO_INCREMENT,
    s_id INT,
    attendance_date DATE,
    status VARCHAR(10),
    FOREIGN KEY (s_id) REFERENCES student(s_id)
);

CREATE TABLE marks (
    mark_id INT PRIMARY KEY AUTO_INCREMENT,
    s_id INT,
    c_id INT,
    marks_obtained INT,
    FOREIGN KEY (s_id) REFERENCES student(s_id),
    FOREIGN KEY (c_id) REFERENCES course(c_id)
);
INSERT INTO department VALUES
(1, 'CSE'),
(2, 'ECE'),
(3, 'IT');

INSERT INTO course VALUES
(101, 'Python', 1),
(102, 'Java', 1),
(103, 'Computer Networks', 1);

INSERT INTO student VALUES
(1, 'Manasa', 'manasa@gmail.com', 20, 1),
(2, 'Sowmya', 'sowmya@gmail.com', 20, 1),
(3, 'Harish', 'harish@gmail.com', 21, 2);

INSERT INTO enrollment VALUES
(1, 101, '2026-12-19'),
(1, 102, '2026-12-19'),
(2, 101, '2026-12-19'),
(3, 103, '2026-12-19');

INSERT INTO attendance
(s_id, attendance_date, status)
VALUES
(1, '2026-12-19', 'Present'),
(2, '2026-12-19', 'Absent'),
(3, '2026-12-19', 'Present');

INSERT INTO marks
(s_id, c_id, marks_obtained)
VALUES
(1, 101, 90),
(1, 102, 85),
(2, 101, 95),
(3, 103, 80);
SELECT * FROM student;

SELECT * FROM department;

SELECT * FROM course;