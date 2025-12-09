from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db, Classroom
from forms import ClassroomForm
from utils.decorators import admin_required

classrooms_bp = Blueprint('classrooms', __name__)

@classrooms_bp.route('/')
@login_required
def list_classrooms():
    """Derslik listesi"""
    classrooms = Classroom.query.order_by(Classroom.name).all()
    return render_template('classrooms/list.html', classrooms=classrooms)

@classrooms_bp.route('/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_classroom():
    """Yeni derslik ekleme"""
    form = ClassroomForm()
    
    if form.validate_on_submit():
        # Derslik adı kontrolü
        if Classroom.query.filter_by(name=form.name.data).first():
            flash('Bu derslik adı zaten kullanılıyor.', 'danger')
            return render_template('classrooms/form.html', form=form, title='Yeni Derslik Ekle')
        
        classroom = Classroom(
            name=form.name.data,
            capacity=form.capacity.data,
            is_available=form.is_available.data,
            location_info=form.location_info.data
        )
        
        db.session.add(classroom)
        db.session.commit()
        flash('Derslik başarıyla eklendi.', 'success')
        return redirect(url_for('classrooms.list_classrooms'))
    
    return render_template('classrooms/form.html', form=form, title='Yeni Derslik Ekle')

@classrooms_bp.route('/<int:classroom_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_classroom(classroom_id):
    """Derslik düzenleme"""
    classroom = Classroom.query.get_or_404(classroom_id)
    form = ClassroomForm(obj=classroom)
    
    if form.validate_on_submit():
        # Derslik adı kontrolü (kendisi hariç)
        existing = Classroom.query.filter_by(name=form.name.data).first()
        if existing and existing.id != classroom_id:
            flash('Bu derslik adı zaten kullanılıyor.', 'danger')
            return render_template('classrooms/form.html', form=form, title='Derslik Düzenle', classroom=classroom)
        
        classroom.name = form.name.data
        classroom.capacity = form.capacity.data
        classroom.is_available = form.is_available.data
        classroom.location_info = form.location_info.data
        
        db.session.commit()
        flash('Derslik başarıyla güncellendi.', 'success')
        return redirect(url_for('classrooms.list_classrooms'))
    
    return render_template('classrooms/form.html', form=form, title='Derslik Düzenle', classroom=classroom)

@classrooms_bp.route('/<int:classroom_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_classroom(classroom_id):
    """Derslik silme"""
    classroom = Classroom.query.get_or_404(classroom_id)
    
    # Eğer derslikte planlanmış sınav varsa silme
    if classroom.exam_schedules.count() > 0:
        flash('Bu derslikte planlanmış sınavlar var. Önce sınavları silin.', 'danger')
        return redirect(url_for('classrooms.list_classrooms'))
    
    db.session.delete(classroom)
    db.session.commit()
    flash('Derslik başarıyla silindi.', 'success')
    return redirect(url_for('classrooms.list_classrooms'))





