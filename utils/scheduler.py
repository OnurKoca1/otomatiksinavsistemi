from datetime import datetime, timedelta, time
from models import Course, Classroom, SpecialCondition, StudentCourse, db
from config import Config
from typing import List, Dict, Tuple, Optional, Set
import random

class ExamScheduler:
    """
    CSP (Constraint Satisfaction Problem) tabanlı sınav programı oluşturucu
    
    Bu algoritma sınav programlama problemini klasik bir CSP problemi olarak ele alır:
    
    📊 CSP TANIMI:
    - Variables (Değişkenler): Her ders bir değişken
    - Domain (Alan): Her ders için olası (tarih, saat, derslik) kombinasyonları
    - Constraints (Kısıtlamalar): Tüm kısıtlama kuralları
    
    🎯 HEURISTIC'LER:
    1. MRV (Minimum Remaining Values): En az seçeneği olan dersi önce planla
    2. Degree Heuristic: En çok kısıtlama içeren dersi önce planla
    3. Least Constraining Value: En az kısıtlama yaratan slot/derslik seç
    4. Randomization: Doğal dağılım için rastgele faktörler
    
    🔄 BACKTRACKING:
    - Forward Checking ile erken başarısızlık tespiti
    - Constraint Propagation
    - Intelligent backtracking
    
    ✅ KISITLAMALAR:
    1. Bir ders için birden fazla sınav saati atanamaz
    2. Bir derslikte aynı anda birden fazla sınav yapılamaz
    3. Bir öğrencinin aynı saatte iki sınavı olamaz
    4. Sınav, derslik kapasitesinden fazla öğrenciye atanamaz
    5. Hoca yalnızca müsait olduğu günlerde sınava girebilir
    6. Belirtilen sınav süresi dışında zaman planlaması yapılamaz
    """
    
    def __init__(self, courses, classrooms, start_date, end_date, excluded_days=None):
        self.courses = courses
        self.classrooms = classrooms
        self.start_date = start_date
        self.end_date = end_date
        self.excluded_days = set(excluded_days) if excluded_days else set()  # 0=Pazartesi, 6=Pazar
        
        # CSP yapıları
        self.variables = courses  # Her ders bir değişken
        self.domains = {}  # Her ders için olası (date, time, classroom) kombinasyonları
        self.assignment = {}  # Mevcut atamalar: course_id -> (date, time, classroom_id)
        self.unassigned = []
        
        # Zaman slotları
        self.time_slots = self._generate_time_slots()
        self.all_dates = self._generate_dates()
        
        # Performans için cache
        self._conflict_cache = {}
        self._domain_cache = {}
        
    def _generate_time_slots(self) -> List[time]:
        """Tüm olası zaman slotlarını oluştur"""
        slots = []
        for hour in range(Config.EXAM_START_HOUR, Config.EXAM_END_HOUR + 1):
            for minute in [0, 15, 30, 45]:
                if hour == Config.EXAM_END_HOUR and minute > 0:
                    break
                slots.append(time(hour, minute))
        return slots
    
    def _generate_dates(self) -> List:
        """Tüm olası tarihleri oluştur (hariç tutulan günler filtrelenir)"""
        dates = []
        current = self.start_date
        while current <= self.end_date:
            # weekday() 0=Pazartesi, 6=Pazar döner
            day_of_week = current.weekday()
            if day_of_week not in self.excluded_days:
                dates.append(current)
            current += timedelta(days=1)
        return dates
    
    def generate_schedule(self):
        """
        Ana CSP çözücü - Backtracking ile sınav programı oluştur
        
        Returns:
            dict: Başarı durumu, program ve istatistikler
        """
        try:
            print("\n🔄 CSP Algoritması Başlatılıyor...")
            print(f"📚 Toplam Ders Sayısı: {len(self.variables)}")
            print(f"📅 Tarih Aralığı: {self.start_date} - {self.end_date}")
            print(f"🏫 Derslik Sayısı: {len(self.classrooms)}")
            if self.excluded_days:
                day_names = ['Pazartesi', 'Salı', 'Çarşamba', 'Perşembe', 'Cuma', 'Cumartesi', 'Pazar']
                excluded_names = [day_names[d] for d in sorted(self.excluded_days)]
                print(f"🚫 Hariç Tutulan Günler: {', '.join(excluded_names)}")
            print(f"📆 Kullanılabilir Gün Sayısı: {len(self.all_dates)}")
            
            # 1. Domain'leri başlat (her ders için olası kombinasyonlar)
            print("\n⚙️  Domain'ler oluşturuluyor...")
            self._initialize_domains()
            
            # 2. Domain'leri kısıtlamalara göre filtrele
            print("🔍 Domain'ler filtreleniyor...")
            self._filter_domains()
                        
            # Domain istatistikleri
            avg_domain_size = sum(len(d) for d in self.domains.values()) / len(self.domains) if self.domains else 0
            print(f"📊 Ortalama domain büyüklüğü: {avg_domain_size:.1f} seçenek/ders")
            
            # 3. CSP'yi çöz (Backtracking)
            print("\n🎯 Backtracking ile planlama başlıyor...")
            success = self._backtrack()
            
            if success:
                # Başarılı - assignment'ı schedule formatına çevir
                schedule = self._assignment_to_schedule()
                print(f"\n✅ BAŞARILI! {len(schedule)} sınav planlandı")
                return {
                    'success': True,
                    'schedule': schedule,
                    'unassigned': 0,
                    'message': f'{len(schedule)} sınav başarıyla planlandı (CSP algoritması)'
                }
            else:
                # Başarısız - planlanabilenleri kaydet
                schedule = self._assignment_to_schedule()
                unassigned_count = len(self.variables) - len(schedule)
                print(f"\n⚠️  KISMİ BAŞARI: {len(schedule)} sınav planlandı, {unassigned_count} ders planlanamadı")
                return {
                    'success': False,
                    'schedule': schedule,
                    'unassigned': unassigned_count,
                    'message': f'{len(schedule)} sınav planlandı, {unassigned_count} ders planlanamadı (CSP)'
                }
        
        except Exception as e:
            print(f"\n❌ HATA: {str(e)}")
            return {
                'success': False,
                'schedule': [],
                'unassigned': len(self.variables),
                'message': f'Planlama hatası: {str(e)}'
            }
    
    def _initialize_domains(self):
        """Her ders için başlangıç domain'ini oluştur"""
        for course in self.variables:
            domain = []
            for date in self.all_dates:
                for start_time in self.time_slots:
                    # Sınav süresi kontrolü
                    end_time = self._calculate_end_time(start_time, course.exam_duration)
                    if end_time.hour > Config.EXAM_END_HOUR or (end_time.hour == Config.EXAM_END_HOUR and end_time.minute > 0):
                        continue
                    
                    # Her derslik için kontrol
                    for classroom in self.classrooms:
                        if classroom.capacity >= course.student_count:
                            domain.append((date, start_time, end_time, classroom.id))
            
            self.domains[course.id] = domain
    
    def _filter_domains(self):
        """Domain'leri kısıtlamalara göre filtrele (Forward Checking)"""
        for course in self.variables:
            filtered_domain = []
            for (date, start_time, end_time, classroom_id) in self.domains[course.id]:
                # Hoca müsaitliği kontrolü
                if not self._is_instructor_available(course, date, start_time):
                    continue
                
                # Derslik müsaitliği (sadece kendisi için)
                if not self.classrooms or not any(c.id == classroom_id for c in self.classrooms):
                    continue
                
                filtered_domain.append((date, start_time, end_time, classroom_id))
            
            self.domains[course.id] = filtered_domain
    
    def _backtrack(self) -> bool:
        """
        Backtracking algoritması - Recursive CSP çözücü
        
        Returns:
            bool: Tüm dersler atandıysa True, yoksa False
        """
        # Tüm dersler atandı mı?
        if len(self.assignment) == len(self.variables):
            return True
        
        # Heuristic: Bir sonraki atanacak dersi seç (MRV + Degree)
        course = self._select_unassigned_variable()
        
        if course is None:
            return False
        
        # Domain boş mu kontrol et
        if course.id not in self.domains or not self.domains[course.id]:
            return False
        
        # Heuristic: Value ordering (Least Constraining Value)
        ordered_values = self._order_domain_values(course)
        
        for value in ordered_values:
            date, start_time, end_time, classroom_id = value
            
            # Bu atama consistent mi?
            if self._is_consistent(course, date, start_time, end_time, classroom_id):
                # Atamayı yap
                self.assignment[course.id] = (date, start_time, end_time, classroom_id)
                
                # Forward checking: Domain'leri güncelle
                removed = self._forward_check(course, date, start_time, end_time, classroom_id)
                
                # Recursive backtrack
                result = self._backtrack()
                
                if result:
                    return True
                
                # Backtrack: Atamayı geri al
                del self.assignment[course.id]
                self._restore_domains(removed)
        
        return False
    
    def _select_unassigned_variable(self):
        """
        MRV (Minimum Remaining Values) + Degree Heuristic
        En az seçeneği olan ve en çok kısıtlamaya sahip dersi seç
        """
        unassigned = [c for c in self.variables if c.id not in self.assignment]
        
        if not unassigned:
            return None
        
        # MRV: En az domain'e sahip olanı bul
        min_domain_size = min(len(self.domains.get(c.id, [])) for c in unassigned)
        mrv_candidates = [c for c in unassigned if len(self.domains.get(c.id, [])) == min_domain_size]
        
        if len(mrv_candidates) == 1:
            return mrv_candidates[0]
        
        # Degree Heuristic: En çok kısıtlamaya sahip olanı seç
        # (Öğrenci sayısı fazla olan, çünkü daha az dersliğe sığar)
        return max(mrv_candidates, key=lambda c: (c.student_count, -c.exam_duration))
    
    def _order_domain_values(self, course):
        """
        Least Constraining Value Heuristic
        En az kısıtlama yaratan değerleri önce dene
        
        Sıralama kriterleri:
        1. En az yoğun günler öncelikli
        2. Derslik verimliliği (büyük derslikler büyük sınıflar için)
        3. Rastgele karışım (doğal dağılım için)
        """
        domain = self.domains.get(course.id, [])
        
        if not domain:
            return []
        
        # Her value için bir score hesapla
        value_scores = []
        for value in domain:
            date, start_time, end_time, classroom_id = value
            score = self._calculate_value_score(date, start_time, classroom_id, course)
            value_scores.append((value, score))
        
        # Score'a göre sırala (küçükten büyüğe, en az kısıtlayıcı önce)
        value_scores.sort(key=lambda x: x[1])
        
        # Rastgelelik ekle: Her score grubu içinde karıştır
        # Böylece benzer değerdeki seçenekler rastgele seçilir
        result = []
        score_groups = {}
        
        for value, score in value_scores:
            score_int = int(score)  # Skoru tam sayıya yuvarla
            if score_int not in score_groups:
                score_groups[score_int] = []
            score_groups[score_int].append(value)
        
        # Her grubu karıştır ve sırayla ekle
        for score in sorted(score_groups.keys()):
            group = score_groups[score]
            random.shuffle(group)  # Rastgele karıştır
            result.extend(group)
        
        return result
    
    def _calculate_value_score(self, date, start_time, classroom_id, course) -> float:
        """
        Bir value'nun ne kadar kısıtlayıcı olduğunu hesapla
        Düşük score = daha az kısıtlayıcı (tercih edilir)
        """
        score = 0.0
        
        # 1. O gündeki sınav yoğunluğu (az yoğun günler tercih edilir)
        exams_on_date = sum(1 for v in self.assignment.values() if v[0] == date)
        score += exams_on_date * 10
        
        # 2. Derslik büyüklüğü (büyük derslikler daha kısıtlayıcı, küçük dersler için rezerve et)
        classroom = next((c for c in self.classrooms if c.id == classroom_id), None)
        if classroom:
            # Kapasite oranı: daha büyük derslik = daha yüksek score
            capacity_ratio = (classroom.capacity - course.student_count) / classroom.capacity
            score += capacity_ratio * 5
        
        # 3. Rastgele faktör (aynı score'larda doğal varyasyon için)
        score += random.uniform(0, 2)
        
        return score
    
    def _is_consistent(self, course, date, start_time, end_time, classroom_id) -> bool:
        """
        Bu atama mevcut assignment ile consistent mi?
        Tüm kısıtlamaları kontrol et
        """
        # Daha önceki atamalarla çakışma kontrolü
        for assigned_course_id, (assigned_date, assigned_start, assigned_end, assigned_classroom) in self.assignment.items():
            assigned_course = next((c for c in self.variables if c.id == assigned_course_id), None)
            if not assigned_course:
                continue
            
            # Aynı gün mü?
            if assigned_date != date:
                continue
            
            # Zaman çakışması var mı?
            if not (end_time <= assigned_start or start_time >= assigned_end):
                # KISITLAMA 2: Aynı derslikte çakışma
                if assigned_classroom == classroom_id:
                    return False
                
                # KISITLAMA 3: Öğrenci çakışması (aynı bölüm)
                if self._check_student_conflict(course, assigned_course):
                    return False
                
                # KISITLAMA 5: Hoca çakışması
                if course.instructor_id == assigned_course.instructor_id:
                    return False
        
        return True
    
    def _check_student_conflict(self, course1, course2) -> bool:
        """
        İki ders arasında öğrenci çakışması var mı?
        
        Mantık:
        1. Aynı sınıf seviyesi (year_level) dersleri çakışır
        2. NULL (ortak/seçmeli) dersler TÜM sınıflarla çakışır
        3. Farklı sınıf seviyeleri çakışmaz
        """
        # Sınıf seviyesi kontrolü
        year1 = course1.year_level
        year2 = course2.year_level
        
        # Eğer ikisi de aynı sınıf seviyesinde -> ÇAKIŞIR
        if year1 is not None and year2 is not None and year1 == year2:
            return True
        
        # Eğer biri NULL (ortak/seçmeli) ise -> TÜM SINIFL ARLA ÇAKIŞIR
        if year1 is None or year2 is None:
            return True
        
        # Farklı sınıf seviyeleri -> ÇAKIŞMAZ
        if year1 != year2:
            return False
        
        # Ek kontrol: Aynı bölümün dersleri mi?
        if hasattr(course1, 'departments') and hasattr(course2, 'departments'):
            dept1_ids = set(d.id for d in course1.departments)
            dept2_ids = set(d.id for d in course2.departments)
            if dept1_ids & dept2_ids:  # Kesişim var mı?
                return True
        
        # Gelişmiş kontrol: Gerçek öğrenci kayıtları
        try:
            common = db.session.query(StudentCourse).filter(
                StudentCourse.course_id == course1.id
                        ).filter(
                            StudentCourse.student_id.in_(
                                db.session.query(StudentCourse.student_id).filter(
                        StudentCourse.course_id == course2.id
                                )
                            )
                        ).first()
            return common is not None
        except:
            return False
    
    def _forward_check(self, course, date, start_time, end_time, classroom_id) -> Dict:
        """
        Forward Checking: Bu atamadan etkilenen domain'leri güncelle
        
        Returns:
            dict: Geri alınabilmesi için silinen değerler
        """
        removed = {}
        
        for other_course in self.variables:
            if other_course.id in self.assignment or other_course.id == course.id:
                continue
            
            to_remove = []
            for value in self.domains.get(other_course.id, []):
                other_date, other_start, other_end, other_classroom = value
                
                # Aynı gün mü?
                if other_date != date:
                    continue
                
                # Zaman çakışması var mı?
                if not (other_end <= start_time or other_start >= end_time):
                    # Aynı derslik mi?
                    if other_classroom == classroom_id:
                        to_remove.append(value)
                        continue
                    
                    # Öğrenci çakışması var mı?
                    if self._check_student_conflict(course, other_course):
                        to_remove.append(value)
                        continue
                    
                    # Hoca çakışması var mı?
                    if course.instructor_id == other_course.instructor_id:
                        to_remove.append(value)
                        continue
            
            if to_remove:
                removed[other_course.id] = to_remove
                for val in to_remove:
                    if val in self.domains[other_course.id]:
                        self.domains[other_course.id].remove(val)
        
        return removed
    
    def _restore_domains(self, removed: Dict):
        """Forward checking'de silinen değerleri geri ekle"""
        for course_id, values in removed.items():
            if course_id in self.domains:
                self.domains[course_id].extend(values)
    
    def _is_instructor_available(self, course, check_date, check_time) -> bool:
        """Hoca belirli bir tarihte ve saatte müsait mi?"""
        instructor = course.instructor
        if not instructor:
            return True
        
        special_condition = instructor.special_conditions
        if not special_condition:
            return True
        
        return special_condition.is_available(check_date, check_time)
    
    def _calculate_end_time(self, start_time, duration_minutes):
        """Bitiş zamanını hesapla"""
        start_datetime = datetime.combine(datetime.today(), start_time)
        end_datetime = start_datetime + timedelta(minutes=duration_minutes)
        return end_datetime.time()
    
    def _assignment_to_schedule(self) -> List[Dict]:
        """Assignment'ı schedule formatına çevir"""
        schedule = []
        for course_id, (date, start_time, end_time, classroom_id) in self.assignment.items():
            schedule.append({
                'course_id': course_id,
                'date': date,
                'time': start_time,
                'end_time': end_time,
                'classroom_id': classroom_id
            })
        return schedule
