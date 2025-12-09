# Üniversite Sınav Programı Hazırlama Uygulaması

Bu proje, üniversitede dönem sonu veya ara sınavların otomatik olarak planlanması ve dersliklere yerleştirilmesi için geliştirilmiş bir web uygulamasıdır.

## Özellikler

- **Kullanıcı Rolleri**: Admin, Bölüm Yetkilisi, Hocalar, Öğrenciler
- **Ders Yönetimi**: Ders ekleme, silme, güncelleme
- **Derslik Yönetimi**: Derslik kapasitelerinin tanımlanması
- **Özel Durum Girişi**: Hoca müsaitlik durumları ve özel durumlar
- **Otomatik Planlama**: Kısıtlamalara uygun sınav programı oluşturma
- **Raporlama**: PDF ve Excel formatında çıktı alma

## Kurulum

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

4. Uygulamayı çalıştırın:
```bash
python app.py
```

5. Tarayıcınızda `http://localhost:5000` adresine gidin.

## Varsayılan Kullanıcılar

- **Admin**: admin@university.edu / admin123
- **Bölüm Yetkilisi**: dept@university.edu / dept123
- **Hoca**: hoca@university.edu / hoca123

## Teknolojiler

- **Backend**: Python Flask
- **Veritabanı**: MySQL
- **Frontend**: HTML, CSS, JavaScript, Bootstrap
- **Raporlama**: ReportLab (PDF), openpyxl (Excel)

