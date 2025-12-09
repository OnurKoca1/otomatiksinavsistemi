from flask import Blueprint, render_template
from flask_login import login_required, current_user
from models import Course, Classroom, ExamSchedule, User, Department

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
@dashboard_bp.route('/index')
@login_required
def index():
    """Ana sayfa - Dashboard"""
    stats = {
        'total_courses': Course.query.count(),
        'total_classrooms': Classroom.query.filter_by(is_available=True).count(),
        'scheduled_exams': ExamSchedule.query.filter_by(status='scheduled').count(),
        'total_users': User.query.count()
    }
    
    # Kullanıcı rolüne göre istatistikleri filtrele
    if current_user.is_department_officer() or current_user.is_instructor():
        if current_user.department_id:
            stats['total_courses'] = Course.query.filter_by(department_id=current_user.department_id).count()
            stats['scheduled_exams'] = ExamSchedule.query.join(Course).filter(
                Course.department_id == current_user.department_id,
                ExamSchedule.status == 'scheduled'
            ).count()
    
    # Yaklaşan sınavlar
    from datetime import datetime, timedelta
    upcoming_exams = ExamSchedule.query.filter(
        ExamSchedule.exam_date >= datetime.now().date(),
        ExamSchedule.status == 'scheduled'
    ).order_by(ExamSchedule.exam_date, ExamSchedule.exam_time).limit(10).all()
    
    return render_template('dashboard/index.html', stats=stats, upcoming_exams=upcoming_exams)

