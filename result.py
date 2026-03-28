from flask import Blueprint, render_template
from models import Result, Exam, Course
from flask_login import login_required, current_user

result_bp = Blueprint('result', __name__)

@result_bp.route('/')
@login_required
def index():
    if current_user.role == 'student':
        results = db.session.query(Result).filter_by(student_id=current_user.id).all()
    elif current_user.role == 'teacher':
        results = db.session.query(Result).join(Exam).join(Course).filter(Course.teacher_id == current_user.id).all()
    else:
        results = db.session.query(Result).all()
    return render_template('result_index.html', results=results)
