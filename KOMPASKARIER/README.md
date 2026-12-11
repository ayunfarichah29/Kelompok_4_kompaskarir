# KOMPASKARIER Backend (Starter Implementasi)

Backend awal untuk proyek KOMPASKARIER berdasarkan rancangan Tahap 1–4.

## Teknologi
Python 3.11, Flask 3.0.3, Flask-SQLAlchemy, Flask-Migrate, Flask-Login,
Flask-WTF/CSRF, PyMySQL, MySQL 8.0, NumPy, pandas, pytest.

## 1. Buat database MySQL
Jalankan di MySQL Workbench:

```sql
CREATE DATABASE kompaskarier
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;
```

Jangan membuat tabel manual. Tabel dibuat melalui Flask-Migrate.

## 2. Siapkan environment
Buka folder proyek di VS Code, lalu terminal:

Windows:
```powershell
py -3.11 -m venv .venv
.venv\Scripts\activate
```

macOS/Linux:
```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

Install paket:
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Salin `.env.example` menjadi `.env`, lalu ubah `DATABASE_URL`, `SECRET_KEY`,
dan password database sesuai perangkat sendiri. Jangan membagikan file `.env`.

## 3. Buat tabel database
```bash
flask db init
flask db migrate -m "initial KOMPASKARIER schema"
flask db upgrade
```

Jika folder `migrations` sudah dibuat dan disertakan kelompok, jangan menjalankan
`flask db init` lagi. Cukup `flask db migrate` dan `flask db upgrade`.

## 4. Buat akun admin pertama
Jalankan:
```bash
flask shell
```
Lalu:
```python
from app.extensions import db
from app.models import User
u = User(identifier="admin", email="admin@kompaskarier.local", role="ADMIN")
u.set_password("GantiPasswordKuat123!")
db.session.add(u)
db.session.commit()
```
Ganti identifier, email, dan password dengan milik tim. Jangan gunakan password contoh
untuk penggunaan bersama/produksi.

## 5. Jalankan backend
```bash
python run.py
```
Buka `http://127.0.0.1:5000/` dan `http://127.0.0.1:5000/health`.

## 6. Pengujian rumus tanpa database
```bash
pytest -q
```

## Endpoint awal
- `GET /api/csrf` mengambil token CSRF; kirim token pada header `X-CSRFToken` untuk request mutasi berbasis cookie.\n- `POST /api/auth/login` JSON: `{"identifier":"admin","password":"..."}`
- `POST /api/auth/logout`
- `GET /api/auth/me`
- `GET/PUT /api/student/profile`
- `GET /api/student/courses`
- `GET/POST /api/student/academic-records`
- `GET /api/student/assessment/questions`
- `POST /api/student/assessment/submit`
- `GET /api/student/recommendations`
- `POST /api/student/career-selection`
- `GET /api/student/skill-gap`
- Admin: `POST /api/admin/users`, `/competencies`, `/careers`,
  `/career-matrix`, `/assessment-questions`, `/learning-resources`, `/courses`, `/course-mappings`

## Contoh payload asesmen
```json
{
  "answers": [
    {"question_id": 1, "score": 4},
    {"question_id": 2, "score": 5}
  ]
}
```
Payload wajib berisi semua pertanyaan aktif yang dikembalikan endpoint questions.

## Penting: data master harus diisi dahulu
Sebelum fitur rekomendasi bisa menghasilkan top 3, Admin/tim harus mengisi:
1. Kompetensi (indikator).
2. Mata kuliah dan pemetaan course_competencies.
3. Pertanyaan asesmen aktif untuk setiap kompetensi.
4. Lima profesi.
5. Matriks career_competencies: target_score dan weight untuk setiap profesi,
   dengan total weight setiap profesi tepat 1.00.
6. Katalog learning_resources dan resource_competencies.

Dokumen Tahap 1–4 menetapkan 20 tabel inti, tetapi nilai matriks lengkap dan
katalog final harus divalidasi kelompok/dosen. Starter ini tidak mengarangnya.

## Catatan pengembangan
- Endpoint menggunakan session cookie Flask-Login. Saat menguji mutasi lewat Postman,
  atur mekanisme CSRF/cookie dengan benar; jangan mematikan CSRF pada aplikasi yang dipakai.
- Untuk frontend browser, ambil token CSRF sesuai konfigurasi Flask-WTF sebelum POST/PUT.
- Gunakan HTTPS, secret key kuat, validasi input lebih ketat, rate limiting, audit log,
  dan pengujian otorisasi sebelum deployment.
- Struktur ini adalah fondasi implementasi, belum dinyatakan lulus UAT/produksi.
