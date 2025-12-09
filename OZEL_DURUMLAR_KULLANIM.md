# 📅 Özel Durumlar - Kullanım Kılavuzu

## 🎯 Amaç
Öğretim üyelerinin **müsait OLMAYAN** gün ve saat aralıklarını belirleyerek sınav planlamasında bu kısıtlamaları dikkate almak.

## ✨ Özellikler

### 🔹 Gün + Saat Aralığı Birleşik Tanımlama
Her kısıtlama, **GÜN + SAAT ARALIĞI** olarak birlikte tanımlanır.

**Format:**
```
Gün: Pazartesi | Başlangıç: 09:00 | Bitiş: 12:00
```

### 🔹 Varsayılan Durum
- Özel durum **tanımlanmamışsa** → Hoca **TÜM GÜNLER ve SAATLERDE MÜSAİTTİR**
- Sayfa ilk açıldığında → **BOŞ** (hiçbir kısıtlama yok)
- "Zaman Aralığı Ekle" butonuna basarak eklenebilir

### 🔹 Dinamik Ekleme/Silme
- **➕ Zaman Aralığı Ekle:** Sınırsız aralık ekleyebilirsiniz
- **🗑️ Sil:** İstemediğiniz aralığı silebilirsiniz
- **Tüm aralıkları silip kaydetme:** Özel durum veritabanından silinir, hoca tamamen müsait olur

## 📋 Kullanım Adımları

### 1️⃣ Özel Durum Sayfasına Gitme
```
Sol Menü → Öğretim Üyeleri → [Bir hoca seçin] → Özel Durum butonu
```

### 2️⃣ İlk Aralık Ekleme
- **"➕ Zaman Aralığı Ekle"** butonuna tıklayın
- Açılan kartı doldurun:
  - **Gün:** Pazartesi, Salı, ... (Dropdown'dan seçin)
  - **Başlangıç Saati:** 09:00
  - **Bitiş Saati:** 12:00

### 3️⃣ Birden Fazla Aralık Ekleme
Her yeni aralık için tekrar "➕ Zaman Aralığı Ekle" butonuna basın.

### 4️⃣ Kaydetme
**"Kaydet"** butonuna basın. Sistem:
- Aralıklar varsa → JSON formatında kaydeder
- Aralık yoksa ve not boşsa → Özel durumu siler (tamamen müsait)

## 💡 Örnek Senaryolar

### Senaryo 1: Haftalık Ders Saatleri
```
Aralık 1: Pazartesi  09:00 - 12:00
Aralık 2: Çarşamba  09:00 - 12:00
Aralık 3: Cuma      14:00 - 16:00
```
**Anlamı:** Bu günlerde ve saatlerde sınav planlanmayacak.

### Senaryo 2: Toplantı Saatleri
```
Aralık 1: Salı      14:00 - 16:00  (Bölüm Toplantısı)
Aralık 2: Perşembe  15:00 - 17:00  (Fakülte Kurulu)
```

### Senaryo 3: Hafta Sonu Kapalı
```
Aralık 1: Cumartesi 00:00 - 23:59
Aralık 2: Pazar     00:00 - 23:59
```

### Senaryo 4: Tamamen Müsait
```
[Hiç aralık eklemeyin]
```
**Anlamı:** Hoca her gün ve her saatte sınava gelebilir.

## 🔍 Algoritma Mantığı

### ✅ Müsaitlik Kontrolü
```python
def is_available(exam_date, exam_time):
    for slot in unavailable_slots:
        if exam_date.day_name == slot.day:
            if slot.start <= exam_time < slot.end:
                return False  # Bu aralıkta müsait değil
    return True  # Müsait
```

### 📌 Örnek Kontrol
```
Kısıtlama: Pazartesi 09:00 - 12:00
Sınav Planı: Pazartesi 10:30

Kontrol:
- Gün eşleşiyor mu? ✅ (Pazartesi = Pazartesi)
- Saat aralıkta mı? ✅ (09:00 <= 10:30 < 12:00)
Sonuç: ❌ MÜSAIT DEĞİL
```

```
Kısıtlama: Pazartesi 09:00 - 12:00
Sınav Planı: Pazartesi 14:00

Kontrol:
- Gün eşleşiyor mu? ✅ (Pazartesi = Pazartesi)
- Saat aralıkta mı? ❌ (14:00, aralık dışında)
Sonuç: ✅ MÜSAİT
```

## 💾 Veri Formatı (JSON)

### Veritabanında Saklanan Format
```json
[
  {
    "day": "Monday",
    "start": "09:00",
    "end": "12:00"
  },
  {
    "day": "Wednesday",
    "start": "14:00",
    "end": "16:00"
  }
]
```

### Gün İsimleri (İngilizce)
```
Monday    → Pazartesi
Tuesday   → Salı
Wednesday → Çarşamba
Thursday  → Perşembe
Friday    → Cuma
Saturday  → Cumartesi
Sunday    → Pazar
```

## 🚀 Kullanım İpuçları

### ✔️ Önerilen Kullanım
- **Düzenli ders saatlerinizi** ekleyin (haftalık tekrar eden saatler)
- **Sabit toplantı saatlerinizi** ekleyin
- **Belirli bir gün tamamen müsait değilseniz** 00:00 - 23:59 aralığı kullanın

### ❌ Kaçınılması Gerekenler
- **Her saati ayrı aralık olarak eklemeyin:** 09:00-10:00, 10:00-11:00 yerine → 09:00-11:00
- **Gereksiz kısıtlama eklemeyin:** Eğer haftanın çoğu günü müsait değilseniz, müsait olduğunuz günleri düşünüp kısıtlamaları ona göre ayarlayın

## 🔧 Teknik Detaylar

### Model: `SpecialCondition`
```python
class SpecialCondition(db.Model):
    id: int
    instructor_id: int
    unavailable_slots: JSON  # [{"day": "...", "start": "...", "end": "..."}]
    notes: Text
    created_at: datetime
```

### İlişkiler
```
Instructor (1) ←→ (0..1) SpecialCondition
```
Bir hocanın en fazla 1 özel durum kaydı olabilir (içinde sınırsız aralık).

### Scheduler Entegrasyonu
Sınav planlama algoritması (`utils/scheduler.py`):
1. Her dersin hocastını kontrol eder
2. Hocanın `SpecialCondition` kaydını alır
3. Önerilen tarih+saatte `is_available()` metodunu çağırır
4. Eğer müsait değilse, o zaman dilimini atlar

## 📞 Destek

Herhangi bir sorun için:
- **Kod:** `models.py`, `routes/instructors.py`, `utils/scheduler.py`
- **Template:** `templates/instructors/special_conditions.html`
- **Algoritma:** `SpecialCondition.is_available()` metodu

---

**Son Güncelleme:** Aralık 2025  
**Versiyon:** 2.0 (Gün + Saat birleşik sistem)

