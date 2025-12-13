"""
Veritabanına year_level sütunu ekleyen migration scripti
"""
import pymysql
import os
from dotenv import load_dotenv

load_dotenv()

def migrate():
    """year_level sütununu courses tablosuna ekle"""
    try:
        # Veritabanı bağlantısı
        connection = pymysql.connect(
            host=os.environ.get('DB_HOST', 'localhost'),
            user=os.environ.get('DB_USER', 'root'),
            password=os.environ.get('DB_PASSWORD', ''),
            database=os.environ.get('DB_NAME', 'exam_scheduler'),
            charset='utf8mb4'
        )
        
        cursor = connection.cursor()
        
        # Sütun var mı kontrol et
        cursor.execute("""
            SELECT COUNT(*) 
            FROM INFORMATION_SCHEMA.COLUMNS 
            WHERE TABLE_SCHEMA = %s 
            AND TABLE_NAME = 'courses' 
            AND COLUMN_NAME = 'year_level'
        """, (os.environ.get('DB_NAME', 'exam_scheduler'),))
        
        exists = cursor.fetchone()[0]
        
        if exists:
            print("✅ year_level sütunu zaten mevcut.")
        else:
            # Sütunu ekle
            cursor.execute("""
                ALTER TABLE courses 
                ADD COLUMN year_level INT NULL 
                COMMENT 'Hangi sınıf dersi: 1, 2, 3, 4 - NULL ise ortak/seçmeli'
                AFTER has_exam
            """)
            connection.commit()
            print("✅ year_level sütunu başarıyla eklendi!")
        
        cursor.close()
        connection.close()
        
        print("\n📋 Migration tamamlandı!")
        print("\nKullanım:")
        print("- year_level = 1  → 1. sınıf dersi")
        print("- year_level = 2  → 2. sınıf dersi")
        print("- year_level = 3  → 3. sınıf dersi")
        print("- year_level = 4  → 4. sınıf dersi")
        print("- year_level = NULL → Ortak/Seçmeli (tüm sınıflar)")
        
    except Exception as e:
        print(f"❌ Hata: {str(e)}")
        raise

if __name__ == '__main__':
    print("🔄 Veritabanı migration başlatılıyor...")
    print("=" * 50)
    migrate()

