from flask import Blueprint, render_template, make_response
from models import Result, Exam, Course
from flask_login import login_required, current_user
import io
import csv

analytics_bp = Blueprint('analytics', __name__)

@analytics_bp.route('/')
@login_required
def index():
    if current_user.role == 'student':
        results = db.session.query(Result).filter_by(student_id=current_user.id).order_by(Result.date_taken).all()
        labels = [r.exam.title for r in results]
        data = [r.score for r in results]
        return render_template('student_analytics.html', labels=labels, data=data)
    else:
        exams = db.session.query(Exam).join(Course).filter(Course.teacher_id == current_user.id).all() \
            if current_user.role == 'teacher' else db.session.query(Exam).all()
        exam_data = []
        for exam in exams:
            results = exam.results
            avg_score = sum([r.score for r in results]) / len(results) if results else 0
            exam_data.append({'title': exam.title, 'avg_score': avg_score, 'id': exam.id})
        return render_template('teacher_analytics.html', exam_data=exam_data)

@analytics_bp.route('/export/<int:exam_id>')
@login_required
def export_csv(exam_id):
    if current_user.role not in ['admin', 'teacher']:
        return "Unauthorized", 403
    exam = db.get_or_404(Exam, exam_id)
    results = db.session.query(Result).filter_by(exam_id=exam_id).all()
    si = io.StringIO()
    cw = csv.writer(si)
    cw.writerow(['Student ID', 'Student Name', 'Score', 'Total Marks', 'Date Taken'])
    for r in results:
        cw.writerow([r.student.id, r.student.username, r.score, r.total_marks, r.date_taken])
    output = make_response(si.getvalue())
    output.headers["Content-Disposition"] = f"attachment; filename=exam_{exam_id}_results.csv"
    output.headers["Content-type"] = "text/csv"
    return output
