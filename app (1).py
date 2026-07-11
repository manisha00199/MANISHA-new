"""
app.py
------
Flask application entry point. Contains routes only — all database
logic lives in database.py so the code stays organized and reusable.
"""

from flask import Flask, render_template, request, redirect, url_for, flash
from datetime import datetime
import database as db  # db.db is the SQLAlchemy instance; db.<fn>() are the CRUD helpers

app = Flask(__name__)
app.config.from_object('config.Config')

# Wire the SQLAlchemy instance defined in database.py to this app
db.db.init_app(app)

with app.app_context():
    db.db.create_all()  # creates tables if they don't already exist (schema.sql also works)


# ==========================================================
# HOME / DASHBOARD
# ==========================================================

@app.route('/')
def index():
    counts = db.get_counts()
    return render_template('index.html', counts=counts)


# ==========================================================
# STUDENTS ROUTES
# ==========================================================

@app.route('/students')
def students_list():
    students = db.get_all_students()
    return render_template('students_list.html', students=students)


@app.route('/students/add', methods=['GET', 'POST'])
def students_add():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        mobile = request.form.get('mobile', '').strip()
        gender = request.form.get('gender', '').strip()
        address = request.form.get('address', '').strip()
        birthday = request.form.get('birthday', '').strip()

        errors = validate_student(name, email, mobile, gender, address, birthday)
        if errors:
            for e in errors:
                flash(e, 'danger')
            return render_template('students_form.html', student=request.form, action='Add')

        db.add_student(name, email, mobile, gender, address, parse_date(birthday))
        flash('Student added successfully!', 'success')
        return redirect(url_for('students_list'))

    return render_template('students_form.html', student=None, action='Add')


@app.route('/students/edit/<int:student_id>', methods=['GET', 'POST'])
def students_edit(student_id):
    student = db.get_student_by_id(student_id)
    if not student:
        flash('Student not found.', 'danger')
        return redirect(url_for('students_list'))

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        mobile = request.form.get('mobile', '').strip()
        gender = request.form.get('gender', '').strip()
        address = request.form.get('address', '').strip()
        birthday = request.form.get('birthday', '').strip()

        errors = validate_student(name, email, mobile, gender, address, birthday)
        if errors:
            for e in errors:
                flash(e, 'danger')
            merged = dict(request.form)
            merged['student_id'] = student_id
            return render_template('students_form.html', student=merged, action='Edit')

        db.update_student(student_id, name, email, mobile, gender, address, parse_date(birthday))
        flash('Student updated successfully!', 'success')
        return redirect(url_for('students_list'))

    return render_template('students_form.html', student=student, action='Edit')


@app.route('/students/delete/<int:student_id>', methods=['POST'])
def students_delete(student_id):
    db.delete_student(student_id)
    flash('Student deleted successfully!', 'success')
    return redirect(url_for('students_list'))


# ==========================================================
# COURSES ROUTES
# ==========================================================

@app.route('/courses')
def courses_list():
    courses = db.get_all_courses()
    return render_template('courses_list.html', courses=courses)


@app.route('/courses/add', methods=['GET', 'POST'])
def courses_add():
    if request.method == 'POST':
        course_name = request.form.get('course_name', '').strip()
        credits = request.form.get('credits', '').strip()

        errors = validate_course(course_name, credits)
        if errors:
            for e in errors:
                flash(e, 'danger')
            return render_template('courses_form.html', course=request.form, action='Add')

        db.add_course(course_name, credits)
        flash('Course added successfully!', 'success')
        return redirect(url_for('courses_list'))

    return render_template('courses_form.html', course=None, action='Add')


@app.route('/courses/edit/<int:course_id>', methods=['GET', 'POST'])
def courses_edit(course_id):
    course = db.get_course_by_id(course_id)
    if not course:
        flash('Course not found.', 'danger')
        return redirect(url_for('courses_list'))

    if request.method == 'POST':
        course_name = request.form.get('course_name', '').strip()
        credits = request.form.get('credits', '').strip()

        errors = validate_course(course_name, credits)
        if errors:
            for e in errors:
                flash(e, 'danger')
            merged = dict(request.form)
            merged['course_id'] = course_id
            return render_template('courses_form.html', course=merged, action='Edit')

        db.update_course(course_id, course_name, credits)
        flash('Course updated successfully!', 'success')
        return redirect(url_for('courses_list'))

    return render_template('courses_form.html', course=course, action='Edit')


@app.route('/courses/delete/<int:course_id>', methods=['POST'])
def courses_delete(course_id):
    db.delete_course(course_id)
    flash('Course deleted successfully!', 'success')
    return redirect(url_for('courses_list'))


# ==========================================================
# FEEDBACK ROUTES
# ==========================================================

@app.route('/feedback')
def feedback_list():
    feedback = db.get_all_feedback()
    return render_template('feedback_list.html', feedback=feedback)


@app.route('/feedback/add', methods=['GET', 'POST'])
def feedback_add():
    students = db.get_all_students()
    courses = db.get_all_courses()

    if request.method == 'POST':
        student_id = request.form.get('student_id', '').strip()
        course_id = request.form.get('course_id', '').strip()
        feedback_text = request.form.get('feedback_text', '').strip()

        errors = validate_feedback(student_id, course_id, feedback_text)
        if errors:
            for e in errors:
                flash(e, 'danger')
            return render_template('feedback_form.html', feedback=request.form,
                                    students=students, courses=courses, action='Add')

        db.add_feedback(student_id, course_id, feedback_text)
        flash('Feedback submitted successfully!', 'success')
        return redirect(url_for('feedback_list'))

    return render_template('feedback_form.html', feedback=None,
                            students=students, courses=courses, action='Add')


@app.route('/feedback/edit/<int:feedback_id>', methods=['GET', 'POST'])
def feedback_edit(feedback_id):
    feedback = db.get_feedback_by_id(feedback_id)
    students = db.get_all_students()
    courses = db.get_all_courses()

    if not feedback:
        flash('Feedback not found.', 'danger')
        return redirect(url_for('feedback_list'))

    if request.method == 'POST':
        student_id = request.form.get('student_id', '').strip()
        course_id = request.form.get('course_id', '').strip()
        feedback_text = request.form.get('feedback_text', '').strip()

        errors = validate_feedback(student_id, course_id, feedback_text)
        if errors:
            for e in errors:
                flash(e, 'danger')
            merged = dict(request.form)
            merged['feedback_id'] = feedback_id
            return render_template('feedback_form.html', feedback=merged,
                                    students=students, courses=courses, action='Edit')

        db.update_feedback(feedback_id, student_id, course_id, feedback_text)
        flash('Feedback updated successfully!', 'success')
        return redirect(url_for('feedback_list'))

    return render_template('feedback_form.html', feedback=feedback,
                            students=students, courses=courses, action='Edit')


@app.route('/feedback/delete/<int:feedback_id>', methods=['POST'])
def feedback_delete(feedback_id):
    db.delete_feedback(feedback_id)
    flash('Feedback deleted successfully!', 'success')
    return redirect(url_for('feedback_list'))


# ==========================================================
# VALIDATION HELPERS (kept here so routes stay short & reusable)
# ==========================================================

def parse_date(date_str):
    """Convert an HTML date input's 'YYYY-MM-DD' string into a Python date object.
    SQLAlchemy's Date column (unlike the raw MySQL driver) requires an actual
    date object rather than a plain string."""
    return datetime.strptime(date_str, '%Y-%m-%d').date()


def validate_student(name, email, mobile, gender, address, birthday):
    errors = []
    if not name:
        errors.append('Name is required.')
    if not email or '@' not in email:
        errors.append('A valid email is required.')
    if not mobile or not mobile.isdigit() or len(mobile) < 7:
        errors.append('A valid mobile number is required.')
    if gender not in ('Male', 'Female', 'Other'):
        errors.append('Please select a gender.')
    if not address:
        errors.append('Address is required.')
    if not birthday:
        errors.append('Birthday is required.')
    else:
        try:
            datetime.strptime(birthday, '%Y-%m-%d')
        except ValueError:
            errors.append('Birthday must be a valid date (YYYY-MM-DD).')
    return errors


def validate_course(course_name, credits):
    errors = []
    if not course_name:
        errors.append('Course name is required.')
    if not credits or not str(credits).isdigit() or int(credits) <= 0:
        errors.append('Credits must be a positive number.')
    return errors


def validate_feedback(student_id, course_id, feedback_text):
    errors = []
    if not student_id:
        errors.append('Please select a student.')
    if not course_id:
        errors.append('Please select a course.')
    if not feedback_text:
        errors.append('Feedback text is required.')
    return errors


if __name__ == '__main__':
    app.run(debug=True)