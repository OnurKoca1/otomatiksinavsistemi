"""
Üniversite Sınav Programlama Sistemi - Ana Uygulama
Flask uygulamasının yapılandırılması ve başlatılması
"""
from flask import Flask
from flask_login import LoginManager
from config import Config
from models import db, User
from routes.auth import auth_bp
from routes.dashboard import dashboard_bp
from routes.courses import courses_bp
from routes.classrooms import classrooms_bp
from routes.instructors import instructors_bp
from routes.scheduling import scheduling_bp
from routes.departments import departments_bp

def create_app():
    """Flask uygulamasını oluştur ve yapılandır"""
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Veritabanı başlatma
    db.init_app(app)
    
    # Login Manager başlatma
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Lütfen giriş yapın.'
    login_manager.login_message_category = 'info'
    
    @login_manager.user_loader
    def load_user(user_id):
        """Kullanıcıyı yükle"""
        return User.query.get(int(user_id))
    
    # Blueprint'leri kaydet
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(dashboard_bp, url_prefix='/')
    app.register_blueprint(courses_bp, url_prefix='/courses')
    app.register_blueprint(classrooms_bp, url_prefix='/classrooms')
    app.register_blueprint(instructors_bp, url_prefix='/instructors')
    app.register_blueprint(scheduling_bp, url_prefix='/scheduling')
    app.register_blueprint(departments_bp, url_prefix='/departments')
    
    # Veritabanı tablolarını oluştur
    with app.app_context():
        db.create_all()
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)

