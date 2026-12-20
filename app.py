 
from flask import Flask, render_template, request, redirect
from database import get_connection
from rag.answer_generator import generate_answer

app = Flask(__name__)


# ================= DASHBOARD =================

@app.route('/dashboard')
def dashboard():
    con = get_connection()
    cursor = con.cursor()

    cursor.execute("SELECT COUNT(*) FROM student")
    total_students = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM course")
    total_courses = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM enrollment")
    total_enrollments = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM attendance")
    total_attendance = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM marks")
    total_marks = cursor.fetchone()[0]

    cursor.close()
    con.close()

    return render_template(
        "dashboard.html",
        total_students=total_students,
        total_courses=total_courses,
        total_enrollments=total_enrollments,
        total_attendance=total_attendance,
        total_marks=total_marks
    )


# ================= STUDENT MANAGEMENT =================

@app.route('/')
def home():
    con = get_connection()
    cursor = con.cursor(dictionary=True)

    cursor.execute("""
        SELECT student.*, department.d_name
        FROM student
        LEFT JOIN department ON student.d_id = department.d_id
        ORDER BY student.s_id
    """)

    students = cursor.fetchall()

    cursor.execute("SELECT * FROM department ORDER BY d_id")
    departments = cursor.fetchall()

    cursor.close()
    con.close()

    return render_template(
        "students.html",
        students=students,
        departments=departments
    )


@app.route('/add', methods=['POST'])
def add_student():
    name = request.form['name']
    email = request.form['email']
    age = int(request.form['age'])
    d_id = int(request.form['d_id'])

    con = get_connection()
    cursor = con.cursor()

    cursor.execute("SELECT COALESCE(MAX(s_id), 0) + 1 FROM student")
    new_id = cursor.fetchone()[0]

    cursor.execute("""
        INSERT INTO student (s_id, s_name, email, age, d_id)
        VALUES (%s, %s, %s, %s, %s)
    """, (new_id, name, email, age, d_id))

    con.commit()
    cursor.close()
    con.close()

    return redirect('/')


@app.route('/edit/<int:s_id>', methods=['GET', 'POST'])
def edit_student(s_id):
    con = get_connection()
    cursor = con.cursor(dictionary=True)

    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        age = int(request.form['age'])
        d_id = int(request.form['d_id'])

        cursor.execute("""
            UPDATE student
            SET s_name=%s, email=%s, age=%s, d_id=%s
            WHERE s_id=%s
        """, (name, email, age, d_id, s_id))

        con.commit()
        cursor.close()
        con.close()

        return redirect('/')

    cursor.execute("SELECT * FROM student WHERE s_id=%s", (s_id,))
    student = cursor.fetchone()

    cursor.execute("SELECT * FROM department ORDER BY d_id")
    departments = cursor.fetchall()

    cursor.close()
    con.close()

    if student is None:
        return "Student not found", 404

    return render_template(
        "edit.html",
        student=student,
        departments=departments
    )


@app.route('/delete/<int:s_id>', methods=['POST'])
def delete_student(s_id):
    con = get_connection()
    cursor = con.cursor()

    cursor.execute("DELETE FROM student WHERE s_id=%s", (s_id,))

    con.commit()
    cursor.close()
    con.close()

    return redirect('/')


# ================= COURSE MANAGEMENT =================

@app.route('/courses')
def courses():
    con = get_connection()
    cursor = con.cursor(dictionary=True)

    cursor.execute("""
        SELECT course.*, department.d_name
        FROM course
        LEFT JOIN department ON course.d_id = department.d_id
        ORDER BY course.c_id
    """)

    course_list = cursor.fetchall()

    cursor.execute("SELECT * FROM department ORDER BY d_id")
    departments = cursor.fetchall()

    cursor.close()
    con.close()

    return render_template(
        "courses.html",
        courses=course_list,
        departments=departments
    )


@app.route('/add_course', methods=['POST'])
def add_course():
    name = request.form['c_name']
    d_id = int(request.form['d_id'])

    con = get_connection()
    cursor = con.cursor()

    cursor.execute("SELECT COALESCE(MAX(c_id), 0) + 1 FROM course")
    new_id = cursor.fetchone()[0]

    cursor.execute("""
        INSERT INTO course (c_id, c_name, d_id)
        VALUES (%s, %s, %s)
    """, (new_id, name, d_id))

    con.commit()
    cursor.close()
    con.close()

    return redirect('/courses')


@app.route('/edit_course/<int:c_id>', methods=['GET', 'POST'])
def edit_course(c_id):
    con = get_connection()
    cursor = con.cursor(dictionary=True)

    if request.method == 'POST':
        name = request.form['c_name']
        d_id = int(request.form['d_id'])

        cursor.execute("""
            UPDATE course
            SET c_name=%s, d_id=%s
            WHERE c_id=%s
        """, (name, d_id, c_id))

        con.commit()
        cursor.close()
        con.close()

        return redirect('/courses')

    cursor.execute("SELECT * FROM course WHERE c_id=%s", (c_id,))
    course = cursor.fetchone()

    cursor.execute("SELECT * FROM department ORDER BY d_id")
    departments = cursor.fetchall()

    cursor.close()
    con.close()

    if course is None:
        return "Course not found", 404

    return render_template(
        "edit_course.html",
        course=course,
        departments=departments
    )


@app.route('/delete_course/<int:c_id>', methods=['POST'])
def delete_course(c_id):
    con = get_connection()
    cursor = con.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM enrollment WHERE c_id=%s",
        (c_id,)
    )

    if cursor.fetchone()[0] > 0:
        cursor.close()
        con.close()
        return "This course has student enrollments and cannot be deleted."

    cursor.execute("DELETE FROM course WHERE c_id=%s", (c_id,))

    con.commit()
    cursor.close()
    con.close()

    return redirect('/courses')


# ================= ENROLLMENT MANAGEMENT =================

@app.route('/enrollments')
def enrollments():
    con = get_connection()
    cursor = con.cursor(dictionary=True)

    cursor.execute("""
        SELECT enrollment.*,
               student.s_name,
               course.c_name
        FROM enrollment
        JOIN student ON enrollment.s_id = student.s_id
        JOIN course ON enrollment.c_id = course.c_id
        ORDER BY enrollment.enrollment_date DESC
    """)

    enrollment_list = cursor.fetchall()

    cursor.execute("SELECT s_id, s_name FROM student ORDER BY s_name")
    students = cursor.fetchall()

    cursor.execute("SELECT c_id, c_name FROM course ORDER BY c_name")
    courses_list = cursor.fetchall()

    cursor.close()
    con.close()

    return render_template(
        "enrollments.html",
        enrollments=enrollment_list,
        students=students,
        courses=courses_list
    )


@app.route('/add_enrollment', methods=['POST'])
def add_enrollment():
    s_id = int(request.form['s_id'])
    c_id = int(request.form['c_id'])
    enrollment_date = request.form['enrollment_date']

    con = get_connection()
    cursor = con.cursor()

    cursor.execute("""
        SELECT COUNT(*) FROM enrollment
        WHERE s_id=%s AND c_id=%s
    """, (s_id, c_id))

    if cursor.fetchone()[0] > 0:
        cursor.close()
        con.close()
        return "This student is already enrolled in this course."

    cursor.execute("""
        INSERT INTO enrollment (s_id, c_id, enrollment_date)
        VALUES (%s, %s, %s)
    """, (s_id, c_id, enrollment_date))

    con.commit()
    cursor.close()
    con.close()

    return redirect('/enrollments')


@app.route('/delete_enrollment/<int:s_id>/<int:c_id>', methods=['POST'])
def delete_enrollment(s_id, c_id):
    con = get_connection()
    cursor = con.cursor()

    cursor.execute("""
        DELETE FROM enrollment
        WHERE s_id=%s AND c_id=%s
    """, (s_id, c_id))

    con.commit()
    cursor.close()
    con.close()

    return redirect('/enrollments')


# ================= ATTENDANCE MANAGEMENT =================

@app.route('/attendance')
def attendance():
    con = get_connection()
    cursor = con.cursor(dictionary=True)

    cursor.execute("""
        SELECT attendance.*,
               student.s_name
        FROM attendance
        JOIN student ON attendance.s_id = student.s_id
        ORDER BY attendance.attendance_date DESC,
                 attendance.attendance_id DESC
    """)

    attendance_list = cursor.fetchall()

    cursor.execute("SELECT s_id, s_name FROM student ORDER BY s_name")
    students = cursor.fetchall()

    cursor.close()
    con.close()

    return render_template(
        "attendance.html",
        attendance_list=attendance_list,
        students=students
    )


@app.route('/add_attendance', methods=['POST'])
def add_attendance():
    s_id = int(request.form['s_id'])
    attendance_date = request.form['attendance_date']
    status = request.form['status']

    if status not in ['Present', 'Absent']:
        return "Invalid attendance status.", 400

    con = get_connection()
    cursor = con.cursor()

    cursor.execute("""
        SELECT COUNT(*) FROM attendance
        WHERE s_id=%s AND attendance_date=%s
    """, (s_id, attendance_date))

    if cursor.fetchone()[0] > 0:
        cursor.close()
        con.close()
        return "Attendance already marked for this student on this date."

    cursor.execute("""
        INSERT INTO attendance (s_id, attendance_date, status)
        VALUES (%s, %s, %s)
    """, (s_id, attendance_date, status))

    con.commit()
    cursor.close()
    con.close()

    return redirect('/attendance')


@app.route('/delete_attendance/<int:attendance_id>', methods=['POST'])
def delete_attendance(attendance_id):
    con = get_connection()
    cursor = con.cursor()

    cursor.execute("""
        DELETE FROM attendance
        WHERE attendance_id=%s
    """, (attendance_id,))

    con.commit()
    cursor.close()
    con.close()

    return redirect('/attendance')


# ================= MARKS MANAGEMENT =================

@app.route('/marks')
def marks_page():
    con = get_connection()
    cursor = con.cursor(dictionary=True)

    cursor.execute("""
        SELECT marks.*,
               student.s_name,
               course.c_name
        FROM marks
        JOIN student ON marks.s_id = student.s_id
        JOIN course ON marks.c_id = course.c_id
        ORDER BY marks.mark_id DESC
    """)

    marks_list = cursor.fetchall()

    cursor.execute("SELECT s_id, s_name FROM student ORDER BY s_name")
    students = cursor.fetchall()

    cursor.execute("SELECT c_id, c_name FROM course ORDER BY c_name")
    courses_list = cursor.fetchall()

    cursor.close()
    con.close()

    return render_template(
        "marks.html",
        marks_list=marks_list,
        students=students,
        courses=courses_list
    )


@app.route('/add_marks', methods=['POST'])
def add_marks():
    s_id = int(request.form['s_id'])
    c_id = int(request.form['c_id'])
    marks_obtained = int(request.form['marks_obtained'])

    if marks_obtained < 0 or marks_obtained > 100:
        return "Marks must be between 0 and 100.", 400

    con = get_connection()
    cursor = con.cursor()

    cursor.execute("""
        INSERT INTO marks (s_id, c_id, marks_obtained)
        VALUES (%s, %s, %s)
    """, (s_id, c_id, marks_obtained))

    con.commit()
    cursor.close()
    con.close()

    return redirect('/marks')


@app.route('/edit_marks/<int:mark_id>', methods=['GET', 'POST'])
def edit_marks(mark_id):
    con = get_connection()
    cursor = con.cursor(dictionary=True)

    if request.method == 'POST':
        s_id = int(request.form['s_id'])
        c_id = int(request.form['c_id'])
        marks_obtained = int(request.form['marks_obtained'])

        if marks_obtained < 0 or marks_obtained > 100:
            cursor.close()
            con.close()
            return "Marks must be between 0 and 100.", 400

        cursor.execute("""
            UPDATE marks
            SET s_id=%s, c_id=%s, marks_obtained=%s
            WHERE mark_id=%s
        """, (s_id, c_id, marks_obtained, mark_id))

        con.commit()
        cursor.close()
        con.close()

        return redirect('/marks')

    cursor.execute("SELECT * FROM marks WHERE mark_id=%s", (mark_id,))
    mark = cursor.fetchone()

    cursor.execute("SELECT s_id, s_name FROM student ORDER BY s_name")
    students = cursor.fetchall()

    cursor.execute("SELECT c_id, c_name FROM course ORDER BY c_name")
    courses_list = cursor.fetchall()

    cursor.close()
    con.close()

    if mark is None:
        return "Marks record not found.", 404

    return render_template(
        "edit_marks.html",
        mark=mark,
        students=students,
        courses=courses_list
    )


@app.route('/delete_marks/<int:mark_id>', methods=['POST'])
def delete_marks(mark_id):
    con = get_connection()
    cursor = con.cursor()

    cursor.execute(
        "DELETE FROM marks WHERE mark_id=%s",
        (mark_id,)
    )

    con.commit()
    cursor.close()
    con.close()

    return redirect('/marks')


# ================= AI ASSISTANT =================

@app.route('/ai-assistant')
def ai_assistant():
    return render_template(
        "ai_assistant.html",
        question="",
        answer=None
    )


@app.route('/ask-ai', methods=['POST'])
def ask_ai():
    question = request.form.get('question', '').strip()

    if not question:
        return render_template(
            "ai_assistant.html",
            question="",
            answer="Please enter a question."
        )

    try:
        answer = generate_answer(question)
    except Exception as error:
        app.logger.exception("AI assistant error")
        answer = "Sorry, the AI assistant encountered an error. Please try again."

    return render_template(
        "ai_assistant.html",
        question=question,
        answer=answer
    )


# ================= RUN APPLICATION =================

if __name__ == '__main__':
    app.run(debug=True)
