import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Uygulama yapılandırma sınıfı"""
    
    # Flask ayarları
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # Veritabanı ayarları
    DB_HOST = os.environ.get('DB_HOST') or 'localhost'
    DB_USER = os.environ.get('DB_USER') or 'root'
    DB_PASSWORD = os.environ.get('DB_PASSWORD') or ''
    DB_NAME = os.environ.get('DB_NAME') or 'exam_scheduler'
    
    # SQLAlchemy ayarları
    SQLALCHEMY_DATABASE_URI = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}?charset=utf8mb4"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False
    
    # Oturum ayarları
    SESSION_COOKIE_SECURE = False  # Production'da True yapın
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # Planlama ayarları
    EXAM_START_HOUR = 9  # Sınavların başlayabileceği en erken saat
    EXAM_END_HOUR = 17   # Sınavların başlayabileceği en geç saat
    EXAM_TIME_SLOTS = [30, 60, 90, 120]  # Geçerli sınav süreleri (dakika)
    EXAM_BREAK_TIME = 15  # Sınavlar arası minimum bekleme süresi (dakika)





