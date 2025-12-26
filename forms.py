"""
Form Tanımları
WTForms kullanarak tüm form sınıflarının tanımlanması
"""
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SelectField, IntegerField, TextAreaField, DateField
from wtforms.validators import DataRequired, Email, Length, NumberRange, Optional

class LoginForm(FlaskForm):
    """Giriş formu"""
    username = StringField('Kullanıcı Adı', validators=[DataRequired(), Length(min=3, max=100)])
    password = PasswordField('Şifre', validators=[DataRequired()])
    remember_me = BooleanField('Beni Hatırla')

class RegisterForm(FlaskForm):
    """Kayıt formu"""
    username = StringField('Kullanıcı Adı', validators=[DataRequired(), Length(min=3, max=100)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Şifre', validators=[DataRequired(), Length(min=6)])
    full_name = StringField('Ad Soyad', validators=[DataRequired(), Length(max=255)])
    role = SelectField('Rol', choices=[
        ('admin', 'Admin'),
        ('department_officer', 'Bölüm Yetkilisi'),
        ('instructor', 'Öğretim Üyesi'),
        ('student', 'Öğrenci')
    ], validators=[DataRequired()])
    department_id = SelectField('Bölüm', coerce=int, validators=[Optional()])
    employee_id = StringField('Personel No (Öğretim Üyesi için)', validators=[Optional(), Length(max=50)])
    title = StringField('Ünvan (Öğretim Üyesi için)', validators=[Optional(), Length(max=100)])

class CourseForm(FlaskForm):
    """Ders formu"""
    code = StringField('Ders Kodu', validators=[DataRequired(), Length(max=50)])
    name = StringField('Ders Adı', validators=[DataRequired(), Length(max=255)])
    instructor_id = SelectField('Öğretim Üyesi', coerce=int, validators=[DataRequired()])
    student_count = IntegerField('Öğrenci Sayısı', validators=[DataRequired(), NumberRange(min=1)])
    exam_duration = SelectField('Sınav Süresi (dakika)', choices=[
        (30, '30 dakika'),
        (60, '60 dakika'),
        (90, '90 dakika'),
        (120, '120 dakika')
    ], coerce=int, validators=[DataRequired()], default=60)
    exam_type = SelectField('Sınav Türü', choices=[
        ('yazılı', 'Yazılı'),
        ('uygulama', 'Uygulama'),
        ('proje', 'Proje'),
        ('sözlü', 'Sözlü')
    ], validators=[DataRequired()], default='yazılı')
    has_exam = BooleanField('Sınav Yapılacak', default=True)
    year_level = SelectField('Sınıf Seviyesi', choices=[
        ('', 'Ortak/Seçmeli (Tüm Sınıflar)'),
        (1, '1. Sınıf'),
        (2, '2. Sınıf'),
        (3, '3. Sınıf'),
        (4, '4. Sınıf')
    ], coerce=lambda x: int(x) if x else None, validators=[Optional()])
    # Not: Bölüm seçimi template'te checkbox olarak işlenecek (çoklu seçim)

class ClassroomForm(FlaskForm):
    """Derslik formu"""
    name = StringField('Derslik Adı', validators=[DataRequired(), Length(max=100)])
    capacity = IntegerField('Kapasite', validators=[DataRequired(), NumberRange(min=1)])
    is_available = BooleanField('Müsait', default=True)
    location_info = TextAreaField('Konum Bilgisi', validators=[Optional()])

class SpecialConditionForm(FlaskForm):
    """Özel durum formu"""
    notes = TextAreaField('Notlar', validators=[Optional()])

class FacultyForm(FlaskForm):
    """Fakülte formu"""
    name = StringField('Fakülte Adı', validators=[DataRequired(), Length(max=255)])
    code = StringField('Fakülte Kodu', validators=[DataRequired(), Length(max=50)])

class DepartmentForm(FlaskForm):
    """Bölüm formu"""
    name = StringField('Bölüm Adı', validators=[DataRequired(), Length(max=255)])
    code = StringField('Bölüm Kodu', validators=[DataRequired(), Length(max=50)])
    faculty_id = SelectField('Fakülte', coerce=int, validators=[DataRequired()])





