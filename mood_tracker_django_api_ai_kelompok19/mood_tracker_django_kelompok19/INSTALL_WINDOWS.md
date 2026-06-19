# Panduan Instalasi Singkat di Windows

1. Install Python dari `python.org` dan centang **Add Python to PATH**.
2. Buka folder proyek ini di VS Code.
3. Buka Terminal di VS Code.
4. Jalankan perintah berikut satu per satu:

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
python manage.py createsuperuser
python manage.py runserver
```

5. Buka browser:

```text
http://127.0.0.1:8000/
```

6. Untuk masuk admin:

```text
http://127.0.0.1:8000/admin/
```

## Kesalahan yang sering terjadi

### 1. `django` tidak dikenali
Artinya dependency belum terinstall. Jalankan:

```bash
pip install -r requirements.txt
```

### 2. `venv\Scripts\activate` tidak bisa jalan
Coba pakai PowerShell:

```bash
.\venv\Scripts\Activate.ps1
```

Jika masih ditolak, buka PowerShell sebagai Administrator lalu jalankan:

```bash
Set-ExecutionPolicy RemoteSigned
```

### 3. Data mood belum muncul
Jalankan:

```bash
python manage.py seed_data
```

## Mengaktifkan API dan AI

API langsung aktif ketika server Django berjalan. Contoh tes:

```text
http://127.0.0.1:8000/api/health/
```

Untuk AI DeepSeek:

1. Copy file `.env.example` menjadi `.env`.
2. Buka file `.env`.
3. Isi token:

```env
DEEPSEEK_API_KEY=token_deepseek_asli_kamu
```

4. Jalankan ulang server:

```bash
python manage.py runserver
```

5. Buka halaman AI:

```text
http://127.0.0.1:8000/ai/
```

Jika token belum diisi, halaman AI tetap menampilkan jawaban cadangan. Jika token sudah benar, provider akan berubah menjadi `deepseek`.
