# UangSaku - Aplikasi Tracking Pengeluaran

Aplikasi web untuk mencatat dan mengelola pengeluaran harian dengan fitur multi-user.

## Fitur

- ✅ CRUD Pengeluaran (Create, Read, Update, Delete)
- ✅ UI Modern dengan Gradient dan Animasi
- ✅ Responsive untuk Mobile
- ✅ Ringkasan Pengeluaran Bulanan
- ✅ Multi-user dengan Login/Register
- ✅ Admin Panel untuk Manajemen Data
- ✅ Session Persistence

## Tech Stack

- Django 5.2.7
- Python 3.14.0
- SQLite (Development) / PostgreSQL (Production)
- WhiteNoise untuk Static Files
- Gunicorn untuk Production Server

## Cara Menjalankan (Development - Windows)

```powershell
# 1. Aktifkan virtual environment
.\venv\Scripts\activate

# 2. Install dependencies (jika belum)
pip install -r requirements.txt

# 3. Jalankan migrasi database
python manage.py migrate

# 4. Buat superuser (opsional, untuk admin panel)
python manage.py createsuperuser

# 5. Jalankan development server
python manage.py runserver
```

Akses aplikasi di: http://127.0.0.1:8000/

## Cara Deploy ke Production (Linux/Heroku/Railway)

### Heroku

```bash
# 1. Login ke Heroku
heroku login

# 2. Buat aplikasi baru
heroku create nama-aplikasi

# 3. Tambahkan PostgreSQL
heroku addons:create heroku-postgresql:mini

# 4. Deploy
git push heroku main

# 5. Jalankan migrasi
heroku run python manage.py migrate

# 6. Buat superuser
heroku run python manage.py createsuperuser
```

### Railway

1. Connect repository GitHub ke Railway
2. Railway akan otomatis detect Procfile
3. Tambahkan PostgreSQL dari Railway
4. Set environment variables jika diperlukan
5. Deploy otomatis

## Environment Variables (Production)

```
DATABASE_URL=postgresql://user:password@host:port/dbname
SECRET_KEY=your-secret-key
DEBUG=False
ALLOWED_HOSTS=your-domain.com
```

## Catatan Penting

- **Gunicorn hanya berjalan di Linux/Unix**, tidak di Windows
- Untuk development di Windows, gunakan `python manage.py runserver`
- Untuk production, gunakan Gunicorn (via Procfile)
- Admin panel: http://your-domain.com/admin/

## Struktur Folder

```
uangsaku/
├── expenses/           # App utama
│   ├── models.py      # Model Expense
│   ├── views.py       # Logic & Views
│   ├── admin.py       # Admin customization
│   └── urls.py        # URL routing
├── templates/         # HTML templates
│   └── expenses/      # Template expense
├── uangsaku/         # Project settings
│   ├── settings.py   # Konfigurasi Django
│   ├── urls.py       # URL utama
│   └── wsgi.py       # WSGI config
├── manage.py         # Django CLI
├── Procfile          # Deploy config (Heroku/Railway)
└── requirements.txt  # Python dependencies
```

## Troubleshooting

### Error: ModuleNotFoundError: No module named 'fcntl'
- **Penyebab**: Mencoba menjalankan Gunicorn di Windows
- **Solusi**: Gunakan `python manage.py runserver` untuk development

### Error: AttributeError 'super' object has no attribute 'dicts'
- **Penyebab**: Django versi lama dengan Python 3.14
- **Solusi**: Sudah teratasi dengan upgrade ke Django 5.2.7

### Session data corrupted
- **Penyebab**: Session lama dari Django versi berbeda
- **Solusi**: Clear browser cookies atau logout/login ulang

## Lisensi

MIT License
