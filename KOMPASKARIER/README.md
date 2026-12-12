# KOMPASKARIER Backend (Starter Implementasi).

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

## 3. Buat tabel database & seed data awal
Cara A — melalui Flask CLI / Flask-Migrate (direkomendasikan):
```bash
flask db init
flask db migrate -m "initial KOMPASKARIER schema"
flask db upgrade
flask seed-db
```

Atau tanpa migrasi awal saat pengembangan lokal:
```bash
flask init-db
flask seed-db
```

Jika folder `migrations` sudah dibuat dan disertakan kelompok, jangan menjalankan
`flask db init` lagi. Cukup `flask db migrate` dan `flask db upgrade`.

Cara B — impor langsung SQL dump ke MySQL / phpMyAdmin:
Impor `database/kompaskarier.sql` (berisi 20 tabel beserta seluruh data master awal).

## 4. Akun uji & admin awal
Command `flask seed-db` (atau `database/kompaskarier.sql`) otomatis menyiapkan akun uji
pengembangan berikut (ganti kata sandi untuk penggunaan bersama/produksi):
- Admin: `identifier="admin"`, `password="AdminKompas2026!"`
- Mahasiswa uji: `identifier="TEST-KOMPAS-001"`, `password="UjiKompas2026!"`

Jika ingin membuat akun admin tambahan secara manual lewat `flask shell`:
```python
from app.extensions import db
from app.models import User
u = User(identifier="admin2", email="admin2@kompaskarier.local", role="ADMIN")
u.set_password("GantiPasswordKuat123!")
db.session.add(u)
db.session.commit()
```

## 5. Jalankan aplikasi
Pastikan MySQL berjalan dan nilai `DATABASE_URL` di `.env` memakai format SQLAlchemy,
contoh: `mysql+pymysql://root:password@127.0.0.1:3306/kompaskarier?charset=utf8mb4`.
Setelah database `kompaskarier` dibuat, siapkan tabel dan data awal:
```bash
python -m flask --app run.py init-db
python -m flask --app run.py seed-db
```

Jalankan server:
```bash
python run.py
```
Buka `http://127.0.0.1:5000/` atau `http://127.0.0.1:5000/login` untuk masuk.
Mahasiswa baru dapat mendaftar melalui `/register`; pendaftaran membuat akun STUDENT
beserta profil awal. Akun ADMIN tetap dibuat oleh admin yang sudah berwenang.
Setelah login, halaman mahasiswa tersedia di `/student/dashboard`, `/student/academic`,
`/student/assessment`, `/student/recommendations`, dan `/student/skill-gap`.
Halaman admin tersedia di `/admin/dashboard`. Cek koneksi database melalui `/health`;
status yang diharapkan adalah `ok` dengan database `connected`.

Akun demo tersedia setelah menjalankan `seed-db`: mahasiswa
`TEST-KOMPAS-001` / `UjiKompas2026!`, admin `admin` / `AdminKompas2026!`.
Ganti kata sandi demo untuk penggunaan selain pengembangan lokal.

## 6. Pengujian rumus tanpa database
```bash
pytest -q
```

## Endpoint awal
- `GET /api/csrf` mengambil token CSRF; kirim token pada header `X-CSRFToken` untuk request mutasi berbasis cookie.
- `POST /api/auth/register` membuat akun mahasiswa dan profil awal dari NIM, nama, email, program studi, semester, dan kata sandi.
- `POST /api/auth/login` JSON: `{"identifier":"admin","password":"..."}`
- `POST /api/auth/logout`
- `GET /api/auth/me`
- `GET/PUT /api/student/profile`
- `GET /api/student/courses`
- `GET/POST /api/student/academic-records`
- `PUT/DELETE /api/student/academic-records/<record_id>`
- `GET /api/student/assessment/questions`
- `POST /api/student/assessment/submit`
- `GET /api/student/recommendations`
- `POST /api/student/career-selection`
- `GET /api/student/skill-gap`
- Admin: `GET/POST /api/admin/competencies`, `/careers`, `/career-matrix`,
  `/assessment-questions`, `/learning-resources`, `/courses`, `/course-mappings`, serta `POST /api/admin/users`

## Contoh payload pendaftaran mahasiswa
```json
{
  "nim": "2306010001",
  "full_name": "Nama Mahasiswa",
  "email": "mahasiswa@example.com",
  "study_program": "Sains Data",
  "semester": 1,
  "password": "gunakan-kata-sandi-kuat"
}
```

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

## Data Master Terintegrasi (`database/seed.py` & `database/kompaskarier.sql`)
Data awal yang diperlukan agar fitur rekomendasi top 3 berjalan sudah disiapkan pada folder `database/`:
1. **16 Kompetensi** (`K01`–`K16`: Hard Skill & Soft Skill).
2. **25 Mata Kuliah** (`MK001`–`MK025`) dan **76 pemetaan** `course_competencies`.
3. **32 Pertanyaan Asesmen** aktif (`AS-K01-01`–`AS-K16-02`, normal & reverse-scored).
4. **5 Profesi** Sains Data beserta **40 pemetaan** `career_competencies` (total bobot tiap profesi = `1.00`).
5. **16 Katalog** `learning_resources` dan **16 pemetaan** `resource_competencies`.
6. **1 Konfigurasi Skor** (`80%` asesmen + `20%` akademik).

Nilai matriks dan katalog tetap dapat disesuaikan oleh Admin sesuai hasil validasi akhir bersama kelompok/dosen.

### Perhitungan rekomendasi dan skill gap
- Skor kecocokan setiap profesi dihitung sebagai `100 × Σ(bobot × min(skor kompetensi / target, 1))`.
- Sistem mengurutkan lima profesi berdasarkan skor kecocokan, lalu skor kompetensi pada indikator dengan bobot terbesar, dan nama profesi secara alfabetis sebagai pemecah seri; tiga teratas disimpan sebagai rekomendasi aktif.
- Skill gap dihitung sebagai `max(target - skor saat ini, 0)`, dengan prioritas `gap × bobot`. Kegiatan yang ditampilkan hanya dipetakan pada kompetensi berstatus `NEEDS_IMPROVEMENT` dan katalog yang masih aktif.
- `GET /api/student/recommendations` menyertakan skor komposit, rincian kompetensi, dan status profesi terpilih. `GET /api/student/skill-gap` menyertakan profesi aktif yang dipilih, gap berbobot, serta fokus kompetensi tiap kegiatan.

## Catatan pengembangan
- Endpoint menggunakan session cookie Flask-Login. Saat menguji mutasi lewat Postman,
  atur mekanisme CSRF/cookie dengan benar; jangan mematikan CSRF pada aplikasi yang dipakai.
- Untuk frontend browser, ambil token CSRF sesuai konfigurasi Flask-WTF sebelum POST/PUT.
- Gunakan HTTPS, secret key kuat, validasi input lebih ketat, rate limiting, audit log,
  dan pengujian otorisasi sebelum deployment.
- Struktur ini adalah fondasi implementasi, belum dinyatakan lulus UAT/produksi.
