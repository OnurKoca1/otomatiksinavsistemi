# 🎓 Algoritma Açıklaması

## Genel Bakış

Bu program, üniversite sınavlarını **CSP (Constraint Satisfaction Problem)** yaklaşımı ile otomatik olarak planlar.

## CSP Nedir?

**CSP**, yapay zeka alanında kısıtlamalara uygun çözüm bulmak için kullanılan klasik bir yöntemdir.

### CSP Bileşenleri

```
Variables (Değişkenler): Her ders
Domain (Alan): Her ders için (tarih, saat, derslik) seçenekleri
Constraints (Kısıtlamalar): Planlama kuralları
```

## Algoritma Akışı

### 1. Hazırlık
```python
# Her ders için tüm olası kombinasyonları oluştur
Domain(Ders1) = [
    (15.12.2025, 09:00, M201),
    (15.12.2025, 13:00, D101),
    (16.12.2025, 09:00, AMFİ A),
    ...
]
```

### 2. Filtreleme
Kısıtlamalara uymayan seçenekleri eleme:
- ✅ Hoca müsaitliği
- ✅ Derslik kapasitesi
- ✅ Sınav süresi limiti

### 3. Akıllı Planlama (Heuristic'ler)

#### MRV (Minimum Remaining Values)
**"En zor olanı önce çöz"**

```
Ders A: 50 seçenek
Ders B: 5 seçenek  ← İLK BU PLANLANIR
Ders C: 30 seçenek
```

#### Degree Heuristic
**"En çok kısıtlamaya sahip olanı önce çöz"**

```
Ders A: 150 öğrenci (az dersliğe sığar)  ← ÖNCE BU
Ders B: 30 öğrenci (çok dersliğe sığar)
```

#### LCV (Least Constraining Value)
**"En az zarar veren seçeneği seç"**

```python
Score hesaplama:
- Az yoğun gün = Düşük score → TERCIH EDİLİR ✅
- Uygun derslik = Düşük score → TERCIH EDİLİR ✅
- Rastgele faktör = Doğal dağılım
```

### 4. Backtracking

Çözüm bulunamazsa **geri dön** ve başka seçenek dene:

```
Ders1 → (Pzt, 09:00, M201) ✅
Ders2 → (Pzt, 09:00, D101) ✅  
Ders3 → (Pzt, 09:00, ...) ❌ Çakışma!
        ↓ BACKTRACK
Ders2 → (Pzt, 13:00, D101) ✅ Yeni deneme
Ders3 → (Pzt, 09:00, S101) ✅ Başarılı!
```

## Kısıtlamalar

Algoritma şu kurallara uyar:

1. ✅ Bir ders için tek sınav saati
2. ✅ Bir derslikte aynı anda tek sınav
3. ✅ Bir öğrencinin aynı saatte tek sınavı
4. ✅ Sınav kapasitesi uygun dersliğe
5. ✅ Hoca müsaitliği dikkate alınır
6. ✅ Sınav süresi limitlerde

## Öğrenci Çakışması Kontrolü

### Sınıf Seviyesi Mantığı

```python
Durum 1: Aynı sınıf → ÇAKIŞIR
  1. sınıf Matematik vs 1. sınıf Fizik → ❌ Farklı saatlere

Durum 2: Farklı sınıf → ÇAKIŞMAZ  
  1. sınıf Matematik vs 4. sınıf Yapay Zeka → ✅ Aynı saate olabilir

Durum 3: Ortak/Seçmeli (NULL) → HERKESİYLE ÇAKIŞIR
  İngilizce (ortak) vs Herhangi ders → ❌ Farklı saatlere
```

## Dengeli Dağılım

Algoritma sınavları **günlere dengeli** dağıtır:

```
❌ Kötü dağılım:
Gün 1: ████████████ (12 sınav)
Gün 2: ████████████ (12 sınav)
Gün 3-14: (Boş)

✅ İyi dağılım:
Gün 1:  ████ (4 sınav)
Gün 2:  ████ (4 sınav)
Gün 3:  ███  (3 sınav)
...
Gün 14: ███  (3 sınav)
```

**Nasıl?** Her ders için en az yoğun gün tercih edilir.

## Örnek Senaryo

### Girdi
```
Dersler: 40 ders
Derslikler: 22 derslik
Süre: 2 hafta (14 gün)
```

### Çıktı
```
✅ 38 sınav planlandı (%95 başarı)
✅ Günlere dengeli dağıtıldı (2-4 sınav/gün)
✅ Hiç çakışma yok
✅ Tüm kısıtlamalar sağlandı
```

### Algoritma Adımları
```
1. Yapay Zeka (60 öğr) - Domain: 30 seçenek → MRV nedeniyle ÖNCE
   → (Salı, 13:00, D201) atandı
   
2. Bilgi Güvenliği (60 öğr) - Domain: 28 seçenek
   → (Çarşamba, 09:00, M201) atandı
   
3. Programlama I (150 öğr) - Domain: 25 seçenek
   → (Pazartesi, 09:00, AMFİ A) atandı
   
... devam eder ...

Sonuç: 38 ders başarıyla planlandı!
```

## Performans

- **Çözüm süresi**: 5-15 saniye
- **Başarı oranı**: %95-100
- **Bellek kullanımı**: Minimal

## Teknik Detaylar

**Algoritma tipi**: CSP + Backtracking
**Karmaşıklık**: O(b^d) ama heuristic'lerle optimize edilir
**Dil**: Python
**Framework**: Flask
**Dosya**: `utils/scheduler.py`

---

**Versiyon**: 3.0 (CSP)
**Tarih**: 2024

