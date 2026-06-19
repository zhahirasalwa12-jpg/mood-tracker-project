# Mood Tracker Django - Kelompok 19

Aplikasi web **Mood Tracker** untuk mencatat mood harian, melihat riwayat dan statistik, serta menampilkan rekomendasi musik berdasarkan mood. Proyek ini dibuat dengan **Python Django** untuk backend dan **HTML + Bootstrap + CSS + JavaScript vanilla** untuk frontend. Tidak memakai React, Vue, Next.js, Vite, atau framework frontend sejenis.

## Fitur

1. **Log Mood**: pengguna memilih mood melalui kartu emoji dan menyimpan catatan singkat.
2. **Rekomendasi Musik**: setelah mood disimpan, aplikasi menampilkan lagu yang sesuai mood.
3. **Calendar**: mood yang sudah disimpan tampil dalam kalender bulanan.
4. **Stats**: total catatan, mood paling sering muncul, streak, grafik batang, donut chart CSS, dan aktivitas 7 hari terakhir.
5. **History**: daftar riwayat mood dan tombol hapus.
6. **Admin Dashboard**: ringkasan data dan link cepat ke Admin Django.
7. **Admin Django**: admin bisa mengelola mood, catatan mood, dan rekomendasi musik.

## Kenapa memakai Django?

Django cocok untuk pemula karena struktur backend-nya jelas:

- `models.py` untuk bentuk data/tabel database.
- `views.py` untuk logika halaman.
- `urls.py` untuk menghubungkan alamat URL ke fungsi view.
- `templates/` untuk HTML.
- `static/` untuk CSS dan JavaScript.
- `admin.py` untuk mengaktifkan panel admin otomatis.

Dengan Django, kita tidak perlu membuat panel admin dari nol. Ini membantu tugas menjadi rapi, cepat diuji, dan mudah dijelaskan saat presentasi.

## Struktur Folder

```text
mood_tracker_django_kelompok19/
├── manage.py
├── requirements.txt
├── mood_tracker/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
└── tracker/
    ├── admin.py
    ├── apps.py
    ├── models.py
    ├── urls.py
    ├── views.py
    ├── management/commands/seed_data.py
    ├── migrations/0001_initial.py
    ├── templates/tracker/
    └── static/tracker/
```

## Cara Menjalankan di Windows

Buka folder proyek di terminal/CMD/PowerShell, lalu jalankan:

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
python manage.py createsuperuser
python manage.py runserver
```

Setelah server berjalan, buka:

```text
http://127.0.0.1:8000/
```

Untuk admin:

```text
http://127.0.0.1:8000/admin/
```

Untuk dashboard admin ringkas:

```text
http://127.0.0.1:8000/dashboard/
```

## Cara Menjalankan di macOS/Linux

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
python manage.py createsuperuser
python manage.py runserver
```

## Alur Kerja Sistem

1. Pengguna membuka halaman utama.
2. Pengguna memilih mood.
3. Django menerima data dari form HTML melalui metode POST.
4. Data disimpan ke SQLite melalui model `MoodEntry`.
5. Pengguna diarahkan ke halaman rekomendasi musik sesuai mood.
6. Data yang tersimpan dapat dilihat di Calendar, Stats, History, dan Admin.

## Catatan Perubahan dari Rancangan Awal

Pada rancangan awal, penyimpanan bisa memakai Local Storage dan API musik bersifat opsional. Di versi Django ini:

- **Local Storage diganti SQLite** agar data lebih benar secara backend dan bisa dikelola admin.
- **Spotify API tidak diwajibkan** karena membutuhkan akun developer, client id, client secret, internet, dan konfigurasi tambahan. Untuk pemula, hal ini sering membuat aplikasi gagal jalan. Sebagai gantinya, rekomendasi musik disimpan di database dan dapat diedit lewat Admin Django.
- **JavaScript dibuat sedikit saja** untuk memilih kartu mood. Logika penting tetap di backend Django.

## File Penting untuk Dipelajari

- `tracker/models.py`: belajar membuat tabel data.
- `tracker/views.py`: belajar logika halaman dan penyimpanan data.
- `tracker/templates/tracker/log.html`: belajar form HTML ke Django.
- `tracker/templates/tracker/music.html`: belajar menampilkan data dari database.
- `tracker/admin.py`: belajar membuat data bisa dikelola admin.
- `tracker/management/commands/seed_data.py`: belajar mengisi data awal otomatis.

## Tips Presentasi ke Dosen

Jawaban singkat jika ditanya kenapa tidak memakai React/Vue:

> Karena ketentuan tugas melarang framework frontend seperti React, Vue, Next.js, dan Vite. Maka frontend dibuat dengan HTML, Bootstrap, CSS, dan JavaScript vanilla. Backend memakai Django Python agar data mood tersimpan di database dan bisa dikelola melalui admin.

Jawaban singkat jika ditanya kenapa memakai SQLite:

> SQLite sudah bawaan Django, ringan, dan cocok untuk proyek pembelajaran. Jika nanti aplikasi dikembangkan lebih besar, database bisa diganti ke PostgreSQL atau MySQL.

Jawaban singkat jika ditanya kenapa Spotify API tidak dipakai wajib:

> API musik pada proposal bersifat opsional. Spotify API membutuhkan credential dan konfigurasi tambahan. Agar aplikasi mudah dijalankan dan tidak gagal saat demo, rekomendasi musik disimpan di database. Admin tetap bisa menambah atau mengubah rekomendasi musik.

## Update Versi 1.1: API dan AI DeepSeek

Versi ini sudah ditambahkan dua ketentuan wajib baru:

1. **API JSON**
   - Endpoint API dibuat di `tracker/api.py`.
   - API bisa diuji lewat browser, Postman, atau JavaScript `fetch`.
   - Contoh endpoint: `/api/moods/`, `/api/entries/`, `/api/songs/?mood=happy`, dan `/api/ai/mood-insight/`.

2. **AI DeepSeek**
   - Logika AI dipisahkan ke `tracker/ai_service.py` agar rapi.
   - Token DeepSeek dibaca dari file `.env`, bukan ditulis langsung di kode.
   - Halaman AI tersedia di `/ai/`.
   - Riwayat jawaban AI disimpan di database melalui model `AIInsight` dan bisa dilihat di Admin Django.

### Kenapa token AI tidak ditulis langsung di kode?

Token API adalah data rahasia. Jika token ditulis langsung di kode lalu proyek di-upload ke GitHub, token bisa dibaca orang lain dan disalahgunakan. Karena itu token disimpan di file `.env`, sementara contoh formatnya disediakan di `.env.example`.

### Cara mengaktifkan AI DeepSeek

1. Copy `.env.example` menjadi `.env`.
2. Isi token pada bagian:

```env
DEEPSEEK_API_KEY=masukkan_token_deepseek_asli_di_sini
```

3. Jalankan ulang server:

```bash
python manage.py runserver
```

4. Buka:

```text
http://127.0.0.1:8000/ai/
```

### Endpoint API penting

```text
GET  /api/
GET  /api/health/
GET  /api/moods/
GET  /api/entries/
POST /api/entries/
GET  /api/songs/?mood=happy
GET  /api/summary/
POST /api/ai/mood-insight/
```

Panduan lengkap ada di file `API_AI_GUIDE.md`.

### Jawaban jika ditanya dosen kenapa memakai fallback AI

> Fallback dibuat agar aplikasi tetap bisa berjalan saat token DeepSeek belum dipasang, internet mati, atau API sedang error. Namun fitur AI tetap nyata karena jika `DEEPSEEK_API_KEY` diisi, sistem akan memanggil DeepSeek melalui endpoint `/chat/completions`.
