# SportBook - Sistem Booking Lapangan Olahraga

## Deskripsi Sistem

SportBook merupakan aplikasi booking lapangan olahraga berbasis web yang dibangun menggunakan Django.  
Sistem ini memungkinkan pengguna melakukan pemesanan lapangan olahraga secara online dengan lebih mudah, cepat, dan efisien.

Pengguna dapat memilih kategori olahraga, memilih lapangan, menentukan jadwal booking, melakukan pembayaran, serta mengupload bukti pembayaran langsung melalui sistem.

---

# Fitur Utama

## 1. Landing Page
- Menampilkan daftar lapangan olahraga
- Menampilkan kategori lapangan
- Menampilkan harga lapangan
- Menampilkan gambar lapangan

## 2. Sistem Booking
- Input nama pelanggan
- Input nomor HP
- Pilih tanggal booking
- Pilih kategori olahraga
- Pilih lapangan
- Pilih jam booking
- Pilih durasi booking

## 3. Validasi Jadwal
- Sistem otomatis mengecek jadwal yang sudah dibooking
- Slot yang penuh akan otomatis dinonaktifkan

## 4. Keranjang Booking
- Pengguna dapat menambahkan beberapa booking sekaligus
- Total harga dihitung otomatis

## 5. Sistem Pembayaran
Metode pembayaran:
- Transfer Bank
- QRIS

## 6. Upload Bukti Pembayaran
- Pengguna dapat mengupload bukti pembayaran langsung

## 7. Monitoring Admin
- Melihat data booking
- Monitoring transaksi
- Mengelola data lapangan

---

# Teknologi yang Digunakan

## Backend
- Django
- Python

## Frontend
- HTML
- CSS
- Bootstrap
- JavaScript

## Database
- SQLite

---

# Struktur Folder

```bash
sportbook/
│
├── booking/
├── media/
├── static/
├── templates/
├── manage.py
└── db.sqlite3
```

---

# Cara Menjalankan Project

## 1. Clone Repository

```bash
git clone <repository-url>
```

---

## 2. Masuk ke Folder Project

```bash
cd sportbook
```

---

## 3. Aktifkan Virtual Environment

### Windows

```bash
venv\Scripts\activate
```

### Linux / MacOS

```bash
source venv/bin/activate
```

---

## 4. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 5. Jalankan Migration

```bash
python manage.py migrate
```

---

## 6. Jalankan Server

```bash
python manage.py runserver
```

---

## 7. Akses Website

```text
http://127.0.0.1:8000/
```

---

# Konfigurasi Media

Tambahkan pada `settings.py`:

```python
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'
```

---

Tambahkan pada `urls.py` utama:

```python
from django.conf import settings
from django.conf.urls.static import static

urlpatterns += static(
    settings.MEDIA_URL,
    document_root=settings.MEDIA_ROOT
)
```

---

# Contoh Data Lapangan

## Basket
- Basket Premium Court

## Badminton
- Badminton Court 1

## Futsal
- Futsal Indoor VIP
- Futsal Arena A
- Futsal Arena B

---

# Keunggulan Sistem

- Tampilan modern dan responsif
- Booking lebih cepat dan efisien
- Validasi jadwal otomatis
- Mendukung multi-booking
- Sistem pembayaran digital
- Mudah digunakan

---

# Pengembang
Nama    : Bunga Rasikhah Haya
NPM     : 2308107010010
