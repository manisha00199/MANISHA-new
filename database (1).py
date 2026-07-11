"""
database.py
------------
SQLAlchemy models + reusable CRUD functions for Students, Courses,
and Feedback. The `db` object defined here is initialized against the
Flask app in app.py via `db.init_app(app)`.
"""

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import CheckConstraint

db = SQLAlchemy()


# ==========================================================
# MODELS
# ==========================================================

class Student(db.Model):
    __tablename__ = 'Students'

    student_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False, unique=True)
    mobile = db.Column(db.String(15), nullable=False)
    gender = db.Column(db.Enum('Male', 'Female', 'Other', name='gender_enum'), nullable=False)
    address = db.Column(db.String(255), nullable=False)
    birthday = db.Column(db.Date, nullable=False)

    # One student -> many feedback entries. Deleting a student removes their feedback too.
    feedbacks = db.relationship('Feedback', backref='student', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Student {self.student_id} {self.name}>'


class Course(db.Model):
    __tablename__ = 'Courses'

    course_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    course_name = db.Column(db.String(100), nullable=False)
    credits = db.Column(db.Integer, nullable=False)

    __table_args__ = (
        CheckConstraint('credits > 0', name='chk_credits_positive'),
    )

    feedbacks = db.relationship('Feedback', backref='course', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Course {self.course_id} {self.course_name}>'


class Feedback(db.Model):
    __tablename__ = 'Feedback'

    feedback_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    student_id = db.Column(db.Integer, db.ForeignKey('Students.student_id', ondelete='CASCADE'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('Courses.course_id', ondelete='CASCADE'), nullable=False)
    feedback_text = db.Column(db.Text, nullable=False)

    def __repr__(self):
        return f'<Feedback {self.feedback_id}>'


# ==========================================================
# STUDENTS CRUD
# ==========================================================

def get_all_students():
    return Student.query.order_by(Student.student_id.desc()).all()


def get_student_by_id(student_id):
    return db.session.get(Student, student_id)


def add_student(name, email, mobile, gender, address, birthday):
    student = Student(
        name=name, email=email, mobile=mobile,
        gender=gender, address=address, birthday=birthday
    )
    db.session.add(student)
    db.session.commit()
    return student


def update_student(student_id, name, email, mobile, gender, address, birthday):
    student = db.session.get(Student, student_id)
    if not student:
        return None
    student.name = name
    student.email = email
    student.mobile = mobile
    student.gender = gender
    student.address = address
    student.birthday = birthday
    db.session.commit()
    return student


def delete_student(student_id):
    student = db.session.get(Student, student_id)
    if student:
        db.session.delete(student)
        db.session.commit()


# ==========================================================
# COURSES CRUD
# ==========================================================

def get_all_courses():
    return Course.query.order_by(Course.course_id.desc()).all()


def get_course_by_id(course_id):
    return db.session.get(Course, course_id)


def add_course(course_name, credits):
    course = Course(course_name=course_name, credits=credits)
    db.session.add(course)
    db.session.commit()
    return course


def update_course(course_id, course_name, credits):
    course = db.session.get(Course, course_id)
    if not course:
        return None
    course.course_name = course_name
    course.credits = credits
    db.session.commit()
    return course


def delete_course(course_id):
    course = db.session.get(Course, course_id)
    if course:
        db.session.delete(course)
        db.session.commit()


# ==========================================================
# FEEDBACK CRUD
# ==========================================================

def get_all_feedback():
    """Joined so templates can show student/course names, not just IDs."""
    return (
        Feedback.query
        .join(Student, Feedback.student_id == Student.student_id)
        .join(Course, Feedback.course_id == Course.course_id)
        .order_by(Feedback.feedback_id.desc())
        .all()
    )


def get_feedback_by_id(feedback_id):
    return db.session.get(Feedback, feedback_id)


def add_feedback(student_id, course_id, feedback_text):
    feedback = Feedback(student_id=student_id, course_id=course_id, feedback_text=feedback_text)
    db.session.add(feedback)
    db.session.commit()
    return feedback


def update_feedback(feedback_id, student_id, course_id, feedback_text):
    feedback = db.session.get(Feedback, feedback_id)
    if not feedback:
        return None
    feedback.student_id = student_id
    feedback.course_id = course_id
    feedback.feedback_text = feedback_text
    db.session.commit()
    return feedback


def delete_feedback(feedback_id):
    feedback = db.session.get(Feedback, feedback_id)
    if feedback:
        db.session.delete(feedback)
        db.session.commit()


# ==========================================================
# DASHBOARD COUNTS
# ==========================================================

def get_counts():
    return {
        "students": Student.query.count(),
        "courses": Course.query.count(),
        "feedback": Feedback.query.count(),
    }