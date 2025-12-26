# Üniversite Sınav Programı Hazırlama Uygulaması

Bu proje, üniversitede dönem sonu veya ara sınavların otomatik olarak planlanması ve dersliklere yerleştirilmesi için geliştirilmiş bir web uygulamasıdır.


Kurulum

Hızlı Başlangıç

1. Gerekli paketleri yükleyin:
```bash
pip install -r requirements.txt
```

2. `.env` dosyasını oluşturun ve veritabanı bilgilerinizi girin:
```
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=exam_scheduler
SECRET_KEY=your_secret_key_here
```

3. Veritabanını oluşturun:

**PowerShell için:**
```powershell
Get-Content database\schema.sql | mysql -u root -p
```

**CMD için:**
```cmd
mysql -u root -p < database\schema.sql
```

**veya MySQL Workbench kullanarak `database/schema.sql` dosyasını çalıştırın.**

4. Örnek verileri yükleyin (opsiyonel):
```bash
python init_db.py
```

5. Uygulamayı çalıştırın:
```bash
python app.py
```

6. Tarayıcınızda `http://localhost:5000` adresine gidin.

## Varsayılan Kullanıcılar

- **Admin**: admin / admin123
- **Bölüm Yetkilisi**: dept_officer / dept123
- **Hocalar**: [sicil_no] / hoca123 (örn: fa001 / hoca123)

## Teknolojiler

- **Backend**: Python Flask
- **Veritabanı**: MySQL
- **Frontend**: HTML, CSS, JavaScript, Bootstrap
- **Raporlama**: ReportLab (PDF), openpyxl (Excel)
- **Algoritma**: CSP (Constraint Satisfaction Problem) + Backtracking + Heuristics



## 🎯 CSP Algoritması Özellikleri

### Heuristic'ler

1. **MRV (Minimum Remaining Values)**: En az seçeneği olan dersi önce planla
2. **Degree Heuristic**: En çok kısıtlamaya sahip dersi önce planla
3. **Least Constraining Value**: En az kısıtlama yaratan slot'u seç

### Backtracking

- Forward Checking ile erken başarısızlık tespiti
- Constraint Propagation
- Intelligent backtracking

### Kısıtlamalar

✅ Bir ders için birden fazla sınav saati atanamaz
✅ Bir derslikte aynı anda birden fazla sınav yapılamaz
✅ Bir öğrencinin aynı saatte iki sınavı olamaz
✅ Sınav, derslik kapasitesinden fazla öğrenciye atanamaz
✅ Hoca yalnızca müsait olduğu günlerde sınava girebilir
✅ Belirtilen sınav süresi dışında zaman planlaması yapılamaz

## 🚀 Kullanım

1. Admin olarak giriş yapın
2. Fakülte ve bölümleri ekleyin
3. Derslikleri tanımlayın
4. Öğretim üyelerini ekleyin
5. Dersleri oluşturun
6. Özel durumları tanımlayın (opsiyonel)
7. **Planlama** sayfasından otomatik program oluşturun
8. **Sınav Programı** sayfasından sonuçları görüntüleyin ve PDF/Excel olarak dışa aktarın
