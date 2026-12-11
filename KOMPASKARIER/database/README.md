# Database & Seeding KOMPASKARIER

Folder ini berisi skema basis data MySQL dan script seeding data master hasil perancangan serta integrasi **Data Analyst & Data Management (Khopsa)**.

## Isi Folder
- `kompaskarier.sql`: Dump skema MySQL 8.x (`InnoDB`, `utf8mb4`) untuk 20 tabel inti beserta data awal terkurasi.
- `seed.py`: Seeder Python berbasis SQLAlchemy (idempoten, aman dijalankan ulang pada MySQL maupun SQLite pengujian).

## Ringkasan Data Master
- **16 Kompetensi** (`K01`–`K16`: 13 Hard Skill, 3 Soft Skill)
- **25 Mata Kuliah** (`MK001`–`MK025`)
- **76 Pemetaan Mata Kuliah–Kompetensi** (`course_competencies`)
- **32 Pertanyaan Asesmen** (`AS-K01-01`–`AS-K16-02`, mendukung normal & reverse-scored)
- **5 Profesi** (`Data Scientist`, `Data Analyst`, `Data Engineer`, `Machine Learning Engineer`, `Business Intelligence Analyst`)
- **40 Pemetaan Matriks Profesi–Kompetensi** (`career_competencies`, total bobot tepat `1.0000` per profesi)
- **16 Sumber Belajar** (`learning_resources`) dan **16 Pemetaan Sumber Belajar–Kompetensi** (`resource_competencies`)
- **1 Konfigurasi Skor** (`scoring_configurations`: `0.80` asesmen / `0.20` akademik)

## Cara Menjalankan Seeder via Flask CLI
Setelah konfigurasi `.env` dan pembuatan tabel (`flask db upgrade` atau `flask init-db`):

```bash
flask seed-db
```

Untuk melewati pembuatan akun uji (`admin` dan `TEST-KOMPAS-001`):

```bash
flask seed-db --without-demo-users
```

## Cara Impor Manual via MySQL / phpMyAdmin (WampServer)
1. Buka phpMyAdmin atau MySQL CLI.
2. Impor file `database/kompaskarier.sql`.
3. File sudah mencakup `CREATE DATABASE IF NOT EXISTS kompaskarier`, 20 tabel, seluruh constraint FK/UNIQUE/CHECK, serta data awal.

## Akun Uji Default (Development/Testing)
- **Mahasiswa**: `identifier`: `TEST-KOMPAS-001` | `password`: `UjiKompas2026!`
- **Admin**: `identifier`: `admin` | `password`: `AdminKompas2026!`

> Ganti kata sandi akun uji sebelum deployment atau penggunaan bersama.
