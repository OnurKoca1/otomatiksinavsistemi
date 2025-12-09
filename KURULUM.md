# Kurulum Kılavuzu

## Gereksinimler

- Python 3.8 veya üzeri
- MySQL 5.7 veya üzeri
- pip (Python paket yöneticisi)

## Adım Adım Kurulum

### 1. Projeyi İndirin

Proje dosyalarını bilgisayarınıza indirin veya klonlayın.

### 2. Sanal Ortam Oluşturun (Önerilir)

```bash
python -m venv venv
```

Windows'ta:
```bash
venv\Scripts\activate
```

Linux/Mac'te:
```bash
source venv/bin/activate
```

### 3. Gerekli Paketleri Yükleyin

```bash
pip install -r requirements.txt
```

### 4. Veritabanını Yapılandırın

MySQL'de veritabanını oluşturun:

```sql
CREATE DATABASE exam_scheduler CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Alternatif olarak, `database/schema.sql` dosyasını kullanabilirsiniz:

**Linux/Mac için:**
```bash
mysql -u root -p < database/schema.sql
```

**Windows PowerShell için:**
```powershell
Get-Content database\schema.sql | mysql -u root -p
```

**Windows CMD (Command Prompt) için:**
```cmd
mysql -u root -p < database\schema.sql
```

**MySQL Workbench ile (En Kolay Yöntem):**
1. MySQL Workbench'i açın
2. Veritabanı bağlantınızı seçin
3. File → Open SQL Script → `database/schema.sql` dosyasını seçin
4. Execute (⚡ ikonu) butonuna tıklayın

### 5. Ortam Değişkenlerini Ayarlayın

`.env` dosyası oluşturun ve aşağıdaki bilgileri doldurun:

```
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=exam_scheduler
SECRET_KEY=your_secret_key_here_change_this_in_production
```

**ÖNEMLİ:** Production ortamında `SECRET_KEY`'i güvenli bir değerle değiştirin!

### 6. Veritabanını Başlatın

Örnek verilerle birlikte veritabanını başlatmak için:

```bash
python init_db.py
```

Bu script:
- Tüm tabloları oluşturur
- Örnek fakülte, bölüm, derslik ve ders verileri ekler
- Varsayılan kullanıcılar oluşturur

### 7. Uygulamayı Çalıştırın

```bash
python app.py
```

Uygulama `http://localhost:5000` adresinde çalışacaktır.

## Varsayılan Kullanıcılar

`init_db.py` scripti çalıştırıldıktan sonra aşağıdaki kullanıcılarla giriş yapabilirsiniz:

- **Admin**
  - Kullanıcı adı: `admin`
  - Şifre: `admin123`
  - Tüm yetkilere sahiptir

- **Bölüm Yetkilisi**
  - Kullanıcı adı: `dept_officer`
  - Şifre: `dept123`
  - Kendi bölümüne ait dersleri yönetebilir

- **Hoca**
  - Kullanıcı adı: `hoca`
  - Şifre: `hoca123`
  - Sadece sınav programını görüntüleyebilir

## İlk Kullanım

1. Admin kullanıcısıyla giriş yapın
2. Fakülte ve bölüm bilgilerini ekleyin (eğer yoksa)
3. Öğretim üyelerini ekleyin
4. Derslikleri ekleyin
5. Dersleri ekleyin
6. Öğretim üyeleri için özel durumlar tanımlayın (gerekirse)
7. Otomatik planlamayı başlatın

## Sorun Giderme

### Veritabanı Bağlantı Hatası

- MySQL servisinin çalıştığından emin olun
- `.env` dosyasındaki veritabanı bilgilerini kontrol edin
- Veritabanının oluşturulduğundan emin olun

### Port Zaten Kullanılıyor

`app.py` dosyasındaki port numarasını değiştirin:

```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Farklı bir port
```

### Modül Bulunamadı Hatası

Sanal ortamın aktif olduğundan ve tüm paketlerin yüklendiğinden emin olun:

```bash
pip install -r requirements.txt
```

## Production Ortamı

Production ortamında:

1. `SECRET_KEY`'i güvenli bir değerle değiştirin
2. `debug=False` yapın
3. Bir WSGI sunucusu kullanın (örn: Gunicorn, uWSGI)
4. Reverse proxy kullanın (örn: Nginx)
5. HTTPS kullanın
6. Veritabanı yedekleme stratejisi oluşturun

