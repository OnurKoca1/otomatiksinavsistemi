"""
Yetkilendirme Decorator'ları
Admin ve bölüm yetkilisi kontrolü için decorator fonksiyonları
"""
from functools import wraps
from flask import flash, redirect, url_for
from flask_login import current_user

def admin_required(f):
    """Sadece admin kullanıcıların erişebileceği sayfalarda kullanılır"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin():
            flash('Bu sayfaya erişim yetkiniz yok.', 'danger')
            return redirect(url_for('dashboard.index'))
        return f(*args, **kwargs)
    return decorated_function

def department_officer_required(f):
    """Bölüm yetkilisi veya admin kullanıcıların erişebileceği sayfalarda kullanılır"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Lütfen giriş yapın.', 'danger')
            return redirect(url_for('auth.login'))
        if not (current_user.is_admin() or current_user.is_department_officer()):
            flash('Bu sayfaya erişim yetkiniz yok.', 'danger')
            return redirect(url_for('dashboard.index'))
        return f(*args, **kwargs)
    return decorated_function

