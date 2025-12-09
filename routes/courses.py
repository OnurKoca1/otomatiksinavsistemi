from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models import db, Course, Department, Instructor, Faculty
from forms import CourseForm
from utils.decorators import admin_required, department_officer_required

courses_bp = Blueprint('courses', __name__)

@courses_bp.route('/')
@login_required
def list_courses():
    """Ders listesi"""
    if current_user.is_admin():
        # Admin tüm dersleri görebilir
        courses = Course.query.order_by(Course.code).all()
    elif current_user.is_department_officer() and current_user.department_id:
        # Bölüm yetkilisi sadece kendi bölümünün derslerini görebilir
        courses = Course.query.join(Course.departments).filter(
            Department.id == current_user.department_id
        ).order_by(Course.code).all()
    elif current_user.is_instructor():
        # Hoca sadece kendi derslerini görebilir
        instructor = Instructor.query.filter_by(user_id=current_user.id).first()
        if instructor:
            courses = Course.query.filter_by(instructor_id=instructor.id).order_by(Course.code).all()
        else:
            courses = []
    else:
        courses = []
    
    return render_template('courses/list.html', courses=courses)

@courses_bp.route('/add', methods=['GET', 'POST'])
@login_required
@department_officer_required
def add_course():
    """Yeni ders ekleme"""
    form = CourseForm()
    
    # Öğretim üyesi seçeneklerini doldur
    if current_user.is_admin():
        form.instructor_id.choices = [(0, 'Seçiniz...')] + [
            (inst.id, f"{inst.user.full_name if inst.user else 'N/A'} - {inst.department.name}")
            for inst in Instructor.query.join(Department).all()
        ]
        all_departments = Department.query.join(Faculty).order_by(Faculty.name, Department.name).all()
    elif current_user.is_department_officer() and current_user.department_id:
        form.instructor_id.choices = [(0, 'Seçiniz...')] + [
            (inst.id, f"{inst.user.full_name if inst.user else 'N/A'}")
            for inst in Instructor.query.filter_by(department_id=current_user.department_id).all()
        ]
        all_departments = [Department.query.get(current_user.department_id)]
    
    if form.validate_on_submit():
        # Ders kodu kontrolü
        if Course.query.filter_by(code=form.code.data).first():
            flash('Bu ders kodu zaten kullanılıyor.', 'danger')
            return render_template('courses/form.html', form=form, title='Yeni Ders Ekle', all_departments=all_departments)
        
        # Bölüm seçimi kontrolü
        selected_dept_ids = request.form.getlist('department_ids')
        if not selected_dept_ids:
            flash('En az bir bölüm seçmelisiniz.', 'danger')
            return render_template('courses/form.html', form=form, title='Yeni Ders Ekle', all_departments=all_departments)
        
        # Sınıf seviyesi kontrolü
        selected_grade_levels = request.form.getlist('grade_levels')
        if not selected_grade_levels:
            flash('En az bir sınıf seviyesi seçmelisiniz.', 'danger')
            return render_template('courses/form.html', form=form, title='Yeni Ders Ekle', all_departments=all_departments)
        
        grade_levels_int = [int(level) for level in selected_grade_levels]
        
        course = Course(
            code=form.code.data,
            name=form.name.data,
            instructor_id=form.instructor_id.data,
            student_count=form.student_count.data,
            exam_duration=form.exam_duration.data,
            exam_type=form.exam_type.data,
            grade_levels=grade_levels_int,
            has_exam=form.has_exam.data,
            department_id=int(selected_dept_ids[0]) if selected_dept_ids else None  # İlk bölümü referans olarak tut
        )
        
        # Seçili bölümleri ekle
        for dept_id in selected_dept_ids:
            dept = Department.query.get(int(dept_id))
            if dept:
                course.departments.append(dept)
        
        db.session.add(course)
        db.session.commit()
        flash('Ders başarıyla eklendi.', 'success')
        return redirect(url_for('courses.list_courses'))
    
    return render_template('courses/form.html', form=form, title='Yeni Ders Ekle', all_departments=all_departments)

@courses_bp.route('/<int:course_id>/edit', methods=['GET', 'POST'])
@login_required
@department_officer_required
def edit_course(course_id):
    """Ders düzenleme"""
    course = Course.query.get_or_404(course_id)
    
    # Yetki kontrolü
    if current_user.is_department_officer():
        # Bölüm yetkilisi sadece kendi bölümünün derslerini düzenleyebilir
        has_permission = any(d.id == current_user.department_id for d in course.departments)
        if not has_permission:
            flash('Bu dersi düzenleme yetkiniz yok.', 'danger')
            return redirect(url_for('courses.list_courses'))
    
    form = CourseForm(obj=course)
    
    # Öğretim üyesi seçeneklerini doldur
    if current_user.is_admin():
        form.instructor_id.choices = [(0, 'Seçiniz...')] + [
            (inst.id, f"{inst.user.full_name if inst.user else 'N/A'} - {inst.department.name}")
            for inst in Instructor.query.join(Department).all()
        ]
        all_departments = Department.query.join(Faculty).order_by(Faculty.name, Department.name).all()
    elif current_user.is_department_officer() and current_user.department_id:
        form.instructor_id.choices = [(0, 'Seçiniz...')] + [
            (inst.id, f"{inst.user.full_name if inst.user else 'N/A'}")
            for inst in Instructor.query.filter_by(department_id=current_user.department_id).all()
        ]
        all_departments = [Department.query.get(current_user.department_id)]
    
    if form.validate_on_submit():
        # Ders kodu kontrolü (kendisi hariç)
        existing = Course.query.filter_by(code=form.code.data).first()
        if existing and existing.id != course_id:
            flash('Bu ders kodu zaten kullanılıyor.', 'danger')
            return render_template('courses/form.html', form=form, title='Ders Düzenle', course=course, all_departments=all_departments)
        
        # Bölüm seçimi kontrolü
        selected_dept_ids = request.form.getlist('department_ids')
        if not selected_dept_ids:
            flash('En az bir bölüm seçmelisiniz.', 'danger')
            return render_template('courses/form.html', form=form, title='Ders Düzenle', course=course, all_departments=all_departments)
        
        # Sınıf seviyesi kontrolü
        selected_grade_levels = request.form.getlist('grade_levels')
        if not selected_grade_levels:
            flash('En az bir sınıf seviyesi seçmelisiniz.', 'danger')
            return render_template('courses/form.html', form=form, title='Ders Düzenle', course=course, all_departments=all_departments)
        
        grade_levels_int = [int(level) for level in selected_grade_levels]
        
        course.code = form.code.data
        course.name = form.name.data
        course.instructor_id = form.instructor_id.data
        course.student_count = form.student_count.data
        course.exam_duration = form.exam_duration.data
        course.exam_type = form.exam_type.data
        course.grade_levels = grade_levels_int
        course.has_exam = form.has_exam.data
        course.department_id = int(selected_dept_ids[0]) if selected_dept_ids else None
        
        # Bölüm seçimini güncelle
        course.departments = []
        for dept_id in selected_dept_ids:
            dept = Department.query.get(int(dept_id))
            if dept:
                course.departments.append(dept)
        
        db.session.commit()
        flash('Ders başarıyla güncellendi.', 'success')
        return redirect(url_for('courses.list_courses'))
    
    return render_template('courses/form.html', form=form, title='Ders Düzenle', course=course, all_departments=all_departments)

@courses_bp.route('/<int:course_id>/delete', methods=['POST'])
@login_required
@department_officer_required
def delete_course(course_id):
    """Ders silme"""
    course = Course.query.get_or_404(course_id)
    
    # Yetki kontrolü
    if current_user.is_department_officer():
        # Bölüm yetkilisi sadece kendi bölümünün derslerini silebilir
        has_permission = any(d.id == current_user.department_id for d in course.departments)
        if not has_permission:
            flash('Bu dersi silme yetkiniz yok.', 'danger')
            return redirect(url_for('courses.list_courses'))
    
    db.session.delete(course)
    db.session.commit()
    flash('Ders başarıyla silindi.', 'success')
    return redirect(url_for('courses.list_courses'))

@courses_bp.route('/api/instructors/<int:department_id>')
@login_required
def get_instructors_by_department(department_id):
    """AJAX: Bölüme göre öğretim üyelerini getir"""
    instructors = Instructor.query.filter_by(department_id=department_id).all()
    return jsonify([{
        'id': inst.id,
        'name': inst.user.full_name if inst.user else 'N/A',
        'title': inst.title or ''
    } for inst in instructors])





