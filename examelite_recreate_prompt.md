# ExamElite – Full Project Recreation Prompt
> Paste this entire prompt into Google AI Studio (or any LLM) to recreate the project from scratch with correct structure for Render deployment.

---

## TASK

You are a senior Python/Flask developer. Recreate the **ExamElite** online exam management web application exactly as described below. Follow every structural rule precisely.

---

## STRUCTURAL RULES (MUST FOLLOW)

1. **All templates go in the ROOT `templates/` folder** (organized in sub-folders by module). Flask will find them automatically.
2. **CSS file goes in BOTH `static/css/style.css` AND a copy at `static/style.css`** (root-level static for direct access).
3. The project root must contain: `app.py`, `config.py`, `extensions.py`, `models.py`, `requirements.txt`, `Procfile`, `render.yaml`.
4. Blueprints go in `modules/<name>/` with `__init__.py` and `routes.py` each.
5. No `__pycache__` folders, no `.pyc` files, no `app.db` in the repo.
6. Use **gunicorn** for production. SQLite for local, `DATABASE_URL` env var for Render.

### Final folder structure:
```
examelite/
├── app.py
├── config.py
├── extensions.py
├── models.py
├── requirements.txt
├── Procfile
├── render.yaml
├── static/
│   ├── style.css          ← copy of style.css also at root static level
│   └── css/
│       └── style.css      ← main CSS file
└── templates/             ← ALL templates here at root level
    ├── base.html
    ├── index.html
    ├── auth/
    │   ├── login.html
    │   └── register.html
    ├── dashboard/
    │   ├── admin.html
    │   ├── teacher.html
    │   └── student.html
    ├── course/
    │   ├── index.html
    │   ├── create.html
    │   ├── edit.html
    │   └── view.html
    ├── exam/
    │   ├── index.html
    │   ├── create.html
    │   └── add_questions.html
    ├── taking/
    │   ├── index.html
    │   └── exam.html
    ├── result/
    │   └── index.html
    ├── analytics/
    │   ├── student_index.html
    │   └── teacher_index.html
    └── profile/
        ├── index.html
        ├── edit.html
        └── change_password.html
└── modules/
    ├── __init__.py         ← empty
    ├── auth/
    │   ├── __init__.py
    │   └── routes.py
    ├── dashboard/
    │   ├── __init__.py
    │   └── routes.py
    ├── course/
    │   ├── __init__.py
    │   └── routes.py
    ├── exam/
    │   ├── __init__.py
    │   └── routes.py
    ├── taking/
    │   ├── __init__.py
    │   └── routes.py
    ├── result/
    │   ├── __init__.py
    │   └── routes.py
    ├── analytics/
    │   ├── __init__.py
    │   └── routes.py
    └── profile/
        ├── __init__.py
        └── routes.py
```

---

## FILE CONTENTS

### `requirements.txt`
```
Flask==3.0.0
Flask-SQLAlchemy==3.1.1
Flask-Login==0.6.3
Flask-Migrate==4.0.5
Werkzeug==3.0.1
email_validator
gunicorn==21.2.0
```

### `Procfile`
```
web: gunicorn app:app
```

### `render.yaml`
```yaml
services:
  - type: web
    name: exam-elite
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: gunicorn app:app
    envVars:
      - key: FLASK_APP
        value: app.py
      - key: FLASK_ENV
        value: production
      - key: SECRET_KEY
        generateValue: true
      - key: DATABASE_URL
        value: sqlite:///instance/app.db
```

### `config.py`
```python
import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'you-will-never-guess'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(os.path.abspath(os.path.dirname(__file__)), 'app.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
```

### `extensions.py`
```python
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate

db = SQLAlchemy()
login_manager = LoginManager()
migrate = Migrate()
```

### `models.py`
```python
from extensions import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), index=True, unique=True)
    email = db.Column(db.String(120), index=True, unique=True)
    password_hash = db.Column(db.String(128))
    role = db.Column(db.String(20), default='student')  # admin, teacher, student
    bio = db.Column(db.String(256))
    avatar_url = db.Column(db.String(256))

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Course(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    teacher_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    teacher = db.relationship('User', backref='courses_taught')
    exams = db.relationship('Exam', backref='course', cascade='all, delete-orphan', lazy='dynamic')
    students = db.relationship('User', secondary='enrollment', back_populates='enrolled_courses')

enrollment = db.Table('enrollment',
    db.Column('user_id', db.Integer, db.ForeignKey('user.id'), primary_key=True),
    db.Column('course_id', db.Integer, db.ForeignKey('course.id'), primary_key=True),
    db.Column('date_enrolled', db.DateTime, default=datetime.utcnow)
)

User.enrolled_courses = db.relationship('Course', secondary=enrollment, back_populates='students')

class Exam(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'))
    date_created = db.Column(db.DateTime, default=datetime.utcnow)
    duration_minutes = db.Column(db.Integer, default=60)
    questions = db.relationship('Question', backref='exam', cascade='all, delete-orphan', lazy='dynamic')

class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey('exam.id'))
    text = db.Column(db.Text, nullable=False)
    option_a = db.Column(db.String(200))
    option_b = db.Column(db.String(200))
    option_c = db.Column(db.String(200))
    option_d = db.Column(db.String(200))
    correct_option = db.Column(db.String(1))  # 'A', 'B', 'C', or 'D'
    marks = db.Column(db.Integer, default=1)

class Result(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    exam_id = db.Column(db.Integer, db.ForeignKey('exam.id'))
    score = db.Column(db.Float)
    total_marks = db.Column(db.Integer)
    date_taken = db.Column(db.DateTime, default=datetime.utcnow)
    student = db.relationship('User', backref='results')
    exam = db.relationship('Exam', backref='results')
```

### `app.py`
```python
from flask import Flask, render_template
from config import Config
from extensions import db, login_manager, migrate
from models import User, Result

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)

    login_manager.login_view = 'auth.login'

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    from modules.auth import auth_bp
    from modules.dashboard import dashboard_bp
    from modules.course import course_bp
    from modules.exam import exam_bp
    from modules.taking import taking_bp
    from modules.result import result_bp
    from modules.analytics import analytics_bp
    from modules.profile import profile_bp

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(dashboard_bp, url_prefix='/dashboard')
    app.register_blueprint(course_bp, url_prefix='/course')
    app.register_blueprint(exam_bp, url_prefix='/exam')
    app.register_blueprint(taking_bp, url_prefix='/taking')
    app.register_blueprint(result_bp, url_prefix='/result')
    app.register_blueprint(analytics_bp, url_prefix='/analytics')
    app.register_blueprint(profile_bp, url_prefix='/profile')

    @app.route('/')
    def index():
        exams_done = Result.query.count()
        return render_template('index.html', exams_done=exams_done)

    return app

app = create_app()

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
```

---

## MODULES

### `modules/__init__.py`
```python
# empty
```

### `modules/auth/__init__.py`
```python
from flask import Blueprint
auth_bp = Blueprint('auth', __name__)
from . import routes
```

### `modules/auth/routes.py`
```python
from flask import render_template, redirect, url_for, flash, request
from . import auth_bp
from models import User
from extensions import db
from flask_login import login_user, logout_user, login_required
from sqlalchemy.exc import IntegrityError
import re

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        role = request.form.get('role')
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            if user.role == role:
                login_user(user)
                flash('Login successful!', 'success')
                return redirect(url_for('dashboard.index'))
            else:
                flash('Invalid role selected for this user.', 'danger')
        else:
            flash('Invalid username or password', 'danger')
    return render_template('auth/login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password')
        role = request.form.get('role')
        if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]{3,19}', username):
            flash('Username must be 4-20 characters, start with a letter, and contain only letters, numbers, or underscore.', 'warning')
            return redirect(url_for('auth.register'))
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'warning')
            return redirect(url_for('auth.register'))
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'warning')
            return redirect(url_for('auth.register'))
        new_user = User(username=username, email=email, role=role)
        new_user.set_password(password)
        db.session.add(new_user)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash('Username or email already exists', 'warning')
            return redirect(url_for('auth.register'))
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('auth.login'))
    return render_template('auth/register.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))
```

### `modules/dashboard/__init__.py`
```python
from flask import Blueprint
dashboard_bp = Blueprint('dashboard', __name__)
from . import routes
```

### `modules/dashboard/routes.py`
```python
from flask import render_template
from . import dashboard_bp
from models import User
from flask_login import login_required, current_user

@dashboard_bp.route('/')
@login_required
def index():
    if current_user.role == 'admin':
        students = User.query.filter_by(role='student').all()
        student_data = []
        for student in students:
            results = student.results
            exams_taken = len(results)
            avg_score = round(sum([r.score for r in results]) / exams_taken, 2) if exams_taken > 0 else 0
            student_data.append({
                'username': student.username,
                'email': student.email,
                'exams_taken': exams_taken,
                'avg_score': avg_score
            })
        return render_template('dashboard/admin.html', students=student_data)
    elif current_user.role == 'teacher':
        return render_template('dashboard/teacher.html')
    else:
        return render_template('dashboard/student.html')
```

### `modules/course/__init__.py`
```python
from flask import Blueprint
course_bp = Blueprint('course', __name__)
from . import routes
```

### `modules/course/routes.py`
```python
from flask import render_template, redirect, url_for, flash, request
from . import course_bp
from models import Course, User, db
from flask_login import login_required, current_user

@course_bp.route('/')
@login_required
def index():
    courses = Course.query.all()
    return render_template('course/index.html', courses=courses)

@course_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    if current_user.role not in ['admin', 'teacher']:
        flash('Unauthorized access', 'danger')
        return redirect(url_for('dashboard.index'))
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        new_course = Course(name=name, description=description, teacher_id=current_user.id)
        db.session.add(new_course)
        db.session.commit()
        flash('Course created successfully!', 'success')
        return redirect(url_for('course.index'))
    return render_template('course/create.html')

@course_bp.route('/enroll/<int:course_id>')
@login_required
def enroll(course_id):
    if current_user.role != 'student':
        flash('Only students can enroll', 'warning')
        return redirect(url_for('course.index'))
    course = Course.query.get_or_404(course_id)
    if course in current_user.enrolled_courses:
        flash('Already enrolled!', 'info')
    else:
        current_user.enrolled_courses.append(course)
        db.session.commit()
        flash(f'Enrolled in {course.name} successfully!', 'success')
    return redirect(url_for('course.index'))

@course_bp.route('/edit/<int:course_id>', methods=['GET', 'POST'])
@login_required
def edit(course_id):
    if current_user.role not in ['admin', 'teacher']:
        flash('Unauthorized access', 'danger')
        return redirect(url_for('dashboard.index'))
    course = Course.query.get_or_404(course_id)
    if current_user.role == 'teacher' and course.teacher_id != current_user.id:
        flash('You can only manage your own courses', 'danger')
        return redirect(url_for('course.index'))
    if request.method == 'POST':
        course.name = request.form.get('name')
        course.description = request.form.get('description')
        db.session.commit()
        flash('Course updated successfully!', 'success')
        return redirect(url_for('course.index'))
    return render_template('course/edit.html', course=course)

@course_bp.route('/delete/<int:course_id>', methods=['POST'])
@login_required
def delete(course_id):
    if current_user.role not in ['admin', 'teacher']:
        flash('Unauthorized access', 'danger')
        return redirect(url_for('dashboard.index'))
    course = Course.query.get_or_404(course_id)
    if current_user.role == 'teacher' and course.teacher_id != current_user.id:
        flash('You can only delete your own courses', 'danger')
        return redirect(url_for('course.index'))
    db.session.delete(course)
    db.session.commit()
    flash('Course deleted successfully!', 'success')
    return redirect(url_for('course.index'))

@course_bp.route('/view/<int:course_id>')
@login_required
def view(course_id):
    course = Course.query.get_or_404(course_id)
    return render_template('course/view.html', course=course)
```

### `modules/exam/__init__.py`
```python
from flask import Blueprint
exam_bp = Blueprint('exam', __name__)
from . import routes
```

### `modules/exam/routes.py`
```python
from flask import render_template, redirect, url_for, flash, request
from . import exam_bp
from models import Exam, Question, Course, db
from flask_login import login_required, current_user

@exam_bp.route('/')
@login_required
def index():
    if current_user.role == 'student':
        flash('Students cannot access Exam Management', 'danger')
        return redirect(url_for('dashboard.index'))
    exams = Exam.query.all()
    return render_template('exam/index.html', exams=exams)

@exam_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    if current_user.role not in ['admin', 'teacher']:
        return redirect(url_for('dashboard.index'))
    courses = Course.query.all() if current_user.role == 'admin' else Course.query.filter_by(teacher_id=current_user.id).all()
    if request.method == 'POST':
        title = request.form.get('title')
        course_id = request.form.get('course_id')
        duration = request.form.get('duration')
        new_exam = Exam(title=title, course_id=course_id, duration_minutes=duration)
        db.session.add(new_exam)
        db.session.commit()
        flash('Exam created! Now add questions.', 'success')
        return redirect(url_for('exam.add_questions', exam_id=new_exam.id))
    return render_template('exam/create.html', courses=courses)

@exam_bp.route('/<int:exam_id>/add_questions', methods=['GET', 'POST'])
@login_required
def add_questions(exam_id):
    if current_user.role not in ['admin', 'teacher']:
        return redirect(url_for('dashboard.index'))
    exam = Exam.query.get_or_404(exam_id)
    if request.method == 'POST':
        question = Question(
            exam_id=exam_id,
            text=request.form.get('text'),
            option_a=request.form.get('option_a'),
            option_b=request.form.get('option_b'),
            option_c=request.form.get('option_c'),
            option_d=request.form.get('option_d'),
            correct_option=request.form.get('correct_option'),
            marks=request.form.get('marks')
        )
        db.session.add(question)
        db.session.commit()
        flash('Question added successfully!', 'success')
        return redirect(url_for('exam.add_questions', exam_id=exam_id))
    return render_template('exam/add_questions.html', exam=exam)

@exam_bp.route('/question/delete/<int:question_id>', methods=['POST'])
@login_required
def delete_question(question_id):
    if current_user.role not in ['admin', 'teacher']:
        flash('Unauthorized access', 'danger')
        return redirect(url_for('dashboard.index'))
    question = Question.query.get_or_404(question_id)
    exam = question.exam
    if current_user.role == 'teacher':
        if not exam.course or exam.course.teacher_id != current_user.id:
            flash('You can only delete questions from your own exams', 'danger')
            return redirect(url_for('exam.index'))
    db.session.delete(question)
    db.session.commit()
    flash('Question deleted successfully!', 'success')
    return redirect(url_for('exam.add_questions', exam_id=exam.id))

@exam_bp.route('/delete/<int:exam_id>', methods=['POST'])
@login_required
def delete_exam(exam_id):
    if current_user.role not in ['admin', 'teacher']:
        flash('Unauthorized access', 'danger')
        return redirect(url_for('dashboard.index'))
    exam = Exam.query.get_or_404(exam_id)
    if current_user.role == 'teacher' and (not exam.course or exam.course.teacher_id != current_user.id):
        flash('You can only delete your own exams', 'danger')
        return redirect(url_for('exam.index'))
    db.session.delete(exam)
    db.session.commit()
    flash('Exam deleted successfully!', 'success')
    return redirect(url_for('exam.index'))
```

### `modules/taking/__init__.py`
```python
from flask import Blueprint
taking_bp = Blueprint('taking', __name__)
from . import routes
```

### `modules/taking/routes.py`
```python
from flask import render_template, redirect, url_for, flash, request
from . import taking_bp
from models import Exam, Question, Result, db
from flask_login import login_required, current_user
from datetime import datetime

@taking_bp.route('/')
@login_required
def index():
    if current_user.role != 'student':
        flash('Only students can take exams', 'warning')
        return redirect(url_for('dashboard.index'))
    enrolled_courses = current_user.enrolled_courses
    available_exams = []
    for course in enrolled_courses:
        for exam in course.exams:
            existing_result = Result.query.filter_by(student_id=current_user.id, exam_id=exam.id).first()
            if not existing_result:
                available_exams.append(exam)
    return render_template('taking/index.html', exams=available_exams)

@taking_bp.route('/start/<int:exam_id>')
@login_required
def start_exam(exam_id):
    if current_user.role != 'student':
        return redirect(url_for('dashboard.index'))
    exam = Exam.query.get_or_404(exam_id)
    if exam.course not in current_user.enrolled_courses:
        flash('You are not enrolled in this course', 'danger')
        return redirect(url_for('taking.index'))
    existing_result = Result.query.filter_by(student_id=current_user.id, exam_id=exam.id).first()
    if existing_result:
        flash('You have already taken this exam', 'warning')
        return redirect(url_for('result.index'))
    return render_template('taking/exam.html', exam=exam)

@taking_bp.route('/submit/<int:exam_id>', methods=['POST'])
@login_required
def submit_exam(exam_id):
    if current_user.role != 'student':
        return redirect(url_for('dashboard.index'))
    exam = Exam.query.get_or_404(exam_id)
    questions = exam.questions.all()
    score = 0
    total_marks = 0
    for q in questions:
        selected_option = request.form.get(f'question_{q.id}')
        if selected_option == q.correct_option:
            score += q.marks
        total_marks += q.marks
    result = Result(
        student_id=current_user.id,
        exam_id=exam.id,
        score=score,
        total_marks=total_marks,
        date_taken=datetime.utcnow()
    )
    db.session.add(result)
    db.session.commit()
    flash(f'Exam submitted! You scored {score}/{total_marks}', 'success')
    return redirect(url_for('result.index'))
```

### `modules/result/__init__.py`
```python
from flask import Blueprint
result_bp = Blueprint('result', __name__)
from . import routes
```

### `modules/result/routes.py`
```python
from flask import render_template
from . import result_bp
from models import Result, Exam, Course
from flask_login import login_required, current_user

@result_bp.route('/')
@login_required
def index():
    if current_user.role == 'student':
        results = Result.query.filter_by(student_id=current_user.id).all()
    elif current_user.role == 'teacher':
        results = Result.query.join(Exam).join(Course).filter(Course.teacher_id == current_user.id).all()
    else:
        results = Result.query.all()
    return render_template('result/index.html', results=results)
```

### `modules/analytics/__init__.py`
```python
from flask import Blueprint
analytics_bp = Blueprint('analytics', __name__)
from . import routes
```

### `modules/analytics/routes.py`
```python
from flask import render_template, make_response
from . import analytics_bp
from models import Result, Exam, Course
from flask_login import login_required, current_user
import io
import csv

@analytics_bp.route('/')
@login_required
def index():
    if current_user.role == 'student':
        results = Result.query.filter_by(student_id=current_user.id).order_by(Result.date_taken).all()
        labels = [r.exam.title for r in results]
        data = [r.score for r in results]
        return render_template('analytics/student_index.html', labels=labels, data=data)
    else:
        exams = Exam.query.join(Course).filter(Course.teacher_id == current_user.id).all() \
            if current_user.role == 'teacher' else Exam.query.all()
        exam_data = []
        for exam in exams:
            results = exam.results
            avg_score = sum([r.score for r in results]) / len(results) if results else 0
            exam_data.append({'title': exam.title, 'avg_score': avg_score, 'id': exam.id})
        return render_template('analytics/teacher_index.html', exam_data=exam_data)

@analytics_bp.route('/export/<int:exam_id>')
@login_required
def export_csv(exam_id):
    if current_user.role not in ['admin', 'teacher']:
        return "Unauthorized", 403
    exam = Exam.query.get_or_404(exam_id)
    results = Result.query.filter_by(exam_id=exam_id).all()
    si = io.StringIO()
    cw = csv.writer(si)
    cw.writerow(['Student ID', 'Student Name', 'Score', 'Total Marks', 'Date Taken'])
    for r in results:
        cw.writerow([r.student.id, r.student.username, r.score, r.total_marks, r.date_taken])
    output = make_response(si.getvalue())
    output.headers["Content-Disposition"] = f"attachment; filename=exam_{exam_id}_results.csv"
    output.headers["Content-type"] = "text/csv"
    return output
```

### `modules/profile/__init__.py`
```python
from flask import Blueprint
profile_bp = Blueprint('profile', __name__)
from . import routes
```

### `modules/profile/routes.py`
```python
from flask import render_template, redirect, url_for, flash, request
from . import profile_bp
from models import User, db
from flask_login import login_required, current_user

@profile_bp.route('/')
@login_required
def index():
    return render_template('profile/index.html', user=current_user)

@profile_bp.route('/edit', methods=['GET', 'POST'])
@login_required
def edit():
    if request.method == 'POST':
        current_user.bio = request.form.get('bio')
        current_user.avatar_url = request.form.get('avatar_url')
        current_user.email = request.form.get('email')
        db.session.commit()
        flash('Profile updated successfully', 'success')
        return redirect(url_for('profile.index'))
    return render_template('profile/edit.html', user=current_user)

@profile_bp.route('/change_password', methods=['GET', 'POST'])
@login_required
def change_password():
    if request.method == 'POST':
        current_password = request.form.get('current_password')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')
        if not current_user.check_password(current_password):
            flash('Incorrect current password', 'danger')
        elif new_password != confirm_password:
            flash('New passwords do not match', 'danger')
        else:
            current_user.set_password(new_password)
            db.session.commit()
            flash('Password changed successfully', 'success')
            return redirect(url_for('profile.index'))
    return render_template('profile/change_password.html')
```

---

## TEMPLATES

**Important:** All templates live under `templates/` in root. They use Jinja2 with Bootstrap 5.3, FontAwesome 6.4, and Inter font. The custom CSS uses glassmorphism (`glass-card`), CSS variables, and `btn-premium`. Study the base template and generate each page to match its described purpose.

### `templates/base.html`
```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}Online Exam System{% endblock %}</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
    {% block styles %}{% endblock %}
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-custom">
        <div class="container">
            <a class="navbar-brand" href="{{ url_for('index') }}">
                <i class="fas fa-graduation-cap me-2"></i>ExamElite
            </a>
            <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
                <i class="fas fa-bars"></i>
            </button>
            <div class="collapse navbar-collapse" id="navbarNav">
                <ul class="navbar-nav ms-auto align-items-center">
                    {% if current_user.is_authenticated %}
                    <li class="nav-item"><a class="nav-link" href="{{ url_for('dashboard.index') }}">Dashboard</a></li>
                    <li class="nav-item ms-lg-3">
                        <a href="{{ url_for('auth.logout') }}" class="btn btn-sm btn-outline-danger px-3 rounded-pill">Logout</a>
                    </li>
                    {% else %}
                    <li class="nav-item"><a class="nav-link" href="{{ url_for('auth.login') }}">Login</a></li>
                    <li class="nav-item ms-lg-3">
                        <a href="{{ url_for('auth.register') }}" class="btn btn-sm btn-premium px-4">Get Started</a>
                    </li>
                    {% endif %}
                </ul>
            </div>
        </div>
    </nav>

    <div class="container">
        <div class="loader-wrapper" id="pageLoader">
            <div class="spinner-premium"></div>
            <p class="loading-text">Processing...</p>
        </div>

        <div class="toast-container position-fixed top-0 end-0 p-3" style="z-index: 1100">
            {% with messages = get_flashed_messages(with_categories=true) %}
            {% if messages %}
            {% for category, message in messages %}
            <div class="toast show glass-card border-0 mb-2 {{ 'bg-danger text-white' if category == 'danger' else 'bg-success text-white' if category == 'success' else '' }}" role="alert">
                <div class="d-flex">
                    <div class="toast-body">{{ message }}</div>
                    <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
                </div>
            </div>
            {% endfor %}
            {% endif %}
            {% endwith %}
        </div>

        {% block content %}{% endblock %}
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    <script>
        document.addEventListener('DOMContentLoaded', function () {
            var toastElList = [].slice.call(document.querySelectorAll('.toast'))
            var toastList = toastElList.map(function (toastEl) {
                return new bootstrap.Toast(toastEl, { autohide: true, delay: 5000 })
            });
            const forms = document.querySelectorAll('form');
            const loader = document.getElementById('pageLoader');
            forms.forEach(form => {
                form.addEventListener('submit', function () {
                    if (this.checkValidity()) { loader.style.display = 'flex'; }
                });
            });
        });
    </script>
    {% block scripts %}{% endblock %}
</body>
</html>
```

### `templates/index.html`
```html
{% extends 'base.html' %}
{% block title %}Welcome to ExamElite{% endblock %}
{% block content %}
<div class="section-full">
    <div class="row align-items-center">
        <div class="col-lg-6 text-center text-lg-start mb-5 mb-lg-0">
            <h1 class="display-3 fw-800 mb-4" style="line-height: 1.1;">
                Unlock Your <span style="background: linear-gradient(to right, var(--primary), var(--secondary)); -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent;">Potential</span>
            </h1>
            <p class="lead text-muted mb-5">The most advanced, intuitive, and beautiful online exam system for students and teachers.</p>
            <div class="d-flex flex-column flex-sm-row gap-3">
                <a href="{{ url_for('auth.register') }}" class="btn btn-premium px-5 py-3 fs-5">Get Started Free</a>
                <a href="{{ url_for('auth.login') }}" class="btn btn-outline-dark px-5 py-3 fs-5 rounded-pill">Sign In</a>
            </div>
        </div>
        <div class="col-lg-6">
            <div class="glass-card text-center py-5">
                <i class="fas fa-rocket fa-5x mb-4 text-primary opacity-50"></i>
                <h3>Ready to Learn?</h3>
                <p>Join thousands of students and excel in your exams.</p>
                <div class="responsive-grid text-center mt-4">
                    <div>
                        <h2 class="fw-bold mb-0">{{ exams_done }}</h2>
                        <small class="text-muted">Exams Done</small>
                    </div>
                    <div>
                        <h2 class="fw-bold mb-0">98%</h2>
                        <small class="text-muted">Satisfaction</small>
                    </div>
                </div>
            </div>
        </div>
    </div>
</div>
{% endblock %}
```

### Now generate the remaining templates:

For each template listed below, generate a **complete, functional, beautiful Jinja2 HTML file** that:
- Extends `base.html`
- Uses Bootstrap 5 grid and components
- Uses `glass-card`, `btn-premium`, `form-control-custom`, and other CSS classes from the style sheet
- Uses FontAwesome icons where appropriate
- Is fully functional with the correct form actions and Jinja2 template variables matching the route context

**Generate each of these:**

#### `templates/auth/login.html`
Form with fields: `username` (text), `password` (password), `role` (select: student/teacher/admin). POST to `auth.login`. Link to register page.

#### `templates/auth/register.html`
Form with fields: `username`, `email`, `password`, `role` (select: student/teacher). POST to `auth.register`. Link to login page.

#### `templates/dashboard/admin.html`
Show a table of all students with columns: Username, Email, Exams Taken, Avg Score. Data comes from `students` list of dicts. Include links to Manage Courses, Manage Exams, View Results, Analytics.

#### `templates/dashboard/teacher.html`
Show quick-action cards linking to: My Courses (`course.index`), Manage Exams (`exam.index`), View Results (`result.index`), Analytics (`analytics.index`), My Profile (`profile.index`).

#### `templates/dashboard/student.html`
Show quick-action cards linking to: My Courses (`course.index`), Take Exams (`taking.index`), My Results (`result.index`), My Analytics (`analytics.index`), My Profile (`profile.index`).

#### `templates/course/index.html`
List all courses. Each course shows name, description, teacher name. If student: show Enroll button (POST to `course.enroll`). If teacher/admin: show Edit and Delete buttons. Show Create Course button for teacher/admin.

#### `templates/course/create.html`
Form: `name` (text), `description` (textarea). POST to `course.create`.

#### `templates/course/edit.html`
Form pre-filled with `course.name` and `course.description`. POST to `course.edit` with `course.id`.

#### `templates/course/view.html`
Show course details: name, description, teacher. List enrolled students. List exams in the course with links.

#### `templates/exam/index.html`
Table of all exams with columns: Title, Course, Duration, Questions Count, Date Created. Buttons: Add Questions, Delete. Show Create Exam button.

#### `templates/exam/create.html`
Form: `title` (text), `course_id` (select from `courses` list), `duration` (number, minutes). POST to `exam.create`.

#### `templates/exam/add_questions.html`
Show exam title at top. Show existing questions list with delete button for each. Below, show form to add a new question: `text` (textarea), `option_a/b/c/d` (text inputs), `correct_option` (select A/B/C/D), `marks` (number). POST to `exam.add_questions`.

#### `templates/taking/index.html`
List `exams` available to take. Each card shows exam title, course name, duration. Button: Start Exam (link to `taking.start_exam`).

#### `templates/taking/exam.html`
Show exam title and a countdown timer (uses `exam.duration_minutes`). Show all questions with radio button options A/B/C/D. Submit form POSTs to `taking.submit_exam`. Include JavaScript countdown timer that auto-submits on expiry. Show progress bar. Show question numbers.

#### `templates/result/index.html`
Table of results. Columns: Exam Title, Course, Score, Total Marks, Percentage, Date Taken. Color-code percentage (green ≥70%, yellow 50-69%, red <50%).

#### `templates/analytics/student_index.html`
Show a Chart.js line chart of student's scores over time. `labels` = exam titles list, `data` = scores list. Use CDN Chart.js. Show summary stats (total exams taken, avg score).

#### `templates/analytics/teacher_index.html`
Show a Chart.js bar chart of average scores per exam. `exam_data` is a list of dicts with `title`, `avg_score`, `id`. Include export CSV button linking to `analytics.export_csv` for each exam.

#### `templates/profile/index.html`
Show user info: username, email, role, bio, avatar (if `avatar_url` set, show `<img>`). Links to Edit Profile and Change Password.

#### `templates/profile/edit.html`
Form pre-filled: `email`, `bio`, `avatar_url`. POST to `profile.edit`.

#### `templates/profile/change_password.html`
Form: `current_password`, `new_password`, `confirm_password`. POST to `profile.change_password`.

---

## CSS — `static/css/style.css` (also copy to `static/style.css`)

```css
:root {
    --primary-h: 220;
    --primary-s: 90%;
    --primary-l: 60%;
    --primary: hsl(var(--primary-h), var(--primary-s), var(--primary-l));
    --primary-dark: hsl(var(--primary-h), var(--primary-s), 45%);
    --secondary: hsl(280, 80%, 65%);
    --accent: hsl(150, 80%, 50%);
    --dark: hsl(220, 30%, 15%);
    --light: hsl(220, 30%, 98%);
    --glass: rgba(255, 255, 255, 0.7);
    --glass-border: rgba(255, 255, 255, 0.3);
    --shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.15);
    --transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

* { margin: 0; padding: 0; box-sizing: border-box; }

body {
    font-family: 'Inter', system-ui, -apple-system, sans-serif;
    background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    background-attachment: fixed;
    color: var(--dark);
    min-height: 100vh;
    line-height: 1.6;
}

.glass-card {
    background: var(--glass);
    backdrop-filter: blur(8px);
    -webkit-backdrop-filter: blur(8px);
    border: 1px solid var(--glass-border);
    border-radius: 16px;
    box-shadow: var(--shadow);
    padding: 2rem;
    transition: var(--transition);
}

.glass-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 12px 40px 0 rgba(31, 38, 135, 0.2);
}

.section-full {
    min-height: calc(100vh - 70px);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 2rem 1rem;
}

.responsive-grid {
    display: grid;
    gap: 2rem;
    width: 100%;
}

@media (min-width: 992px) { .responsive-grid { grid-template-columns: repeat(4, 1fr); } }
@media (min-width: 768px) and (max-width: 991px) { .responsive-grid { grid-template-columns: repeat(2, 1fr); } }
@media (max-width: 767px) { .responsive-grid { grid-template-columns: 1fr; } }

.navbar-custom {
    background: rgba(255, 255, 255, 0.8) !important;
    backdrop-filter: blur(10px);
    position: sticky;
    top: 0;
    z-index: 1000;
    border-bottom: 1px solid var(--glass-border);
}

.navbar-brand {
    font-weight: 800;
    background: linear-gradient(to right, var(--primary), var(--secondary));
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
    font-size: 1.5rem;
}

.btn-premium {
    background: linear-gradient(135deg, var(--primary) 0%, var(--primary-dark) 100%);
    color: white;
    border: none;
    padding: 0.8rem 1.6rem;
    border-radius: 10px;
    font-weight: 600;
    transition: var(--transition);
    cursor: pointer;
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
}

.btn-premium:hover {
    transform: scale(1.05);
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.15);
    filter: brightness(1.1);
    color: white;
}

.timer-badge {
    position: fixed;
    top: 85px;
    right: 20px;
    padding: 10px 20px;
    border-radius: 50px;
    background: var(--dark);
    color: white;
    font-weight: bold;
    z-index: 999;
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
}

.progress-container {
    height: 8px;
    background: rgba(0, 0, 0, 0.05);
    border-radius: 4px;
    overflow: hidden;
    margin-bottom: 2rem;
}

.progress-bar-fill {
    height: 100%;
    background: linear-gradient(to right, var(--primary), var(--accent));
    width: 0%;
    transition: width 0.5s ease;
}

.form-control-custom {
    background: rgba(255, 255, 255, 0.5);
    border: 1px solid var(--glass-border);
    border-radius: 10px;
    padding: 0.8rem;
    transition: var(--transition);
    width: 100%;
}

.form-control-custom:focus {
    background: white;
    border-color: var(--primary);
    box-shadow: 0 0 0 4px rgba(66, 135, 245, 0.1);
    outline: none;
}

.loader-wrapper {
    display: none;
    position: fixed;
    top: 0; left: 0;
    width: 100%; height: 100%;
    background: rgba(255, 255, 255, 0.8);
    backdrop-filter: blur(5px);
    z-index: 2000;
    align-items: center;
    justify-content: center;
    flex-direction: column;
}

.spinner-premium {
    width: 50px; height: 50px;
    border: 5px solid rgba(66, 135, 245, 0.1);
    border-top: 5px solid var(--primary);
    border-radius: 50%;
    animation: spin 1s linear infinite;
}

@keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }

.loading-text { margin-top: 1rem; font-weight: 600; color: var(--primary); }

.form-control-custom:invalid:not(:placeholder-shown) { border-color: #ff4757; }
.form-control-custom:valid:not(:placeholder-shown) { border-color: var(--accent); }

.rounded-10 { border-radius: 10px !important; }

.text-truncate-2 {
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
}
```

---

## FINAL CHECKLIST BEFORE OUTPUTTING

- [ ] Every Python file has correct imports
- [ ] All blueprint names match url_for() calls in templates
- [ ] All templates in `templates/` root with sub-folders (no templates inside modules)
- [ ] CSS in `static/css/style.css` AND `static/style.css`
- [ ] `Procfile` says `web: gunicorn app:app`
- [ ] `render.yaml` has correct start command
- [ ] No hardcoded secrets
- [ ] `app.db` is NOT included (add to .gitignore)
- [ ] No `__pycache__` directories

Also create a `.gitignore`:
```
__pycache__/
*.pyc
*.pyo
app.db
instance/
.env
venv/
.venv/
*.egg-info/
dist/
build/
```

Output every single file completely with no truncation.
