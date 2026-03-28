from flask import Blueprint, render_template, redirect, url_for, flash, request
from models import Course, User, db
from flask_login import login_required, current_user

course_bp = Blueprint('course', __name__)

@course_bp.route('/')
@login_required
def index():
    courses = db.session.query(Course).all()
    return render_template('course_index.html', courses=courses)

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
    return render_template('course_create.html')

@course_bp.route('/enroll/<int:course_id>')
@login_required
def enroll(course_id):
    if current_user.role != 'student':
        flash('Only students can enroll', 'warning')
        return redirect(url_for('course.index'))
    course = db.get_or_404(Course, course_id)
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
    course = db.get_or_404(Course, course_id)
    if current_user.role == 'teacher' and course.teacher_id != current_user.id:
        flash('You can only manage your own courses', 'danger')
        return redirect(url_for('course.index'))
    if request.method == 'POST':
        course.name = request.form.get('name')
        course.description = request.form.get('description')
        db.session.commit()
        flash('Course updated successfully!', 'success')
        return redirect(url_for('course.index'))
    return render_template('course_edit.html', course=course)

@course_bp.route('/delete/<int:course_id>', methods=['POST'])
@login_required
def delete(course_id):
    if current_user.role not in ['admin', 'teacher']:
        flash('Unauthorized access', 'danger')
        return redirect(url_for('dashboard.index'))
    course = db.get_or_404(Course, course_id)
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
    course = db.get_or_404(Course, course_id)
    return render_template('course_view.html', course=course)
