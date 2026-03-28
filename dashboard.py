from flask import Blueprint, render_template
from models import User
from flask_login import login_required, current_user

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
@login_required
def index():
    if current_user.role == 'admin':
        students = db.session.query(User).filter_by(role='student').all()
        student_data = []
        for student in students:
            results = student.results
            exams_taken = len(results)
            avg_score = round(sum(r.score for r in results) / exams_taken, 1) if exams_taken > 0 else 0
            student_data.append({
                'username': student.username,
                'email': student.email,
                'exams_taken': exams_taken,
                'avg_score': avg_score
            })
        
        # Aggregate Stats
        total_students = len(students)
        total_teachers = db.session.query(User).filter_by(role='teacher').count()
        total_courses = db.session.query(Course).count()
        total_exams = db.session.query(Exam).count()

        return render_template('admin_dashboard.html', students=student_data, 
                               total_students=total_students, total_teachers=total_teachers,
                               total_courses=total_courses, total_exams=total_exams)
    elif current_user.role == 'teacher':
        return render_template('teacher_dashboard.html')
    else:
        return render_template('student_dashboard.html')
