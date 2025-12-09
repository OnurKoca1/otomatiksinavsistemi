from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db, Instructor, SpecialCondition, Department, Faculty
from forms import SpecialConditionForm
from utils.decorators import admin_required, department_officer_required

instructors_bp = Blueprint('instructors', __name__)

@instructors_bp.route('/')
@login_required
def list_instructors():
    """Öğretim üyeleri listesi"""
    query = Instructor.query
    
    # Bölüm yetkilisi sadece kendi bölümünü görebilir
    if current_user.is_department_officer() and current_user.department_id:
        query = query.filter_by(department_id=current_user.department_id)
    
    instructors = query.join(Department).join(Faculty).order_by(Department.name, Instructor.id).all()
    return render_template('instructors/list.html', instructors=instructors)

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





