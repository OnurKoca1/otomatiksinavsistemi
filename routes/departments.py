from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db, Department, Faculty
from forms import DepartmentForm, FacultyForm
from utils.decorators import admin_required

departments_bp = Blueprint('departments', __name__)

# Fakülte Yönetimi
@departments_bp.route('/faculties')
@login_required
@admin_required
def list_faculties():
    """Fakülte listesi"""
    faculties = Faculty.query.order_by(Faculty.name).all()
    return render_template('departments/faculties_list.html', faculties=faculties)

@departments_bp.route('/faculties/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_faculty():
    """Yeni fakülte ekleme"""
    form = FacultyForm()
    
    if form.validate_on_submit():
        # Fakülte kodu kontrolü
        if Faculty.query.filter_by(code=form.code.data).first():
            flash('Bu fakülte kodu zaten kullanılıyor.', 'danger')
            return render_template('departments/faculty_form.html', form=form, title='Yeni Fakülte Ekle')
        
        faculty = Faculty(
            name=form.name.data,
            code=form.code.data
        )
        
        db.session.add(faculty)
        db.session.commit()
        flash('Fakülte başarıyla eklendi.', 'success')
        return redirect(url_for('departments.list_faculties'))
    
    return render_template('departments/faculty_form.html', form=form, title='Yeni Fakülte Ekle')

@departments_bp.route('/faculties/<int:faculty_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_faculty(faculty_id):
    """Fakülte düzenleme"""
    faculty = Faculty.query.get_or_404(faculty_id)
    form = FacultyForm(obj=faculty)
    
    if form.validate_on_submit():
        # Fakülte kodu kontrolü (kendisi hariç)
        existing = Faculty.query.filter_by(code=form.code.data).first()
        if existing and existing.id != faculty_id:
            flash('Bu fakülte kodu zaten kullanılıyor.', 'danger')
            return render_template('departments/faculty_form.html', form=form, title='Fakülte Düzenle', faculty=faculty)
        
        faculty.name = form.name.data
        faculty.code = form.code.data
        
        db.session.commit()
        flash('Fakülte başarıyla güncellendi.', 'success')
        return redirect(url_for('departments.list_faculties'))
    
    return render_template('departments/faculty_form.html', form=form, title='Fakülte Düzenle', faculty=faculty)

@departments_bp.route('/faculties/<int:faculty_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_faculty(faculty_id):
    """Fakülte silme"""
    faculty = Faculty.query.get_or_404(faculty_id)
    
    # Eğer fakültede bölüm varsa silme
    if faculty.departments.count() > 0:
        flash('Bu fakültede bölümler var. Önce bölümleri silin.', 'danger')
        return redirect(url_for('departments.list_faculties'))
    
    db.session.delete(faculty)
    db.session.commit()
    flash('Fakülte başarıyla silindi.', 'success')
    return redirect(url_for('departments.list_faculties'))

# Bölüm Yönetimi
@departments_bp.route('/')
@login_required
@admin_required
def list_departments():
    """Bölüm listesi"""
    departments = Department.query.join(Faculty).order_by(Faculty.name, Department.name).all()
    return render_template('departments/list.html', departments=departments)

@departments_bp.route('/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_department():
    """Yeni bölüm ekleme"""
    form = DepartmentForm()
    form.faculty_id.choices = [(0, 'Seçiniz...')] + [
        (f.id, f.name) for f in Faculty.query.order_by(Faculty.name).all()
    ]
    
    if form.validate_on_submit():
        # Bölüm kodu kontrolü
        if Department.query.filter_by(code=form.code.data).first():
            flash('Bu bölüm kodu zaten kullanılıyor.', 'danger')
            return render_template('departments/form.html', form=form, title='Yeni Bölüm Ekle')
        
        department = Department(
            name=form.name.data,
            code=form.code.data,
            faculty_id=form.faculty_id.data
        )
        
        db.session.add(department)
        db.session.commit()
        flash('Bölüm başarıyla eklendi.', 'success')
        return redirect(url_for('departments.list_departments'))
    
    return render_template('departments/form.html', form=form, title='Yeni Bölüm Ekle')

@departments_bp.route('/<int:department_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_department(department_id):
    """Bölüm düzenleme"""
    department = Department.query.get_or_404(department_id)
    form = DepartmentForm(obj=department)
    form.faculty_id.choices = [(0, 'Seçiniz...')] + [
        (f.id, f.name) for f in Faculty.query.order_by(Faculty.name).all()
    ]
    
    if form.validate_on_submit():
        # Bölüm kodu kontrolü (kendisi hariç)
        existing = Department.query.filter_by(code=form.code.data).first()
        if existing and existing.id != department_id:
            flash('Bu bölüm kodu zaten kullanılıyor.', 'danger')
            return render_template('departments/form.html', form=form, title='Bölüm Düzenle', department=department)
        
        department.name = form.name.data
        department.code = form.code.data
        department.faculty_id = form.faculty_id.data
        
        db.session.commit()
        flash('Bölüm başarıyla güncellendi.', 'success')
        return redirect(url_for('departments.list_departments'))
    
    return render_template('departments/form.html', form=form, title='Bölüm Düzenle', department=department)

@departments_bp.route('/<int:department_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_department(department_id):
    """Bölüm silme"""
    department = Department.query.get_or_404(department_id)
    
    # Eğer bölümde ders varsa silme (many-to-many ilişki üzerinden)
    if department.department_courses.count() > 0:
        flash('Bu bölümde dersler var. Önce dersleri silin.', 'danger')
        return redirect(url_for('departments.list_departments'))
    
    # Eğer bölümde öğretim üyesi varsa silme
    if department.instructors.count() > 0:
        flash('Bu bölümde öğretim üyeleri var. Önce öğretim üyelerini silin.', 'danger')
        return redirect(url_for('departments.list_departments'))
    
    db.session.delete(department)
    db.session.commit()
    flash('Bölüm başarıyla silindi.', 'success')
    return redirect(url_for('departments.list_departments'))

