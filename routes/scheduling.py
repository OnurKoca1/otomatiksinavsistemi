"""
Sınav Planlama Modülü
CSP algoritması ile otomatik sınav programı oluşturma ve görüntüleme
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, make_response
from flask_login import login_required, current_user
from models import db, Course, Classroom, ExamSchedule, Department, Faculty
from utils.decorators import admin_required
from utils.scheduler import ExamScheduler
from utils.export import export_to_pdf, export_to_excel
from datetime import datetime, timedelta

scheduling_bp = Blueprint('scheduling', __name__)

@scheduling_bp.route('/')
@login_required
@admin_required
def index():
    """Planlama ana sayfası"""
    departments = Department.query.join(Faculty).order_by(Faculty.name, Department.name).all()
    return render_template('scheduling/index.html', departments=departments)

@scheduling_bp.route('/generate', methods=['POST'])
@login_required
@admin_required
def generate_schedule():
    """Otomatik sınav programı oluşturma - CSP algoritması kullanır"""
    try:
        # Parametreleri al
        start_date = datetime.strptime(request.form.get('start_date'), '%Y-%m-%d').date()
        end_date = datetime.strptime(request.form.get('end_date'), '%Y-%m-%d').date()
        department_ids = request.form.getlist('department_ids')
        excluded_days = [int(d) for d in request.form.getlist('excluded_days')]  # 0=Pazartesi, 6=Pazar
        
        # Mevcut kayıt kontrolü
        existing_count = ExamSchedule.query.filter(
            ExamSchedule.exam_date >= start_date,
            ExamSchedule.exam_date <= end_date,
            ExamSchedule.status == 'scheduled'
        ).count()
        
        if existing_count > 0:
            flash(f'⚠️ UYARI: Bu tarih aralığında {existing_count} mevcut sınav kaydı var! Lütfen önce mevcut programı temizleyin.', 'warning')
            return redirect(url_for('scheduling.index'))
        
        # Sınavı olan dersleri getir
        courses_query = Course.query.filter_by(has_exam=True)
        if department_ids:
            courses_query = courses_query.filter(Course.department_id.in_([int(d) for d in department_ids]))
        
        courses = courses_query.all()
        
        # Müsait derslikleri getir
        classrooms = Classroom.query.filter_by(is_available=True).all()
        
        if not courses:
            flash('Planlanacak ders bulunamadı.', 'warning')
            return redirect(url_for('scheduling.index'))
        
        if not classrooms:
            flash('Müsait derslik bulunamadı.', 'warning')
            return redirect(url_for('scheduling.index'))
        
        # Planlayıcıyı başlat
        scheduler = ExamScheduler(courses, classrooms, start_date, end_date, excluded_days=excluded_days)
        schedule_result = scheduler.generate_schedule()
        
        if schedule_result['success']:
            # Yeni planlamayı kaydet
            scheduled_count = 0
            for exam in schedule_result['schedule']:
                exam_schedule = ExamSchedule(
                    course_id=exam['course_id'],
                    exam_date=exam['date'],
                    exam_time=exam['time'],
                    end_time=exam['end_time'],
                    classroom_id=exam['classroom_id'],
                    status='scheduled'
                )
                db.session.add(exam_schedule)
                scheduled_count += 1
            
            db.session.commit()
            flash(f'✅ Başarıyla {scheduled_count} sınav planlandı. {schedule_result["unassigned"]} ders planlanamadı.', 'success')
        else:
            flash(f'Planlama başarısız: {schedule_result["message"]}', 'danger')
        
        return redirect(url_for('scheduling.view_schedule'))
    
    except Exception as e:
        flash(f'Planlama sırasında hata oluştu: {str(e)}', 'danger')
        return redirect(url_for('scheduling.index'))

@scheduling_bp.route('/view')
@login_required
def view_schedule():
    """Sınav programını görüntüle"""
    query = ExamSchedule.query.filter_by(status='scheduled')
    
    # Filtreleme
    department_id = request.args.get('department_id', type=int)
    date_from = request.args.get('date_from')
    date_to = request.args.get('date_to')
    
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
    
    departments = Department.query.join(Faculty).order_by(Faculty.name, Department.name).all()
    
    return render_template('scheduling/view.html', exams=exams, departments=departments)

@scheduling_bp.route('/clear', methods=['POST'])
@login_required
@admin_required
def clear_schedule():
    """Tüm planlanmış sınavları temizle"""
    ExamSchedule.query.filter_by(status='scheduled').delete()
    db.session.commit()
    flash('Tüm planlanmış sınavlar temizlendi.', 'success')
    return redirect(url_for('scheduling.view_schedule'))

@scheduling_bp.route('/<int:exam_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_exam(exam_id):
    """Tek bir sınavı sil"""
    exam = ExamSchedule.query.get_or_404(exam_id)
    db.session.delete(exam)
    db.session.commit()
    flash('Sınav başarıyla silindi.', 'success')
    return redirect(url_for('scheduling.view_schedule'))

@scheduling_bp.route('/export/pdf')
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

@scheduling_bp.route('/export/excel')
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





