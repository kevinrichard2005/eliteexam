from flask import Blueprint, render_template, redirect, url_for, flash, request
from models import Exam, Question, Course, db
from flask_login import login_required, current_user

exam_bp = Blueprint('exam', __name__)

@exam_bp.route('/')
@login_required
def index():
    if current_user.role == 'student':
        flash('Students cannot access Exam Management', 'danger')
        return redirect(url_for('dashboard.index'))
    exams = db.session.query(Exam).all()
    return render_template('exam_index.html', exams=exams)

@exam_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    if current_user.role not in ['admin', 'teacher']:
        return redirect(url_for('dashboard.index'))
    courses = db.session.query(Course).all() if current_user.role == 'admin' else db.session.query(Course).filter_by(teacher_id=current_user.id).all()
    if request.method == 'POST':
        title = request.form.get('title')
        course_id = request.form.get('course_id')
        duration = request.form.get('duration')
        new_exam = Exam(title=title, course_id=course_id, duration_minutes=duration)
        db.session.add(new_exam)
        db.session.commit()
        flash('Exam created! Now add questions.', 'success')
        return redirect(url_for('exam.add_questions', exam_id=new_exam.id))
    return render_template('exam_create.html', courses=courses)

@exam_bp.route('/<int:exam_id>/add_questions', methods=['GET', 'POST'])
@login_required
def add_questions(exam_id):
    if current_user.role not in ['admin', 'teacher']:
        return redirect(url_for('dashboard.index'))
    exam = db.get_or_404(Exam, exam_id)
    if request.method == 'POST':
        question = Question(
            exam_id=exam_id,
            text=request.form.get('text'),
            option_a=request.form.get('option_a'),
            option_b=request.form.get('option_b'),
            option_c=request.form.get('option_c'),
            option_d=request.form.get('option_d'),
            correct_option=request.form.get('correct_option'),
            marks=int(request.form.get('marks', 1))
        )
        db.session.add(question)
        db.session.commit()
        flash('Question added successfully!', 'success')
        return redirect(url_for('exam.add_questions', exam_id=exam_id))
    return render_template('add_questions.html', exam=exam)

@exam_bp.route('/question/delete/<int:question_id>', methods=['POST'])
@login_required
def delete_question(question_id):
    if current_user.role not in ['admin', 'teacher']:
        flash('Unauthorized access', 'danger')
        return redirect(url_for('dashboard.index'))
    question = db.get_or_404(Question, question_id)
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
    exam = db.get_or_404(Exam, exam_id)
    if current_user.role == 'teacher' and (not exam.course or exam.course.teacher_id != current_user.id):
        flash('You can only delete your own exams', 'danger')
        return redirect(url_for('exam.index'))
    db.session.delete(exam)
    db.session.commit()
    flash('Exam deleted successfully!', 'success')
    return redirect(url_for('exam.index'))
