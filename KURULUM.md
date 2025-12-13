# Kurulum Kılavuzu

## Gereksinimler

- Python 3.8+
- MySQL 5.7+

## Hızlı Kurulum

### 1. Paketleri Yükle
```bash
pip install -r requirements.txt
```

### 2. Veritabanı Oluştur

MySQL Workbench ile `database/schema.sql` dosyasını çalıştırın.

### 3. .env Dosyası Oluştur
```
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=exam_scheduler
SECRET_KEY=your_secret_key
```

### 4. Örnek Verileri Yükle
```bash
python init_db.py
```

### 5. Çalıştır
```bash
python app.py
```

Uygulama: http://localhost:5000

## Varsayılan Kullanıcılar

- **Admin**: `admin` / `admin123`
- **Bölüm Yetkilisi**: `dept_officer` / `dept123`
- **Hocalar**: `[sicil_no]` / `hoca123`

## Sorun Giderme

**MySQL bağlantı hatası**: `.env` dosyasını kontrol edin
**Port kullanımda**: `app.py`'de port değiştirin
