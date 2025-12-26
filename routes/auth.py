"""
Kimlik Doğrulama Modülü
Kullanıcı girişi, çıkışı ve kayıt işlemleri
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User, Faculty, Department, Instructor
from forms import LoginForm, RegisterForm

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Kullanıcı giriş sayfası"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember_me.data)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('dashboard.index'))
        flash('Kullanıcı adı veya şifre hatalı!', 'danger')
    
    return render_template('auth/login.html', form=form)

@auth_bp.route('/logout')
@login_required
def logout():
    """Kullanıcı çıkışı"""
    logout_user()
    flash('Başarıyla çıkış yapıldı.', 'success')
    return redirect(url_for('auth.login'))

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Kullanıcı kaydı (Admin için)"""
    if not current_user.is_authenticated or not current_user.is_admin():
        flash('Bu sayfaya erişim yetkiniz yok.', 'danger')
        return redirect(url_for('dashboard.index'))
    
    form = RegisterForm()
    form.department_id.choices = [(0, 'Seçiniz...')] + [
        (dept.id, f"{dept.faculty.name} - {dept.name}") 
        for dept in Department.query.join(Faculty).all()
    ]
    
    if form.validate_on_submit():
        # Kullanıcı adı ve email kontrolü
        if User.query.filter_by(username=form.username.data).first():
            flash('Bu kullanıcı adı zaten kullanılıyor.', 'danger')
            return render_template('auth/register.html', form=form)
        
        if User.query.filter_by(email=form.email.data).first():
            flash('Bu email adresi zaten kullanılıyor.', 'danger')
            return render_template('auth/register.html', form=form)
        
        # Yeni kullanıcı oluştur
        user = User(
            username=form.username.data,
            email=form.email.data,
            role=form.role.data,
            full_name=form.full_name.data,
            department_id=form.department_id.data if form.department_id.data else None
        )
        user.set_password(form.password.data)
        
        db.session.add(user)
        
        # Eğer instructor ise Instructor kaydı da oluştur
        if form.role.data == 'instructor':
            instructor = Instructor(
                user_id=user.id,
                employee_id=form.employee_id.data,
                title=form.title.data,
                department_id=form.department_id.data
            )
            db.session.add(instructor)
        
        db.session.commit()
        flash('Kullanıcı başarıyla oluşturuldu.', 'success')
        return redirect(url_for('auth.register'))
    
    return render_template('auth/register.html', form=form)





