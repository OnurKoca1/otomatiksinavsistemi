from datetime import datetime, timedelta, time
from models import Course, Classroom, SpecialCondition, StudentCourse, db
from config import Config
from sqlalchemy import and_

class ExamScheduler:
    """
    Sınav programı oluşturucu sınıfı
    
    Bu algoritma aşağıdaki TÜM kısıtlamalara uygun planlama yapar:
    
    ✅ KISITLAMA 1: Bir ders için birden fazla sınav saati atanamaz
       → _check_conflicts() içinde kontrol edilir
    
    ✅ KISITLAMA 2: Bir derslikte aynı anda birden fazla sınav yapılamaz
       → _is_classroom_available() ve _check_conflicts() içinde kontrol edilir
    
    ✅ KISITLAMA 3: Bir öğrencinin aynı saatte iki sınavı olamaz
       → İki seviyeli kontrol:
         - Temel: Aynı bölümün dersleri aynı saate planlanmaz
         - Gelişmiş: StudentCourse tablosundan gerçek öğrenci çakışması kontrolü
    
    ✅ KISITLAMA 4: Sınav, derslik kapasitesinden fazla öğrenciye atanamaz
       → _find_available_classroom() içinde classroom.capacity >= student_count kontrolü
    
    ✅ KISITLAMA 5: Hoca yalnızca müsait olduğu günlerde sınava girebilir
       → _is_instructor_available() içinde SpecialCondition kontrolü
    
    ✅ KISITLAMA 6: Belirtilen sınav süresi dışında zaman planlaması yapılamaz
       → generate_schedule() içinde exam_duration kullanılarak bitiş saati hesaplanır
    
    Algoritma Stratejisi:
    - Dersleri öğrenci sayısına göre büyükten küçüğe sıralar
    - SINIF SEVİYESİNE GÖRE DENGELİ DAĞILIM (YENI!):
      * Her sınıf seviyesi için ayrı gün sayacı tutar
      * 1. sınıf derslerini haftaya yayar
      * 2. sınıf derslerini haftaya yayar
      * 3. ve 4. sınıf derslerini de aynı şekilde dağıtır
      * Örnek: Tüm 1. sınıf sınavları Pazartesi'ye yığılmaz
    - Her dersi, o sınıf seviyesi için en az yoğun güne yerleştir
    - Tüm kısıtlamaları kontrol ederek uygun slot bulur
    """
    
    def __init__(self, courses, classrooms, start_date, end_date):
        self.courses = courses
        self.classrooms = classrooms
        self.start_date = start_date
        self.end_date = end_date
        self.schedule = []
        self.unassigned = []
        
        # Zaman slotları (9:00 - 17:00 arası, 15 dakika aralıklarla)
        self.time_slots = []
        for hour in range(Config.EXAM_START_HOUR, Config.EXAM_END_HOUR + 1):
            for minute in [0, 15, 30, 45]:
                if hour == Config.EXAM_END_HOUR and minute > 0:
                    break
                self.time_slots.append(time(hour, minute))
    
    def generate_schedule(self):
        """Ana planlama fonksiyonu - Sınıf seviyesine göre dengeli dağıtım"""
        try:
            # Dersleri öğrenci sayısına göre sırala (büyükten küçüğe)
            sorted_courses = sorted(self.courses, key=lambda c: c.student_count, reverse=True)
            
            # Tüm günleri listeye al
            all_dates = []
            current = self.start_date
            while current <= self.end_date:
                all_dates.append(current)
                current += timedelta(days=1)
            
            # Her gün için genel sınav sayacı
            exams_per_day = {date: 0 for date in all_dates}
            
            # Her sınıf seviyesi için günlük sınav sayacı (YENI!)
            # Örnek: {1: {Pazartesi: 2, Salı: 1, ...}, 2: {...}, ...}
            exams_per_grade_per_day = {
                grade: {date: 0 for date in all_dates} 
                for grade in [1, 2, 3, 4]
            }
            
            for course in sorted_courses:
                assigned = False
                
                # Bu dersin hangi sınıflara ait olduğunu al
                course_grades = course.get_grade_levels()
                
                # Günleri bu dersin sınıf seviyeleri için en az yoğun olandan başlayarak sırala
                def get_grade_load(date):
                    """Bu tarihte, dersin sınıf seviyelerindeki toplam yük"""
                    total_load = 0
                    for grade in course_grades:
                        total_load += exams_per_grade_per_day[grade][date]
                    return total_load
                
                sorted_dates = sorted(all_dates, key=lambda d: (get_grade_load(d), exams_per_day[d]))
                
                for current_date in sorted_dates:
                    if assigned:
                        break
                    
                    # Günde maksimum sınav sayısını kontrol et
                    if exams_per_day[current_date] >= len(self.time_slots) // 2:
                        continue
                    
                    # Bu sınıf seviyesi için günde çok fazla sınav var mı kontrol et
                    max_grade_exams_today = max(exams_per_grade_per_day[g][current_date] for g in course_grades)
                    if max_grade_exams_today >= 4:  # Bir sınıf için günde max 4 sınav
                        continue
                    
                    # Her zaman slotu için deneme
                    for exam_time in self.time_slots:
                        # Hoca bu saatte müsait mi kontrol et
                        if not self._is_instructor_available(course, current_date, exam_time):
                            continue  # Bu saatte müsait değil, diğer saate geç
                        
                        end_time = self._calculate_end_time(exam_time, course.exam_duration)
                        
                        # Zaman aralığı kontrolü
                        if end_time.hour > Config.EXAM_END_HOUR or (end_time.hour == Config.EXAM_END_HOUR and end_time.minute > 0):
                            continue
                        
                        # Derslik bulma
                        classroom = self._find_available_classroom(course, current_date, exam_time, end_time)
                        
                        if classroom:
                            # Çakışma kontrolü
                            if self._check_conflicts(course, current_date, exam_time, end_time, classroom['id']):
                                continue
                            
                            # Planlamayı ekle
                            self.schedule.append({
                                'course_id': course.id,
                                'date': current_date,
                                'time': exam_time,
                                'end_time': end_time,
                                'classroom_id': classroom['id']
                            })
                            
                            # Gün sayacını artır
                            exams_per_day[current_date] += 1
                            
                            # Her sınıf seviyesi için sayacı artır (YENI!)
                            for grade in course_grades:
                                exams_per_grade_per_day[grade][current_date] += 1
                            
                            assigned = True
                            break
                
                if not assigned:
                    self.unassigned.append(course.id)
            
            return {
                'success': True,
                'schedule': self.schedule,
                'unassigned': len(self.unassigned),
                'message': f'{len(self.schedule)} sınav planlandı, {len(self.unassigned)} ders planlanamadı.'
            }
        
        except Exception as e:
            return {
                'success': False,
                'schedule': [],
                'unassigned': len(self.unassigned),
                'message': str(e)
            }
    
    def _is_instructor_available(self, course, check_date, check_time):
        """
        Hoca belirli bir tarihte ve saatte müsait mi?
        
        Args:
            course: Course object
            check_date: Kontrol edilecek tarih
            check_time: Kontrol edilecek saat
        
        Returns:
            bool: True ise müsait, False ise müsait değil
        """
        instructor = course.instructor
        if not instructor:
            return True  # Hoca yoksa varsayılan olarak müsait
        
        special_condition = instructor.special_conditions
        if not special_condition:
            return True  # Özel durum yoksa varsayılan olarak müsait
        
        # Gün + Saat kontrolü (birlikte)
        return special_condition.is_available(check_date, check_time)
    
    def _calculate_end_time(self, start_time, duration_minutes):
        """Bitiş zamanını hesapla"""
        start_datetime = datetime.combine(datetime.today(), start_time)
        end_datetime = start_datetime + timedelta(minutes=duration_minutes)
        return end_datetime.time()
    
    def _find_available_classroom(self, course, exam_date, exam_time, end_time):
        """Uygun derslik bul"""
        # Önce tek derslik yeterli mi kontrol et
        for classroom in self.classrooms:
            if classroom.capacity >= course.student_count:
                if self._is_classroom_available(classroom.id, exam_date, exam_time, end_time):
                    return {'id': classroom.id, 'capacity': classroom.capacity, 'combined': False}
        
        # Tek derslik yeterli değilse, birleştirilmiş derslikler dene
        # (Bu özellik daha gelişmiş bir algoritma gerektirir)
        # Şimdilik None döndür
        return None
    
    def _is_classroom_available(self, classroom_id, exam_date, exam_time, end_time):
        """Derslik belirli bir zaman diliminde müsait mi?"""
        # Mevcut planlamada kontrol et
        for scheduled in self.schedule:
            if (scheduled['classroom_id'] == classroom_id and 
                scheduled['date'] == exam_date):
                # Zaman çakışması kontrolü
                if not (end_time <= scheduled['time'] or exam_time >= scheduled['end_time']):
                    return False
        
        return True
    
    def _check_conflicts(self, course, exam_date, exam_time, end_time, classroom_id):
        """
        Çakışma kontrolü - TÜM kısıtlamaları kontrol eder
        
        Kontrol edilen kısıtlamalar:
        1. Bir ders için birden fazla sınav saati atanamaz
        2. Bir derslikte aynı anda birden fazla sınav yapılamaz
        3. Bir öğrencinin aynı saatte iki sınavı olamaz
        4. Hoca aynı anda iki sınavda olamaz
        """
        
        # KISITLAMA 1: Aynı ders için başka bir sınav var mı?
        for scheduled in self.schedule:
            if scheduled['course_id'] == course.id:
                return True  # Bu ders zaten planlanmış
        
        # KISITLAMA 2: Aynı derslikte aynı anda başka sınav var mı?
        for scheduled in self.schedule:
            if (scheduled['classroom_id'] == classroom_id and 
                scheduled['date'] == exam_date):
                # Zaman çakışması kontrolü
                if not (end_time <= scheduled['time'] or exam_time >= scheduled['end_time']):
                    return True  # Derslik dolu
        
        # KISITLAMA 3: Öğrenci çakışması kontrolü
        # Aynı bölümün derslerini aynı saate koyma (temel kontrol)
        for scheduled in self.schedule:
            if scheduled['date'] == exam_date:
                # Zaman çakışması var mı?
                if not (end_time <= scheduled['time'] or exam_time >= scheduled['end_time']):
                    # Aynı bölümden mi?
                    scheduled_course = next((c for c in self.courses if c.id == scheduled['course_id']), None)
                    if scheduled_course and scheduled_course.department_id == course.department_id:
                        return True  # Aynı bölüm öğrencileri çakışır
        
        # KISITLAMA 3 (Gelişmiş): StudentCourse tablosundan gerçek öğrenci çakışması kontrolü
        # Not: Bu kontrol veritabanı sorgusu gerektirir, performans için opsiyonel
        try:
            for scheduled in self.schedule:
                if scheduled['date'] == exam_date:
                    # Zaman çakışması var mı?
                    if not (end_time <= scheduled['time'] or exam_time >= scheduled['end_time']):
                        # İki dersi de alan ortak öğrenci var mı?
                        # Bu sorgu StudentCourse tablosunda ortak öğrenci arar
                        common_students = db.session.query(StudentCourse).filter(
                            StudentCourse.course_id == course.id
                        ).filter(
                            StudentCourse.student_id.in_(
                                db.session.query(StudentCourse.student_id).filter(
                                    StudentCourse.course_id == scheduled['course_id']
                                )
                            )
                        ).first()
                        
                        if common_students:
                            return True  # Ortak öğrenci var, çakışma!
        except:
            # Veritabanı hatası durumunda temel kontrole devam et
            pass
        
        # KISITLAMA 5: Aynı hoca için çakışma kontrolü
        # Hoca aynı anda iki sınavda gözetmenlik yapamaz
        for scheduled in self.schedule:
            if scheduled['date'] == exam_date:
                # Zaman çakışması var mı?
                if not (end_time <= scheduled['time'] or exam_time >= scheduled['end_time']):
                    # Aynı hoca mı?
                    scheduled_course = next((c for c in self.courses if c.id == scheduled['course_id']), None)
                    if scheduled_course and scheduled_course.instructor_id == course.instructor_id:
                        return True  # Hoca çakışması
        
        return False  # Çakışma yok, uygun





