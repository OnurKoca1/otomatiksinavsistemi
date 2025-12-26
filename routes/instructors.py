from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db, User, Instructor, SpecialCondition, Department, Faculty
from forms import RegisterForm, SpecialConditionForm
from utils.decorators import admin_required, department_officer_required
from wtforms.validators import Optional, Length

instructors_bp = Blueprint('instructors', __name__)

@instructors_bp.route('/')
@login_required
def list_instructors():
    """Öğretim üyeleri ve bölüm yetkilileri listesi"""
    # Öğretim üyelerini getir
    instructor_query = Instructor.query
    
    # Bölüm yetkilisi sadece kendi bölümünü görebilir
    if current_user.is_department_officer() and current_user.department_id:
        instructor_query = instructor_query.filter_by(department_id=current_user.department_id)
    
    instructors = instructor_query.join(Department).join(Faculty).order_by(Department.name, Instructor.id).all()
    
    # Bölüm yetkililerini getir
    department_officer_query = User.query.filter_by(role='department_officer')
    
    # Bölüm yetkilisi sadece kendi bölümünü görebilir
    if current_user.is_department_officer() and current_user.department_id:
        department_officer_query = department_officer_query.filter_by(department_id=current_user.department_id)
    
    department_officers = department_officer_query.join(Department).join(Faculty).order_by(Department.name, User.id).all()
    
    # Birleştirilmiş liste oluştur
    all_users = []
    
    # Öğretim üyelerini ekle
    for instructor in instructors:
        all_users.append({
            'type': 'instructor',
            'user': instructor.user,
            'instructor': instructor,
            'employee_id': instructor.employee_id,
            'title': instructor.title,
            'department': instructor.department,
            'special_conditions': instructor.special_conditions
        })
    
    # Bölüm yetkililerini ekle
    for officer in department_officers:
        all_users.append({
            'type': 'department_officer',
            'user': officer,
            'instructor': None,
            'employee_id': None,
            'title': None,
            'department': officer.department,
            'special_conditions': None
        })
    
    # Bölüm ve ad soyada göre sırala
    all_users.sort(key=lambda x: (x['department'].name if x['department'] else '', x['user'].full_name if x['user'] else ''))
    
    return render_template('instructors/list.html', all_users=all_users)

@instructors_bp.route('/<int:instructor_id>/special-conditions', methods=['GET', 'POST'])
@login_required
@department_officer_required
def manage_special_conditions(instructor_id):
    """Özel durum yönetimi"""
    instructor = Instructor.query.get_or_404(instructor_id)
    
    # Yetki kontrolü
    if current_user.is_department_officer() and instructor.department_id != current_user.department_id:
        flash('Bu öğretim üyesi için özel durum giremezsiniz.', 'danger')
        return redirect(url_for('instructors.list_instructors'))
    
    # Mevcut özel durumu getir veya yeni oluştur
    special_condition = SpecialCondition.query.filter_by(instructor_id=instructor_id).first()
    
    form = SpecialConditionForm()
    
    if form.validate_on_submit():
        # Gün + Saat aralıklarını al ve birleştir
        slot_days = request.form.getlist('slot_day[]')
        slot_starts = request.form.getlist('slot_start[]')
        slot_ends = request.form.getlist('slot_end[]')
        
        unavailable_slots = []
        for day, start, end in zip(slot_days, slot_starts, slot_ends):
            if day and start and end:
                unavailable_slots.append({
                    'day': day,
                    'start': start,
                    'end': end
                })
        
        # Eğer hiç slot yoksa ve not da boşsa, özel durumu sil
        if not unavailable_slots and not form.notes.data:
            if special_condition:
                db.session.delete(special_condition)
                db.session.commit()
                flash('Özel durumlar temizlendi. Hoca tüm zamanlarda müsait.', 'success')
            else:
                flash('Değişiklik yapılmadı.', 'info')
            return redirect(url_for('instructors.list_instructors'))
        
        # Özel durum var, kaydet veya güncelle
        if special_condition:
            special_condition.unavailable_slots = unavailable_slots if unavailable_slots else None
            special_condition.notes = form.notes.data
        else:
            special_condition = SpecialCondition(
                instructor_id=instructor_id,
                unavailable_slots=unavailable_slots if unavailable_slots else None,
                notes=form.notes.data
            )
            db.session.add(special_condition)
        
        db.session.commit()
        
        if unavailable_slots:
            flash(f'Özel durumlar kaydedildi: {len(unavailable_slots)} zaman aralığı eklendi.', 'success')
        else:
            flash('Özel durumlar kaydedildi. Hoca tüm zamanlarda müsait.', 'success')
        
        return redirect(url_for('instructors.list_instructors'))
    
    # Form verilerini doldur
    if special_condition:
        form.notes.data = special_condition.notes
    
    return render_template('instructors/special_conditions.html', 
                         form=form, 
                         instructor=instructor,
                         special_condition=special_condition)

@instructors_bp.route('/add', methods=['GET', 'POST'])
@login_required
@department_officer_required
def add_instructor():
    """Yeni öğretim üyesi veya bölüm yetkilisi ekleme"""
    form = RegisterForm()
    
    # Bölüm seçeneklerini doldur
    if current_user.is_admin():
        form.department_id.choices = [(0, 'Seçiniz...')] + [
            (dept.id, f"{dept.faculty.name} - {dept.name}") 
            for dept in Department.query.join(Faculty).all()
        ]
        # Admin için rol seçimi: sadece instructor veya department_officer
        form.role.choices = [
            ('instructor', 'Öğretim Üyesi'),
            ('department_officer', 'Bölüm Yetkilisi')
        ]
    elif current_user.is_department_officer() and current_user.department_id:
        # Bölüm yetkilisi sadece kendi bölümünü seçebilir
        dept = Department.query.get(current_user.department_id)
        if dept:
            form.department_id.choices = [(dept.id, f"{dept.faculty.name} - {dept.name}")]
        else:
            form.department_id.choices = [(0, 'Bölüm bulunamadı')]
        # Bölüm yetkilisi sadece instructor ekleyebilir
        form.role.data = 'instructor'
    
    if form.validate_on_submit():
        # Kullanıcı adı ve email kontrolü
        if User.query.filter_by(username=form.username.data).first():
            flash('Bu kullanıcı adı zaten kullanılıyor.', 'danger')
            return render_template('instructors/form.html', form=form, title='Yeni Öğretim Üyesi Ekle')
        
        if User.query.filter_by(email=form.email.data).first():
            flash('Bu email adresi zaten kullanılıyor.', 'danger')
            return render_template('instructors/form.html', form=form, title='Yeni Öğretim Üyesi Ekle')
        
        # Rol kontrolü
        selected_role = form.role.data if current_user.is_admin() else 'instructor'
        
        # Personel numarası kontrolü (sadece instructor için zorunlu)
        if selected_role == 'instructor':
            if not form.employee_id.data or not form.employee_id.data.strip():
                flash('Personel numarası zorunludur.', 'danger')
                return render_template('instructors/form.html', form=form, title='Yeni Kullanıcı Ekle')
            
            if Instructor.query.filter_by(employee_id=form.employee_id.data).first():
                flash('Bu personel numarası zaten kullanılıyor.', 'danger')
                return render_template('instructors/form.html', form=form, title='Yeni Kullanıcı Ekle')
        
        # Bölüm kontrolü (bölüm yetkilisi sadece kendi bölümüne ekleyebilir)
        department_id = form.department_id.data if form.department_id.data else current_user.department_id
        if current_user.is_department_officer() and department_id != current_user.department_id:
            flash('Sadece kendi bölümünüze kullanıcı ekleyebilirsiniz.', 'danger')
            return render_template('instructors/form.html', form=form, title='Yeni Kullanıcı Ekle')
        
        # Bölüm yetkilisi rolü için bölüm zorunlu
        if selected_role == 'department_officer' and not department_id:
            flash('Bölüm yetkilisi için bölüm seçimi zorunludur.', 'danger')
            return render_template('instructors/form.html', form=form, title='Yeni Kullanıcı Ekle')
        
        # Yeni kullanıcı oluştur
        user = User(
            username=form.username.data,
            email=form.email.data,
            role=selected_role,
            full_name=form.full_name.data,
            department_id=department_id
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.flush()  # user.id'yi almak için
        
        # Eğer instructor ise Instructor kaydı da oluştur
        if selected_role == 'instructor':
            instructor = Instructor(
                user_id=user.id,
                employee_id=form.employee_id.data,
                title=form.title.data,
                department_id=department_id
            )
            db.session.add(instructor)
        
        db.session.commit()
        
        role_name = 'Öğretim üyesi' if selected_role == 'instructor' else 'Bölüm yetkilisi'
        flash(f'{role_name} başarıyla eklendi.', 'success')
        return redirect(url_for('instructors.list_instructors'))
    
    title = 'Yeni Kullanıcı Ekle' if current_user.is_admin() else 'Yeni Öğretim Üyesi Ekle'
    return render_template('instructors/form.html', form=form, title=title)

@instructors_bp.route('/<int:instructor_id>/edit', methods=['GET', 'POST'])
@login_required
@department_officer_required
def edit_instructor(instructor_id):
    """Öğretim üyesi düzenleme"""
    instructor = Instructor.query.get_or_404(instructor_id)
    user = instructor.user
    
    # Yetki kontrolü
    if current_user.is_department_officer() and instructor.department_id != current_user.department_id:
        flash('Bu öğretim üyesini düzenleyemezsiniz.', 'danger')
        return redirect(url_for('instructors.list_instructors'))
    
    form = RegisterForm(obj=user)
    
    # Düzenleme modunda şifre opsiyonel
    form.password.validators = [Optional(), Length(min=6)]
    
    # Bölüm seçeneklerini doldur
    if current_user.is_admin():
        form.department_id.choices = [(0, 'Seçiniz...')] + [
            (dept.id, f"{dept.faculty.name} - {dept.name}") 
            for dept in Department.query.join(Faculty).all()
        ]
        # Admin için rol seçimi: sadece instructor veya department_officer
        form.role.choices = [
            ('instructor', 'Öğretim Üyesi'),
            ('department_officer', 'Bölüm Yetkilisi')
        ]
    elif current_user.is_department_officer() and current_user.department_id:
        dept = Department.query.get(current_user.department_id)
        if dept:
            form.department_id.choices = [(dept.id, f"{dept.faculty.name} - {dept.name}")]
        else:
            form.department_id.choices = [(0, 'Bölüm bulunamadı')]
        form.role.data = 'instructor'
    
    # Mevcut değerleri doldur
    form.role.data = user.role
    form.department_id.data = user.department_id
    form.employee_id.data = instructor.employee_id
    form.title.data = instructor.title
    
    if form.validate_on_submit():
        # Kullanıcı adı kontrolü (kendisi hariç)
        existing_user = User.query.filter_by(username=form.username.data).first()
        if existing_user and existing_user.id != user.id:
            flash('Bu kullanıcı adı zaten kullanılıyor.', 'danger')
            return render_template('instructors/form.html', form=form, title='Öğretim Üyesi Düzenle', instructor=instructor)
        
        # Email kontrolü (kendisi hariç)
        existing_email = User.query.filter_by(email=form.email.data).first()
        if existing_email and existing_email.id != user.id:
            flash('Bu email adresi zaten kullanılıyor.', 'danger')
            return render_template('instructors/form.html', form=form, title='Öğretim Üyesi Düzenle', instructor=instructor)
        
        # Rol kontrolü
        selected_role = form.role.data if current_user.is_admin() else 'instructor'
        
        # Personel numarası kontrolü (sadece instructor için zorunlu)
        if selected_role == 'instructor':
            if not form.employee_id.data or not form.employee_id.data.strip():
                flash('Personel numarası zorunludur.', 'danger')
                return render_template('instructors/form.html', form=form, title='Öğretim Üyesi Düzenle', instructor=instructor)
            
            existing_employee = Instructor.query.filter_by(employee_id=form.employee_id.data).first()
            if existing_employee and existing_employee.id != instructor.id:
                flash('Bu personel numarası zaten kullanılıyor.', 'danger')
                return render_template('instructors/form.html', form=form, title='Öğretim Üyesi Düzenle', instructor=instructor)
        
        # Bölüm kontrolü
        department_id = form.department_id.data if form.department_id.data else current_user.department_id
        if current_user.is_department_officer() and department_id != current_user.department_id:
            flash('Sadece kendi bölümünüze ait öğretim üyesini düzenleyebilirsiniz.', 'danger')
            return render_template('instructors/form.html', form=form, title='Öğretim Üyesi Düzenle', instructor=instructor)
        
        # Kullanıcı bilgilerini güncelle
        user.username = form.username.data
        user.email = form.email.data
        user.full_name = form.full_name.data
        user.role = selected_role
        user.department_id = department_id
        
        # Şifre değiştirilmişse güncelle
        if form.password.data:
            user.set_password(form.password.data)
        
        # Instructor bilgilerini güncelle
        if selected_role == 'instructor':
            instructor.employee_id = form.employee_id.data
            instructor.title = form.title.data
            instructor.department_id = department_id
        else:
            # Eğer rol department_officer'a değiştirildiyse, instructor kaydını sil
            db.session.delete(instructor)
        
        db.session.commit()
        
        role_name = 'Öğretim üyesi' if selected_role == 'instructor' else 'Bölüm yetkilisi'
        flash(f'{role_name} bilgileri başarıyla güncellendi.', 'success')
        return redirect(url_for('instructors.list_instructors'))
    
    title = 'Öğretim Üyesi Düzenle'
    return render_template('instructors/form.html', form=form, title=title, instructor=instructor)

@instructors_bp.route('/<int:instructor_id>/delete', methods=['POST'])
@login_required
@department_officer_required
def delete_instructor(instructor_id):
    """Öğretim üyesi silme"""
    instructor = Instructor.query.get_or_404(instructor_id)
    user = instructor.user
    
    # Yetki kontrolü
    if current_user.is_department_officer() and instructor.department_id != current_user.department_id:
        flash('Bu öğretim üyesini silemezsiniz.', 'danger')
        return redirect(url_for('instructors.list_instructors'))
    
    # Kendi kendini silme kontrolü
    if user.id == current_user.id:
        flash('Kendi hesabınızı silemezsiniz.', 'danger')
        return redirect(url_for('instructors.list_instructors'))
    
    # Özel durumları sil
    SpecialCondition.query.filter_by(instructor_id=instructor_id).delete()
    
    # Instructor kaydını sil
    db.session.delete(instructor)
    
    # Kullanıcı kaydını sil
    db.session.delete(user)
    
    db.session.commit()
    
    flash('Öğretim üyesi başarıyla silindi.', 'success')
    return redirect(url_for('instructors.list_instructors'))

@instructors_bp.route('/officer/<int:user_id>/edit', methods=['GET', 'POST'])
@login_required
@department_officer_required
def edit_department_officer(user_id):
    """Bölüm yetkilisi düzenleme"""
    user = User.query.get_or_404(user_id)
    
    # Sadece bölüm yetkilisi olabilir
    if user.role != 'department_officer':
        flash('Bu kullanıcı bölüm yetkilisi değil.', 'danger')
        return redirect(url_for('instructors.list_instructors'))
    
    # Yetki kontrolü
    if current_user.is_department_officer() and user.department_id != current_user.department_id:
        flash('Bu bölüm yetkilisini düzenleyemezsiniz.', 'danger')
        return redirect(url_for('instructors.list_instructors'))
    
    form = RegisterForm(obj=user)
    
    # Düzenleme modunda şifre opsiyonel
    form.password.validators = [Optional(), Length(min=6)]
    
    # Bölüm seçeneklerini doldur
    if current_user.is_admin():
        form.department_id.choices = [(0, 'Seçiniz...')] + [
            (dept.id, f"{dept.faculty.name} - {dept.name}") 
            for dept in Department.query.join(Faculty).all()
        ]
        form.role.choices = [
            ('instructor', 'Öğretim Üyesi'),
            ('department_officer', 'Bölüm Yetkilisi')
        ]
    elif current_user.is_department_officer() and current_user.department_id:
        dept = Department.query.get(current_user.department_id)
        if dept:
            form.department_id.choices = [(dept.id, f"{dept.faculty.name} - {dept.name}")]
        else:
            form.department_id.choices = [(0, 'Bölüm bulunamadı')]
        form.role.data = 'department_officer'
    
    # Mevcut değerleri doldur
    form.role.data = user.role
    form.department_id.data = user.department_id
    form.employee_id.data = None
    form.title.data = None
    
    if form.validate_on_submit():
        # Kullanıcı adı kontrolü (kendisi hariç)
        existing_user = User.query.filter_by(username=form.username.data).first()
        if existing_user and existing_user.id != user.id:
            flash('Bu kullanıcı adı zaten kullanılıyor.', 'danger')
            return render_template('instructors/form.html', form=form, title='Bölüm Yetkilisi Düzenle', user=user, is_officer=True)
        
        # Email kontrolü (kendisi hariç)
        existing_email = User.query.filter_by(email=form.email.data).first()
        if existing_email and existing_email.id != user.id:
            flash('Bu email adresi zaten kullanılıyor.', 'danger')
            return render_template('instructors/form.html', form=form, title='Bölüm Yetkilisi Düzenle', user=user, is_officer=True)
        
        # Rol kontrolü
        selected_role = form.role.data if current_user.is_admin() else 'department_officer'
        
        # Bölüm kontrolü
        department_id = form.department_id.data if form.department_id.data else current_user.department_id
        if current_user.is_department_officer() and department_id != current_user.department_id:
            flash('Sadece kendi bölümünüze ait bölüm yetkilisini düzenleyebilirsiniz.', 'danger')
            return render_template('instructors/form.html', form=form, title='Bölüm Yetkilisi Düzenle', user=user, is_officer=True)
        
        # Bölüm yetkilisi rolü için bölüm zorunlu
        if selected_role == 'department_officer' and not department_id:
            flash('Bölüm yetkilisi için bölüm seçimi zorunludur.', 'danger')
            return render_template('instructors/form.html', form=form, title='Bölüm Yetkilisi Düzenle', user=user, is_officer=True)
        
        # Eğer rol instructor'a değiştirildiyse, Instructor kaydı oluştur
        if selected_role == 'instructor':
            # Personel numarası kontrolü
            if not form.employee_id.data or not form.employee_id.data.strip():
                flash('Personel numarası zorunludur.', 'danger')
                return render_template('instructors/form.html', form=form, title='Bölüm Yetkilisi Düzenle', user=user, is_officer=True)
            
            if Instructor.query.filter_by(employee_id=form.employee_id.data).first():
                flash('Bu personel numarası zaten kullanılıyor.', 'danger')
                return render_template('instructors/form.html', form=form, title='Bölüm Yetkilisi Düzenle', user=user, is_officer=True)
            
            # Instructor kaydı oluştur
            instructor = Instructor(
                user_id=user.id,
                employee_id=form.employee_id.data,
                title=form.title.data,
                department_id=department_id
            )
            db.session.add(instructor)
        
        # Kullanıcı bilgilerini güncelle
        user.username = form.username.data
        user.email = form.email.data
        user.full_name = form.full_name.data
        user.role = selected_role
        user.department_id = department_id
        
        # Şifre değiştirilmişse güncelle
        if form.password.data:
            user.set_password(form.password.data)
        
        db.session.commit()
        
        role_name = 'Öğretim üyesi' if selected_role == 'instructor' else 'Bölüm yetkilisi'
        flash(f'{role_name} bilgileri başarıyla güncellendi.', 'success')
        return redirect(url_for('instructors.list_instructors'))
    
    title = 'Bölüm Yetkilisi Düzenle'
    return render_template('instructors/form.html', form=form, title=title, user=user, is_officer=True)

@instructors_bp.route('/officer/<int:user_id>/delete', methods=['POST'])
@login_required
@department_officer_required
def delete_department_officer(user_id):
    """Bölüm yetkilisi silme"""
    user = User.query.get_or_404(user_id)
    
    # Sadece bölüm yetkilisi olabilir
    if user.role != 'department_officer':
        flash('Bu kullanıcı bölüm yetkilisi değil.', 'danger')
        return redirect(url_for('instructors.list_instructors'))
    
    # Yetki kontrolü
    if current_user.is_department_officer() and user.department_id != current_user.department_id:
        flash('Bu bölüm yetkilisini silemezsiniz.', 'danger')
        return redirect(url_for('instructors.list_instructors'))
    
    # Kendi kendini silme kontrolü
    if user.id == current_user.id:
        flash('Kendi hesabınızı silemezsiniz.', 'danger')
        return redirect(url_for('instructors.list_instructors'))
    
    # Kullanıcı kaydını sil
    db.session.delete(user)
    db.session.commit()
    
    flash('Bölüm yetkilisi başarıyla silindi.', 'success')
    return redirect(url_for('instructors.list_instructors'))





