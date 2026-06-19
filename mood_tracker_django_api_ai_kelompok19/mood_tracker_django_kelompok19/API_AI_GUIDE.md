# Panduan API dan AI - Mood Tracker

Dokumen ini menjelaskan bagian **API** dan **AI DeepSeek** yang ditambahkan ke aplikasi Mood Tracker.

## 1. API itu apa?

API adalah pintu komunikasi agar frontend, aplikasi lain, atau Postman bisa mengambil dan mengirim data ke backend Django dalam bentuk JSON.

Contoh:

- Browser membuka halaman HTML: `/music/`
- API mengambil data JSON: `/api/songs/?mood=happy`

Jadi, aplikasi ini punya dua jenis keluaran:

1. **Halaman web** untuk pengguna.
2. **API JSON** untuk komunikasi data.

## 2. Daftar Endpoint API

Jalankan server:

```bash
python manage.py runserver
```

Lalu buka alamat berikut:

| Endpoint | Method | Fungsi |
|---|---:|---|
| `/api/` | GET | Melihat daftar endpoint API |
| `/api/health/` | GET | Mengecek API aktif atau tidak |
| `/api/moods/` | GET | Mengambil daftar mood aktif |
| `/api/entries/` | GET | Mengambil riwayat mood |
| `/api/entries/` | POST | Menyimpan mood lewat JSON |
| `/api/songs/?mood=happy` | GET | Mengambil rekomendasi musik berdasarkan mood |
| `/api/summary/` | GET | Mengambil ringkasan jumlah data |
| `/api/ai/mood-insight/` | POST | Meminta insight AI dari DeepSeek |

## 3. Contoh Tes API di Browser

Buka:

```text
http://127.0.0.1:8000/api/health/
```

Jika berhasil, hasilnya kira-kira:

```json
{"status": "ok", "message": "Mood Tracker API aktif."}
```

## 4. Contoh Tes API dengan Postman

### Menyimpan mood

Method: `POST`

URL:

```text
http://127.0.0.1:8000/api/entries/
```

Body pilih `raw` dan `JSON`:

```json
{
  "mood_slug": "happy",
  "date": "2026-06-15",
  "note": "Hari ini saya senang karena tugas mulai selesai."
}
```

## 5. Cara Mengaktifkan DeepSeek AI

Di folder proyek, buat file baru bernama `.env`.

Isi seperti ini:

```env
DJANGO_SECRET_KEY=ganti-dengan-secret-key-pribadi
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
DEEPSEEK_API_KEY=masukkan_token_deepseek_asli_di_sini
DEEPSEEK_API_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-v4-flash
DEEPSEEK_MAX_TOKENS=450
DEEPSEEK_TIMEOUT=30
DEEPSEEK_THINKING=disabled
```

Setelah itu jalankan ulang server:

```bash
python manage.py runserver
```

Buka halaman:

```text
http://127.0.0.1:8000/ai/
```

## 6. Contoh Tes AI API dengan Postman

Method: `POST`

URL:

```text
http://127.0.0.1:8000/api/ai/mood-insight/
```

Body JSON:

```json
{
  "mood_slug": "tired",
  "note": "Saya lelah karena banyak tugas kuliah dan kurang tidur."
}
```

Jika token DeepSeek sudah benar, respons akan memakai provider `deepseek`.

Jika token belum dipasang atau API gagal, aplikasi tetap memberi jawaban cadangan dengan provider `fallback` agar demo tidak berhenti.

## 7. File yang Berhubungan dengan API dan AI

| File | Fungsi |
|---|---|
| `tracker/api.py` | Semua endpoint JSON API |
| `tracker/ai_service.py` | Logika memanggil DeepSeek AI |
| `tracker/templates/tracker/ai.html` | Tampilan halaman AI |
| `tracker/models.py` | Model `AIInsight` untuk menyimpan riwayat AI |
| `tracker/admin.py` | Menampilkan riwayat AI di Admin Django |
| `tracker/urls.py` | Mendaftarkan URL API dan AI |
| `.env.example` | Contoh konfigurasi token DeepSeek |

## 8. Jawaban Singkat untuk Presentasi ke Dosen

> API ditambahkan agar aplikasi tidak hanya menampilkan halaman HTML, tetapi juga bisa mengirim dan menerima data JSON. Endpoint API dibuat di `tracker/api.py` menggunakan `JsonResponse` dari Django.

> AI ditambahkan melalui DeepSeek API. Token tidak ditulis langsung di kode karena berbahaya jika ter-upload ke GitHub. Token disimpan di file `.env`, lalu dibaca Django melalui `settings.py`.

> Jika token DeepSeek belum diisi, aplikasi tetap berjalan menggunakan fallback rule-based agar proses demo tidak gagal. Namun saat token diisi, endpoint `/api/ai/mood-insight/` akan memanggil DeepSeek secara nyata.
