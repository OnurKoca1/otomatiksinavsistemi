from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, time, date
import json

db = SQLAlchemy()

class User(UserMixin, db.Model):
    """Kullanıcı modeli"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum('admin', 'department_officer', 'instructor', 'student'), nullable=False)
    full_name = db.Column(db.String(255), nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id', ondelete='SET NULL'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # İlişkiler
    department = db.relationship('Department', backref='users')
    instructor_profile = db.relationship('Instructor', backref='user', uselist=False)
    student_courses = db.relationship('StudentCourse', backref='student', lazy='dynamic')
    
    def set_password(self, password):
        """Şifreyi hash'le ve kaydet"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Şifreyi kontrol et"""
        return check_password_hash(self.password_hash, password)
    
    def is_admin(self):
        return self.role == 'admin'
    
    def is_department_officer(self):
        return self.role == 'department_officer'
    
    def is_instructor(self):
        return self.role == 'instructor'
    
    def is_student(self):
        return self.role == 'student'

class Faculty(db.Model):
    """Fakülte modeli"""
    __tablename__ = 'faculties'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    code = db.Column(db.String(50), unique=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    departments = db.relationship('Department', backref='faculty', lazy='dynamic', cascade='all, delete-orphan')

class Department(db.Model):
    """Bölüm modeli"""
    __tablename__ = 'departments'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    code = db.Column(db.String(50), unique=True)
    faculty_id = db.Column(db.Integer, db.ForeignKey('faculties.id', ondelete='CASCADE'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    courses = db.relationship('Course', backref='department', lazy='dynamic', cascade='all, delete-orphan')
    instructors = db.relationship('Instructor', backref='department', lazy='dynamic', cascade='all, delete-orphan')

class Instructor(db.Model):
    """Öğretim üyesi modeli"""
    __tablename__ = 'instructors'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'))
    employee_id = db.Column(db.String(50), unique=True)
    title = db.Column(db.String(100))
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id', ondelete='CASCADE'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    courses = db.relationship('Course', backref='instructor', lazy='dynamic', cascade='all, delete-orphan')
    special_conditions = db.relationship('SpecialCondition', backref='instructor', uselist=False, cascade='all, delete-orphan')

# Ders-Bölüm ara tablo (Many-to-Many ilişki için)
course_departments = db.Table('course_departments',
    db.Column('course_id', db.Integer, db.ForeignKey('courses.id', ondelete='CASCADE'), primary_key=True),
    db.Column('department_id', db.Integer, db.ForeignKey('departments.id', ondelete='CASCADE'), primary_key=True)
)

class Course(db.Model):
    """Ders modeli"""
    __tablename__ = 'courses'
    
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(255), nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id', ondelete='CASCADE'))  # Geriye uyumluluk için (nullable)
    instructor_id = db.Column(db.Integer, db.ForeignKey('instructors.id', ondelete='CASCADE'), nullable=False)
    student_count = db.Column(db.Integer, nullable=False, default=0)
    exam_duration = db.Column(db.Integer, nullable=False, default=60)
    exam_type = db.Column(db.String(50), nullable=False, default='yazılı')
    grade_levels = db.Column(db.JSON)  # Birden fazla sınıf olabilir: [1, 2, 3, 4]
    has_exam = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def get_grade_levels(self):
        """Sınıf seviyelerini liste olarak döndür"""
        if self.grade_levels:
            return sorted(self.grade_levels)
        return [1]  # Varsayılan 1. sınıf
    
    def get_grade_levels_text(self):
        """Sınıf seviyelerini metin olarak döndür"""
        levels = self.get_grade_levels()
        if len(levels) == 4:
            return "Tüm Sınıflar"
        elif len(levels) == 1:
            return f"{levels[0]}. Sınıf"
        else:
            return ", ".join([f"{l}. Sınıf" for l in levels])
    
    # Many-to-Many ilişki: Bir ders birden fazla bölüme ait olabilir
    departments = db.relationship('Department', secondary=course_departments, backref=db.backref('department_courses', lazy='dynamic'))
    
    exam_schedules = db.relationship('ExamSchedule', backref='course', lazy='dynamic', cascade='all, delete-orphan')
    student_courses = db.relationship('StudentCourse', backref='course', lazy='dynamic', cascade='all, delete-orphan')
    
    def get_department_names(self):
        """Bölüm adlarını virgülle ayrılmış string olarak döndür"""
        if not self.departments:
            return 'Bölüm atanmamış'
        return ', '.join([dept.name for dept in self.departments])

class Classroom(db.Model):
    """Derslik modeli"""
    __tablename__ = 'classrooms'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    is_available = db.Column(db.Boolean, default=True)
    location_info = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    exam_schedules = db.relationship('ExamSchedule', backref='classroom', lazy='dynamic')
    proximity_from = db.relationship('ClassroomProximity', foreign_keys='ClassroomProximity.classroom1_id', backref='classroom1', lazy='dynamic')
    proximity_to = db.relationship('ClassroomProximity', foreign_keys='ClassroomProximity.classroom2_id', backref='classroom2', lazy='dynamic')

class SpecialCondition(db.Model):
    """Özel durumlar modeli (Hoca müsaitlik durumları)"""
    __tablename__ = 'special_conditions'
    
    id = db.Column(db.Integer, primary_key=True)
    instructor_id = db.Column(db.Integer, db.ForeignKey('instructors.id', ondelete='CASCADE'), nullable=False)
    unavailable_slots = db.Column(db.JSON)  # Müsait olmayan gün+saat aralıkları: [{"day": "Monday", "start": "09:00", "end": "12:00"}, ...]
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def get_unavailable_slots(self):
        """Müsait olmayan gün+saat aralıklarını liste olarak döndür"""
        return self.unavailable_slots if self.unavailable_slots else []
    
    def is_available(self, check_date, check_time):
        """
        Belirli bir tarih ve saatte müsait mi kontrol et
        
        Args:
            check_date: date object - Kontrol edilecek tarih
            check_time: time object veya "HH:MM" string - Kontrol edilecek saat
        
        Returns:
            bool: True ise müsait, False ise müsait değil
        
        Logic:
        - Eğer unavailable_slots boşsa -> HER ZAMAN MÜSAİT
        - Her slot için:
          - Gün eşleşiyor mu?
          - Saat o aralıkta mı?
          - İkisi de evet ise -> MÜSAIT DEĞİL
        - Hiçbir slot eşleşmedi ise -> MÜSAİT
        """
        if not self.unavailable_slots:
            return True  # Kısıtlama yoksa her zaman müsait
        
        day_name = check_date.strftime('%A')
        
        # Time object'i string'e çevir
        if isinstance(check_time, time):
            check_time_str = check_time.strftime('%H:%M')
        else:
            check_time_str = str(check_time)
        
        # Her unavailable slot'u kontrol et
        for slot in self.unavailable_slots:
            slot_day = slot.get('day')
            slot_start = slot.get('start')
            slot_end = slot.get('end')
            
            # Gün eşleşiyor mu?
            if slot_day == day_name:
                # Saat bu aralıkta mı?
                if slot_start and slot_end:
                    if slot_start <= check_time_str < slot_end:
                        return False  # Bu gün ve saatte müsait değil!
        
        return True  # Hiçbir kısıtlamaya takılmadı, müsait!

class ExamSchedule(db.Model):
    """Sınav programı modeli"""
    __tablename__ = 'exam_schedule'
    
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id', ondelete='CASCADE'), nullable=False)
    exam_date = db.Column(db.Date, nullable=False)
    exam_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    classroom_id = db.Column(db.Integer, db.ForeignKey('classrooms.id', ondelete='CASCADE'), nullable=False)
    status = db.Column(db.Enum('scheduled', 'completed', 'cancelled'), default='scheduled')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        db.UniqueConstraint('classroom_id', 'exam_date', 'exam_time', name='unique_classroom_time'),
    )

class StudentCourse(db.Model):
    """Öğrenci-Ders ilişki modeli"""
    __tablename__ = 'student_courses'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'))
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id', ondelete='CASCADE'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        db.UniqueConstraint('student_id', 'course_id', name='unique_student_course'),
    )

class ClassroomProximity(db.Model):
    """Derslik yakınlık bilgisi modeli"""
    __tablename__ = 'classroom_proximity'
    
    id = db.Column(db.Integer, primary_key=True)
    classroom1_id = db.Column(db.Integer, db.ForeignKey('classrooms.id', ondelete='CASCADE'), nullable=False)
    classroom2_id = db.Column(db.Integer, db.ForeignKey('classrooms.id', ondelete='CASCADE'), nullable=False)
    distance_rating = db.Column(db.Integer, default=1)  # 1-5 arası, 1 en yakın
    notes = db.Column(db.Text)
    
    __table_args__ = (
        db.UniqueConstraint('classroom1_id', 'classroom2_id', name='unique_proximity'),
        db.CheckConstraint('classroom1_id != classroom2_id', name='check_different_classrooms'),
    )





