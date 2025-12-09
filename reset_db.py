"""
Veritabanını hızlıca sıfırlama scripti
"""
from app import create_app
from models import db

app = create_app()

with app.app_context():
    print("Veritabanı sıfırlanıyor...")
    db.drop_all()
    print("✓ Tüm tablolar silindi")
    db.create_all()
    print("✓ Tablolar yeniden oluşturuldu")
    print("\nŞimdi verileri yüklemek için:")
    print("  python init_db.py")


