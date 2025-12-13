"""
Veritabanı başlatma ve örnek veri ekleme scripti
"""
from app import create_app
from models import db, User, Faculty, Department, Instructor, Classroom, Course, SpecialCondition
from werkzeug.security import generate_password_hash

def init_database():
    """Veritabanını başlat ve örnek veriler ekle"""
    app = create_app()
    
    with app.app_context():
        # Mevcut verileri kontrol et
        if Faculty.query.first():
            print("\n⚠️  Veritabanında zaten veri var!")
            response = input("Mevcut verileri silip yeniden yüklemek ister misiniz? (E/H): ")
            if response.lower() in ['e', 'evet', 'y', 'yes']:
                print("Veriler siliniyor...")
                db.drop_all()
                print("✓ Eski veriler silindi")
            else:
                print("İşlem iptal edildi.")
                return
        
        # Tüm tabloları oluştur
        db.create_all()
        print("✓ Tablolar oluşturuldu")
        
        # Örnek fakülteler
        faculty1 = Faculty(name="Mühendislik Fakültesi", code="MUH")
        faculty2 = Faculty(name="Fen Fakültesi", code="FEN")
        db.session.add(faculty1)
        db.session.add(faculty2)
        db.session.commit()
        
        # Örnek bölümler
        dept1 = Department(name="Bilgisayar Mühendisliği", code="BM", faculty_id=faculty1.id)
        dept2 = Department(name="Elektrik-Elektronik Mühendisliği", code="EE", faculty_id=faculty1.id)
        dept3 = Department(name="Matematik", code="MAT", faculty_id=faculty2.id)
        db.session.add(dept1)
        db.session.add(dept2)
        db.session.add(dept3)
        db.session.commit()
        
        # Kullanıcılar
        admin = User(
            username="admin",
            email="admin@university.edu",
            role="admin",
            full_name="Sistem Yöneticisi"
        )
        admin.set_password("admin123")
        db.session.add(admin)
        
        dept_officer = User(
            username="dept_officer",
            email="dept@university.edu",
            role="department_officer",
            full_name="Bölüm Yetkilisi",
            department_id=dept1.id
        )
        dept_officer.set_password("dept123")
        db.session.add(dept_officer)
        db.session.commit()
        print("✓ Admin ve bölüm yetkilisi eklendi")
        
        # Öğretim üyeleri (Gerçek veriler)
        instructors_data = [
            {"name": "Dr. Öğr. Üyesi Fulya AKDENİZ", "emp_id": "FA001", "title": "Dr. Öğr. Üyesi"},
            {"name": "Dr. Öğr. Üyesi Mehmet KARA", "emp_id": "MK001", "title": "Dr. Öğr. Üyesi"},
            {"name": "Öğr. Gör. Orkan KARABATAK", "emp_id": "OK001", "title": "Öğr. Gör."},
            {"name": "Dr. Öğr. Üyesi Elif Pınar HACIBEYİOĞLU", "emp_id": "EPH001", "title": "Dr. Öğr. Üyesi"},
            {"name": "Dr. Öğr. Üyesi Ercan ÖLÇER", "emp_id": "EO001", "title": "Dr. Öğr. Üyesi"},
            {"name": "Dr. Öğr. Üyesi Yusuf Gürcan ŞAHİN", "emp_id": "YGS001", "title": "Dr. Öğr. Üyesi"},
            {"name": "Öğr. Gör. Derya KAHYA", "emp_id": "DK001", "title": "Öğr. Gör."},
            {"name": "Dr. Öğr. Üyesi Saliha ELMAS", "emp_id": "SE001", "title": "Dr. Öğr. Üyesi"},
            {"name": "Dr. Öğr. Üyesi Muhammed TELCEKEN", "emp_id": "MT001", "title": "Dr. Öğr. Üyesi"},
            {"name": "Dr. Öğr. Üyesi İsmet KARADUMAN", "emp_id": "IK001", "title": "Dr. Öğr. Üyesi"},
            {"name": "Dr. Öğr. Üyesi Ahmet ŞEN", "emp_id": "AS001", "title": "Dr. Öğr. Üyesi"},
            {"name": "Dr. Öğr. Üyesi Onur ALTINBAŞAK", "emp_id": "OA001", "title": "Dr. Öğr. Üyesi"},
            {"name": "Öğr. Gör. Kerem Can KIRIMCA", "emp_id": "KCK001", "title": "Öğr. Gör."},
            {"name": "Arş. Gör. Candide ÖZTÜRK", "emp_id": "CO001", "title": "Arş. Gör."},
            {"name": "Öğr. Gör. Burcu YEŞİLBAŞ", "emp_id": "BY001", "title": "Öğr. Gör."},
            {"name": "Dr. Öğr. Üyesi Cüneyt YAZICI", "emp_id": "CY001", "title": "Dr. Öğr. Üyesi"},
            {"name": "Öğr. Gör. Dagıu SÖNMEZ ARSLAN", "emp_id": "DSA001", "title": "Öğr. Gör."},
        ]
        
        instructors = {}
        for idx, inst_data in enumerate(instructors_data, 1):
            # Kullanıcı oluştur
            username = inst_data["emp_id"].lower()
            user = User(
                username=username,
                email=f"{username}@university.edu",
                role="instructor",
                full_name=inst_data["name"],
                department_id=dept1.id
            )
            user.set_password("hoca123")
            db.session.add(user)
            db.session.flush()
            
            # Öğretim üyesi kaydı
            instructor = Instructor(
                user_id=user.id,
                employee_id=inst_data["emp_id"],
                title=inst_data["title"],
                department_id=dept1.id
            )
            db.session.add(instructor)
            db.session.flush()
            instructors[inst_data["name"]] = instructor
        
        db.session.commit()
        print(f"✓ {len(instructors_data)} öğretim üyesi eklendi")
        
        # Derslikler (Gerçek veriler)
        classrooms_data = [
            # M Blok Derslikler
            {"name": "M101", "capacity": 66, "location": "M Blok 1. Kat"},
            {"name": "M201", "capacity": 141, "location": "M Blok 2. Kat"},
            {"name": "M301", "capacity": 141, "location": "M Blok 3. Kat"},
            
            # S Blok Derslikler
            {"name": "S101", "capacity": 138, "location": "S Blok 1. Kat"},
            {"name": "S201", "capacity": 60, "location": "S Blok 2. Kat"},
            {"name": "S202", "capacity": 60, "location": "S Blok 2. Kat"},
            
            # D Blok Derslikler
            {"name": "D101", "capacity": 87, "location": "D Blok 1. Kat"},
            {"name": "D102", "capacity": 87, "location": "D Blok 1. Kat"},
            {"name": "D103", "capacity": 88, "location": "D Blok 1. Kat"},
            {"name": "D104", "capacity": 56, "location": "D Blok 1. Kat"},
            {"name": "D201", "capacity": 87, "location": "D Blok 2. Kat"},
            {"name": "D202", "capacity": 56, "location": "D Blok 2. Kat"},
            {"name": "D301", "capacity": 88, "location": "D Blok 3. Kat"},
            {"name": "D302", "capacity": 56, "location": "D Blok 3. Kat"},
            {"name": "D401", "capacity": 88, "location": "D Blok 4. Kat"},
            {"name": "D402", "capacity": 56, "location": "D Blok 4. Kat"},
            {"name": "D403", "capacity": 56, "location": "D Blok 4. Kat"},
            
            # Amfiler
            {"name": "AMFİ A", "capacity": 143, "location": "Ana Bina"},
            {"name": "AMFİ B", "capacity": 143, "location": "Ana Bina"},
            
            # Laboratuvarlar
            {"name": "BİL LAB 1", "capacity": 40, "location": "Bilgisayar Laboratuvarı"},
            {"name": "BİL LAB 2", "capacity": 30, "location": "Bilgisayar Laboratuvarı"},
            {"name": "KÜÇÜK LAB", "capacity": 20, "location": "Laboratuvar Binası"},
        ]
        
        for classroom_data in classrooms_data:
            classroom = Classroom(
                name=classroom_data["name"],
                capacity=classroom_data["capacity"],
                is_available=True,
                location_info=classroom_data["location"]
            )
            db.session.add(classroom)
        
        db.session.commit()
        print(f"✓ {len(classrooms_data)} derslik eklendi")
        
        # Dersler (Gerçek veriler - Veritabanından alınan güncel bilgiler)
        courses_data = [
            # 1. Sınıf Dersleri
            {"code": "BM101", "name": "BİLGİSAYAR PROGRAMLAMA I", "instructor": "Dr. Öğr. Üyesi Fulya AKDENİZ", "students": 120, "duration": 120, "type": "yazılı", "has_exam": True, "year_level": 1},
            {"code": "BM102", "name": "PROGRAMLAMA LAB I", "instructor": "Dr. Öğr. Üyesi Fulya AKDENİZ", "students": 40, "duration": 60, "type": "uygulama", "has_exam": True, "year_level": 1},
            {"code": "BM103", "name": "MATEMATİK I", "instructor": "Dr. Öğr. Üyesi Cüneyt YAZICI", "students": 130, "duration": 120, "type": "yazılı", "has_exam": True, "year_level": 1},
            {"code": "BM104", "name": "FİZİK I", "instructor": "Dr. Öğr. Üyesi Saliha ELMAS", "students": 130, "duration": 120, "type": "yazılı", "has_exam": True, "year_level": 1},
            {"code": "BM204", "name": "LİNEER CEBİR", "instructor": "Dr. Öğr. Üyesi Yusuf Gürcan ŞAHİN", "students": 100, "duration": 120, "type": "yazılı", "has_exam": True, "year_level": 1},
            {"code": "USD101", "name": "USD 1 - TEMEL BİLGİ TEKNOLOJİLERİ", "instructor": "Dr. Öğr. Üyesi Mehmet KARA", "students": 140, "duration": 60, "type": "yazılı", "has_exam": True, "year_level": 1},
            {"code": "YMG101", "name": "YAZILIM MÜHENDİSLİĞİNE GİRİŞ", "instructor": "Dr. Öğr. Üyesi Elif Pınar HACIBEYİOĞLU", "students": 140, "duration": 60, "type": "yazılı", "has_exam": True, "year_level": 1},
            
            # 2. Sınıf Dersleri
            {"code": "BM202", "name": "VERİTABANI YÖNETİM SİSTEMLERİ", "instructor": "Dr. Öğr. Üyesi Muhammed TELCEKEN", "students": 100, "duration": 120, "type": "yazılı", "has_exam": True, "year_level": 2},
            {"code": "BM203", "name": "NESNEYE YÖNELİK PROGRAMLAMA", "instructor": "Dr. Öğr. Üyesi Muhammed TELCEKEN", "students": 100, "duration": 120, "type": "yazılı", "has_exam": True, "year_level": 2},
            {"code": "BM205", "name": "AYRIK MATEMATİK", "instructor": "Dr. Öğr. Üyesi Elif Pınar HACIBEYİOĞLU", "students": 100, "duration": 120, "type": "yazılı", "has_exam": True, "year_level": 2},
            {"code": "BM302", "name": "YAZILIM GEREKSİNİM ANALİZİ", "instructor": "Dr. Öğr. Üyesi Ercan ÖLÇER", "students": 80, "duration": 120, "type": "yazılı", "has_exam": True, "year_level": 2},
            
            # 3. Sınıf Dersleri
            {"code": "BM201", "name": "ALGORİTMA TASARIMI VE ANALİZİ", "instructor": "Dr. Öğr. Üyesi Elif Pınar HACIBEYİOĞLU", "students": 100, "duration": 120, "type": "yazılı", "has_exam": True, "year_level": 3},
            {"code": "BM301", "name": "WEB PROGRAMLAMA", "instructor": "Dr. Öğr. Üyesi Fulya AKDENİZ", "students": 80, "duration": 120, "type": "yazılı", "has_exam": True, "year_level": 3},
            {"code": "BM303", "name": "BİLGİSAYAR MİMARİSİ VE ORGANİZASYONU", "instructor": "Dr. Öğr. Üyesi Elif Pınar HACIBEYİOĞLU", "students": 80, "duration": 120, "type": "yazılı", "has_exam": True, "year_level": 3},
            {"code": "BM304", "name": "YAZILIM LAB I", "instructor": "Dr. Öğr. Üyesi Elif Pınar HACIBEYİOĞLU", "students": 40, "duration": 90, "type": "uygulama", "has_exam": True, "year_level": 3},
            {"code": "BM401", "name": "YAPAY ZEKA", "instructor": "Dr. Öğr. Üyesi İsmet KARADUMAN", "students": 60, "duration": 120, "type": "yazılı", "has_exam": True, "year_level": 3},
            {"code": "BM402", "name": "YAZILIM TEST VE KALİTE", "instructor": "Dr. Öğr. Üyesi Elif Pınar HACIBEYİOĞLU", "students": 60, "duration": 120, "type": "yazılı", "has_exam": True, "year_level": 3},
            {"code": "BM404", "name": "SAYISAL YÖNTEMLER", "instructor": "Dr. Öğr. Üyesi Cüneyt YAZICI", "students": 60, "duration": 120, "type": "yazılı", "has_exam": True, "year_level": 3},
            
            # 4. Sınıf Dersleri
            {"code": "BM403", "name": "BİLGİ GÜVENLİĞİ", "instructor": "Dr. Öğr. Üyesi Mehmet KARA", "students": 60, "duration": 120, "type": "yazılı", "has_exam": True, "year_level": 4},
            {"code": "BM405", "name": "ARAŞTIRMA PROBLEMLERİ", "instructor": "Dr. Öğr. Üyesi Elif Pınar HACIBEYİOĞLU", "students": 60, "duration": 30, "type": "proje", "has_exam": False, "year_level": 4},
            {"code": "BM407", "name": "EC COUNCIL SİBER GÜVENLİK", "instructor": "Dr. Öğr. Üyesi Mehmet KARA", "students": 30, "duration": 120, "type": "yazılı", "has_exam": True, "year_level": 4},
            {"code": "BM408", "name": "AKADEMİK İNGİLİZCE (ONLINE)", "instructor": "Öğr. Gör. Derya KAHYA", "students": 60, "duration": 60, "type": "yazılı", "has_exam": True, "year_level": 4},
            {"code": "BM410", "name": "SEKTÖR KAMPÜSTE - BULUT BİLİŞİM VE YAPAY ZEKA", "instructor": "Dr. Öğr. Üyesi Elif Pınar HACIBEYİOĞLU", "students": 30, "duration": 30, "type": "proje", "has_exam": False, "year_level": 4},
            {"code": "ING101", "name": "İNGİLİZCE", "instructor": "Öğr. Gör. Derya KAHYA", "students": 140, "duration": 60, "type": "yazılı", "has_exam": True, "year_level": 4},
            {"code": "SEC201", "name": "A.SEÇ. 2 - OTOMATA TEORİSİ", "instructor": "Dr. Öğr. Üyesi Yusuf Gürcan ŞAHİN", "students": 50, "duration": 90, "type": "yazılı", "has_exam": True, "year_level": 4},
            {"code": "SEC301", "name": "A.SEÇ. 3 - AKILLI SİSTEMLER", "instructor": "Dr. Öğr. Üyesi Ercan ÖLÇER", "students": 40, "duration": 90, "type": "yazılı", "has_exam": True, "year_level": 4},
            {"code": "SEC302", "name": "A.SEÇ. 3 - YENİLENEBİLİR ENERJİ SİSTEMLERİ", "instructor": "Dr. Öğr. Üyesi Yusuf Gürcan ŞAHİN", "students": 40, "duration": 90, "type": "yazılı", "has_exam": True, "year_level": 4},
            {"code": "USD403", "name": "USD 8 - MÜHENDİSLİKTE GÜNCEL KONULAR I", "instructor": "Dr. Öğr. Üyesi Elif Pınar HACIBEYİOĞLU", "students": 60, "duration": 60, "type": "yazılı", "has_exam": True, "year_level": 4},
            
            # Ortak/Seçmeli Dersler (year_level=None)
            {"code": "BM406", "name": "İŞ SAĞLIĞI VE GÜVENLİĞİ", "instructor": "Dr. Öğr. Üyesi Ahmet ŞEN", "students": 60, "duration": 90, "type": "yazılı", "has_exam": True, "year_level": None},
            {"code": "USD102", "name": "USD 2 - TÜKETİCİ PSİKOLOJİSİ", "instructor": "Öğr. Gör. Orkan KARABATAK", "students": 80, "duration": 60, "type": "yazılı", "has_exam": True, "year_level": None},
            {"code": "USD103", "name": "USD 3 - TEMEL SAĞLIK", "instructor": "Öğr. Gör. Burcu YEŞİLBAŞ", "students": 140, "duration": 60, "type": "yazılı", "has_exam": True, "year_level": None},
            {"code": "USD201", "name": "USD 2 - KARİYER PLANLAMA", "instructor": "Öğr. Gör. Kerem Can KIRIMCA", "students": 100, "duration": 60, "type": "yazılı", "has_exam": True, "year_level": None},
            {"code": "USD301", "name": "USD 3 - GİRİŞİMCİLİK VE İNOVASYON", "instructor": "Dr. Öğr. Üyesi Ahmet ŞEN", "students": 80, "duration": 60, "type": "yazılı", "has_exam": True, "year_level": None},
            {"code": "USD302", "name": "USD 3 - SAĞLIK PSİKOLOJİSİ", "instructor": "Öğr. Gör. Kerem Can KIRIMCA", "students": 80, "duration": 60, "type": "yazılı", "has_exam": True, "year_level": None},
            {"code": "USD401", "name": "USD 7 - GENEL KÜLTÜR VE EĞİTİM I", "instructor": "Arş. Gör. Candide ÖZTÜRK", "students": 60, "duration": 60, "type": "yazılı", "has_exam": True, "year_level": None},
            {"code": "USD402", "name": "USD 7 - SAĞLIK PSİKOLOJİSİ", "instructor": "Öğr. Gör. Kerem Can KIRIMCA", "students": 60, "duration": 60, "type": "yazılı", "has_exam": True, "year_level": None},
            {"code": "USD404", "name": "USD 8 - EKOLOJİ BİLGİSİ", "instructor": "Dr. Öğr. Üyesi Onur ALTINBAŞAK", "students": 60, "duration": 60, "type": "yazılı", "has_exam": True, "year_level": None},
            {"code": "USD405", "name": "USD 9 - TEMEL SAĞLIK", "instructor": "Öğr. Gör. Burcu YEŞİLBAŞ", "students": 60, "duration": 60, "type": "yazılı", "has_exam": True, "year_level": None},
            {"code": "USD406", "name": "USD 6 - SAĞLIK PSİKOLOJİSİ", "instructor": "Öğr. Gör. Kerem Can KIRIMCA", "students": 60, "duration": 60, "type": "yazılı", "has_exam": True, "year_level": None},
        ]
        
        for course_data in courses_data:
            instructor = instructors.get(course_data["instructor"])
            if instructor:
                course = Course(
                    code=course_data["code"],
                    name=course_data["name"],
                    department_id=dept1.id,
                    instructor_id=instructor.id,
                    student_count=course_data["students"],
                    exam_duration=course_data["duration"],
                    exam_type=course_data["type"],
                    has_exam=course_data.get("has_exam", True),
                    year_level=course_data.get("year_level")
                )
                db.session.add(course)
        
        db.session.commit()
        print(f"✓ {len(courses_data)} ders eklendi")
        
        # Örnek özel durumlar (bazı hocalar için)
        print("\nÖzel durumlar ekleniyor...")
        special_conditions_data = [
            {
                "instructor": "Dr. Öğr. Üyesi Fulya AKDENİZ",
                "unavailable_slots": [
                    {"day": "Monday", "start": "09:00", "end": "12:00"},  # Pazartesi sabah dersleri
                    {"day": "Wednesday", "start": "14:00", "end": "16:00"},  # Çarşamba öğleden sonra toplantı
                ],
                "notes": "Pazartesi sabahları ders, Çarşamba öğleden sonra bölüm toplantısı"
            },
            {
                "instructor": "Dr. Öğr. Üyesi Mehmet KARA",
                "unavailable_slots": [
                    {"day": "Saturday", "start": "00:00", "end": "23:59"},  # Cumartesi tüm gün
                    {"day": "Sunday", "start": "00:00", "end": "23:59"},  # Pazar tüm gün
                ],
                "notes": "Hafta sonları kampüste değilim"
            },
            {
                "instructor": "Dr. Öğr. Üyesi Ayşe DEMİR",
                "unavailable_slots": [
                    {"day": "Tuesday", "start": "09:00", "end": "11:00"},  # Salı sabah
                    {"day": "Thursday", "start": "15:00", "end": "17:00"},  # Perşembe öğleden sonra
                ],
                "notes": "Salı sabah laboratuvar dersi, Perşembe öğleden sonra fakülte kurulu"
            }
        ]
        
        for sc_data in special_conditions_data:
            instructor = instructors.get(sc_data["instructor"])
            if instructor:
                special_condition = SpecialCondition(
                    instructor_id=instructor.id,
                    unavailable_slots=sc_data["unavailable_slots"],
                    notes=sc_data["notes"]
                )
                db.session.add(special_condition)
        
        db.session.commit()
        print(f"✓ {len(special_conditions_data)} özel durum eklendi")
        
        print("\n" + "="*70)
        print("✅ VERİTABANI BAŞARIYLA BAŞLATILDI!")
        print("="*70)
        print("\n📋 YÜKLENEN VERİLER:")
        print(f"  • Fakülteler: 2")
        print(f"  • Bölümler: 3")
        print(f"  • Derslikler: 22")
        print(f"  • Öğretim Üyeleri: 17")
        print(f"  • Dersler: 40")
        print(f"  • Özel Durumlar: 3 (bazı hocalar için)")
        print("\n👤 VARSAYILAN KULLANICILAR:")
        print("  • Admin: admin / admin123")
        print("  • Bölüm Yetkilisi: dept_officer / dept123")
        print("  • Tüm Hocalar: [sicil_no] / hoca123")
        print("    Örnek: fa001 / hoca123 (Dr. Öğr. Üyesi Fulya AKDENİZ)")
        print("\n🚀 UYGULAMAYI BAŞLATMAK İÇİN:")
        print("  python app.py")
        print("\n🌐 TARAYICIDA AÇMAK İÇİN:")
        print("  http://localhost:5000")
        print("="*70)

if __name__ == '__main__':
    init_database()



