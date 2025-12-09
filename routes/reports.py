from flask import Blueprint, render_template, request, make_response
from flask_login import login_required, current_user
from models import ExamSchedule, Course, Department, Faculty, Classroom
from utils.decorators import admin_required, department_officer_required
from utils.export import export_to_pdf, export_to_excel
from datetime import datetime

reports_bp = Blueprint('reports', __name__)

@reports_bp.route('/')
@login_required
def index():
    """Raporlar ana sayfası"""
    departments = Department.query.join(Faculty).order_by(Faculty.name, Department.name).all()
    return render_template('reports/index.html', departments=departments)

@reports_bp.route('/export/pdf')
@login_required
def export_pdf():
    """PDF olarak dışa aktar"""
    department_id = request.args.get('department_id', type=int)
    date_from = request.args.get('date_from')
    date_to = request.args.get('date_to')
    
    query = ExamSchedule.query.filter_by(status='scheduled')
    
    if department_id:
        query = query.join(Course).filter(Course.department_id == department_id)
    
    if date_from:
        query = query.filter(ExamSchedule.exam_date >= datetime.strptime(date_from, '%Y-%m-%d').date())
    
    if date_to:
        query = query.filter(ExamSchedule.exam_date <= datetime.strptime(date_to, '%Y-%m-%d').date())
    
    # Bölüm yetkilisi sadece kendi bölümünü görebilir
    if current_user.is_department_officer() and current_user.department_id:
        query = query.join(Course).filter(Course.department_id == current_user.department_id)
    
    exams = query.order_by(ExamSchedule.exam_date, ExamSchedule.exam_time).all()
    
    pdf_data = export_to_pdf(exams)
    
    response = make_response(pdf_data)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'attachment; filename=exam_schedule_{datetime.now().strftime("%Y%m%d")}.pdf'
    
    return response

@reports_bp.route('/export/excel')
@login_required
def export_excel():
    """Excel olarak dışa aktar"""
    department_id = request.args.get('department_id', type=int)
    date_from = request.args.get('date_from')
    date_to = request.args.get('date_to')
    
    query = ExamSchedule.query.filter_by(status='scheduled')
    
    if department_id:
        query = query.join(Course).filter(Course.department_id == department_id)
    
    if date_from:
        query = query.filter(ExamSchedule.exam_date >= datetime.strptime(date_from, '%Y-%m-%d').date())
    
    if date_to:
        query = query.filter(ExamSchedule.exam_date <= datetime.strptime(date_to, '%Y-%m-%d').date())
    
    # Bölüm yetkilisi sadece kendi bölümünü görebilir
    if current_user.is_department_officer() and current_user.department_id:
        query = query.join(Course).filter(Course.department_id == current_user.department_id)
    
    exams = query.order_by(ExamSchedule.exam_date, ExamSchedule.exam_time).all()
    
    excel_data = export_to_excel(exams)
    
    response = make_response(excel_data)
    response.headers['Content-Type'] = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    response.headers['Content-Disposition'] = f'attachment; filename=exam_schedule_{datetime.now().strftime("%Y%m%d")}.xlsx'
    
    return response





