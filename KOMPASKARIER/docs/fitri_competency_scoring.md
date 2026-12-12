# Dokumentasi Modul Asesmen Mandiri & Pengolahan Kompetensi (Fitri Amelia)

Dokumen ini mendokumentasikan implementasi, rumus matematis, asumsi, contoh perhitungan manual, pengujian, serta pembaruan diagram untuk tanggung jawab **Data Scientist & Competency Processing (Fitri Amelia)** pada proyek **KOMPASKARIER** (FR004–FR005, UC04–UC05, AD 3.3, SD 3.3).

---

## 1. Ringkasan Implementasi & Integrasi Struktur Proyek

| Lapisan | File | Tanggung Jawab Utama |
| --- | --- | --- |
| Service (`Business Logic`) | `app/services/scoring.py` | Validasi & konversi Likert (normal & reverse-scored), normalisasi 0–100, rata-rata tertimbang akademik, penggabungan skor komposit 80:20, manajemen `DRAFT` asesmen, snapshot `CompetencyProfile` & `CompetencyScore`, hitung ulang (`recalculate`), serta pengiriman skor komposit ke `rank_careers` (`app/services/recommendation.py`). |
| Route (`Presentation/Controller`) | `app/routes/student.py` | Endpoint mahasiswa untuk mengambil soal asesmen aktif, cek kesiapan nilai akademik, simpan/muat draft asesmen, submit asesmen & buat rekomendasi Top-3, lihat profil kompetensi aktif, lihat riwayat snapshot, dan hitung ulang profil. |
| Model (`Data Access`) | `app/models.py` | Entitas `AssessmentQuestion`, `AssessmentSession`, `AssessmentResponse`, `ScoringConfiguration`, `CompetencyProfile`, `CompetencyScore`, `AcademicRecord`, `CourseCompetency`, `RecommendationRun`, `RecommendationItem`. |
| Pengujian | `tests/test_assessment_and_scoring.py` & `tests/test_algorithms.py` | Unit test rumus, validasi input, perbandingan perhitungan manual vs program, integration test API (draft, submit, recalculate, history, RBAC), dan uji rollback transaksi. |

---

## 2. Rumus Matematis & Aturan Pengolahan

### 2.1 Konversi & Normalisasi Skor Asesmen Mandiri (Bobot 80%)
1. **Validasi & Penyesuaian Reverse-Scoring (`adjust_likert_score`)**:
   - Jawaban mentah $r$ wajib berupa bilangan bulat $r \in \{1, 2, 3, 4, 5\}$.
   - Untuk pernyataan normal (`is_reverse_scored = False`): $r' = r$.
   - Untuk pernyataan terbalik (`is_reverse_scored = True`):
     $$r' = 6 - r$$
2. **Normalisasi ke Skala 0–100 (`normalize_likert`)**:
   - Jika $\bar{r}_j$ adalah rata-rata skor $r'$ seluruh pernyataan aktif pada indikator kompetensi $j$:
     $$S_{A,j} = \frac{\bar{r}_j - 1}{4} \times 100$$

### 2.2 Sub-Skor Nilai Akademik Input Manual (Bobot 20%)
- Setiap mata kuliah $k$ dipetakan ke indikator kompetensi $j$ melalui `course_competencies` dengan bobot relevansi $\alpha_{k,j} > 0$.
- Jika mahasiswa mengambil mata kuliah yang sama lebih dari satu kali pada semester berbeda, sistem memakai **nilai pada semester terbaru** (`get_latest_course_scores`).
- Sub-skor akademik indikator $j$ (`weighted_academic_scores`) dihitung sebagai rata-rata tertimbang:
  $$S_{N,j} = \frac{\sum_{k \in K_j} (\alpha_{k,j} \times \text{Nilai}_k)}{\sum_{k \in K_j} \alpha_{k,j}}$$
  dengan $K_j$ adalah himpunan mata kuliah terpetakan ke indikator $j$ yang sudah diinput nilainya oleh mahasiswa.

### 2.3 Penggabungan Skor Komposit 80:20 (`calculate_composite`)
- Bobot diambil dari `scoring_configurations` aktif ($w_A = 0{,}80$ dan $w_N = 0{,}20$, dengan $w_A + w_N = 1{,}00$ dan $w_A, w_N \ge 0$):
  $$S_{\text{comp},j} = (w_A \times S_{A,j}) + (w_N \times S_{N,j})$$

---

## 3. Asumsi & Kebijakan Domain

1. **Maksimal 1 Draft per Mahasiswa**: `save_assessment_draft` menggunakan ulang sesi berstatus `DRAFT` yang sudah ada. Saat asesmen dikirim (`submit`), sesi `DRAFT` dipromosikan menjadi `SUBMITTED` agar tidak menyisakan draft yatim.
2. **Kelengkapan Input Sebelum Submit**:
   - Seluruh pertanyaan asesmen aktif wajib dijawab tanpa duplikasi `question_id`.
   - Mahasiswa wajib memiliki nilai akademik yang mencakup seluruh indikator kompetensi aktif (dapat diperiksa terlebih dahulu melalui `GET /api/student/assessment/status` yang memberi daftar kompetensi yang belum terpetakan beserta saran mata kuliahnya).
3. **Kebijakan Snapshot & Hitung Ulang (Tabel 4.2.3 Tahap 1–4)**:
   - Setiap submit asesmen atau pembaruan nilai akademik via `POST /api/student/competency-profile/recalculate` membuat versi snapshot `CompetencyProfile` baru (`is_active=True`) dan `RecommendationRun` baru (`is_latest=True`), sementara snapshot lama tetap tersimpan sebagai riwayat (`is_active=False`).
4. **Integritas Transaksional (NFR005)**:
   - Penyimpanan sesi `SUBMITTED`, jawaban `AssessmentResponse`, `CompetencyProfile`, `CompetencyScore`, dan `RecommendationRun` dilakukan dalam satu transaksi database. Bila salah satu tahap gagal, seluruh perubahan di-rollback.

---

## 4. Contoh Perhitungan Manual vs Hasil Program

### 4.1 Studi Kasus Data Uji (Kompetensi `K01` Pemrograman Python & `K06` Visualisasi Data)
Misalkan mahasiswa menginput nilai mata kuliah berikut (mengacu pada bobot `course_competencies` di `database/seed.py`):
- `MK001` (sem 1 = `60.0`, sem 3 = `90.0` → dipakai semester terbaru `90.0`, $\alpha_{\text{MK001}, \text{K01}} = 1{,}00$)
- `MK010` = `80.0` ($\alpha_{\text{MK010}, \text{K01}} = 0{,}50$)
- `MK017` = `92.0` ($\alpha_{\text{MK017}, \text{K01}} = 0{,}50$)
- `MK020` = `78.0` ($\alpha_{\text{MK020}, \text{K01}} = 0{,}50$)
- `MK024` = `86.0` ($\alpha_{\text{MK024}, \text{K01}} = 0{,}50$, $\alpha_{\text{MK024}, \text{K06}} = 0{,}75$)
- `MK014` = `88.0` ($\alpha_{\text{MK014}, \text{K06}} = 1{,}00$)

**Perhitungan Manual `K01` (Pemrograman Python):**
1. **Asesmen Likert**: pernyataan normal `AS-K01-01` = `5` ($r' = 5$), pernyataan terbalik `AS-K01-02` = `1` ($r' = 6 - 1 = 5$).
   $$\bar{r}_{\text{K01}} = \frac{5 + 5}{2} = 5{,}0 \implies S_{A,\text{K01}} = \frac{5{,}0 - 1}{4} \times 100 = 100{,}00$$
2. **Nilai Akademik**:
   $$S_{N,\text{K01}} = \frac{(1{,}0 \times 90) + (0{,}5 \times 80) + (0{,}5 \times 92) + (0{,}5 \times 78) + (0{,}5 \times 86)}{1{,}0 + 0{,}5 + 0{,}5 + 0{,}5 + 0{,}5} = \frac{258}{3{,}0} = 86{,}00$$
3. **Skor Komposit (80:20)**:
   $$S_{\text{comp},\text{K01}} = (0{,}80 \times 100{,}00) + (0{,}20 \times 86{,}00) = 80{,}00 + 17{,}20 = 97{,}20$$

**Perhitungan Manual `K06` (Visualisasi Data):**
1. **Asesmen Likert**: pernyataan normal `AS-K06-01` = `4` ($r' = 4$), pernyataan terbalik `AS-K06-02` = `2` ($r' = 6 - 2 = 4$).
   $$\bar{r}_{\text{K06}} = \frac{4 + 4}{2} = 4{,}0 \implies S_{A,\text{K06}} = \frac{4{,}0 - 1}{4} \times 100 = 75{,}00$$
2. **Nilai Akademik**:
   $$S_{N,\text{K06}} = \frac{(1{,}0 \times 88) + (0{,}75 \times 86)}{1{,}0 + 0{,}75} = \frac{152{,}5}{1{,}75} \approx 87{,}14$$
3. **Skor Komposit (80:20)**:
   $$S_{\text{comp},\text{K06}} = (0{,}80 \times 75{,}00) + (0{,}20 \times 87{,}142857) = 60{,}00 + 17{,}428571 \approx 77{,}43$$

Seluruh hasil di atas telah diverifikasi identik terhadap keluaran program pada pengujian `test_full_16_competencies_manual_vs_program_and_recalculate` di `tests/test_assessment_and_scoring.py`.

---

## 5. Kontrak Endpoint untuk Integrasi Tim (Frontend & Rekomendasi)

| Method & Path | Fungsi | Hak Akses |
| --- | --- | --- |
| `GET /api/student/assessment/questions` | Mengambil 32 pertanyaan asesmen aktif beserta metadata kompetensi (`competency_code`, `competency_name`, `competency_category`). | `STUDENT` |
| `GET /api/student/assessment/status` | Memeriksa kesiapan nilai akademik (`is_ready`, `missing_competencies`) dan status draft/profil aktif. | `STUDENT` |
| `GET /api/student/assessment/draft` | Mengambil sesi `DRAFT` aktif beserta jawaban tersimpan. | `STUDENT` |
| `PUT / POST /api/student/assessment/draft` | Menyimpan/memperbarui draft jawaban (`{"answers": [...]}`). | `STUDENT` |
| `POST /api/student/assessment/submit` | Mengirim asesmen lengkap (`{"answers": [...]}` atau `{"use_draft": true}`), membentuk profil komposit 80:20, dan langsung menghasilkan 3 rekomendasi profesi. | `STUDENT` |
| `GET /api/student/competency-profile` | Mengambil snapshot profil kompetensi aktif, rincian 16 skor (`likert_score`, `academic_score`, `composite_score`), dan ringkasan rata-rata Hard/Soft Skill. | `STUDENT` |
| `GET /api/student/competency-profile/history` | Mengambil riwayat seluruh versi snapshot profil kompetensi mahasiswa. | `STUDENT` |
| `POST /api/student/competency-profile/recalculate` | Menghitung ulang profil kompetensi dan rekomendasi Top-3 memakai sesi `SUBMITTED` terakhir dan nilai akademik terbaru. | `STUDENT` |

---

## 6. Pembaruan Diagram UML Fitur Asesmen & Pengolahan Kompetensi

### 6.1 Activity Diagram (AD 3.3 Diperbarui — Draft, Submit, & Profil Komposit 80:20)

```mermaid
flowchart TD
    Start([Mulai]) --> CekStatus[Cek status kesiapan akademik & muat soal aktif]
    CekStatus --> Isi[Mahasiswa mengisi jawaban Likert 1-5]
    Isi --> PilihAksi{Aksi Mahasiswa}
    PilihAksi -- Simpan Draft --> ValidDraft{Format & nilai 1-5 valid?}
    ValidDraft -- Tidak --> ErrDraft[Tolak HTTP 422] --> Isi
    ValidDraft -- Ya --> SaveDraft[Simpan/perbarui 1 sesi DRAFT di DB] --> Isi
    PilihAksi -- Kirim Asesmen --> CekLengkap{Semua soal aktif terjawab & nilai akademik mencakup semua kompetensi?}
    CekLengkap -- Tidak --> ErrSubmit[Tolak HTTP 422 dengan rincian kekurangan] --> Isi
    CekLengkap -- Ya --> HitungLikert[Terapkan reverse-scoring 6-r & normalisasi 0-100]
    HitungLikert --> HitungAkademik[Hitung rata-rata tertimbang nilai akademik semester terbaru]
    HitungAkademik --> HitungKomposit[Hitung skor komposit 0.80 x S_A + 0.20 x S_N]
    HitungKomposit --> SimpanSnapshot[Promosikan/simpan sesi SUBMITTED, snapshot CompetencyProfile & CompetencyScore]
    SimpanSnapshot --> KirimRekomendasi[Kirim skor komposit ke RecommendationService Top-3]
    KirimRekomendasi --> Commit{Transaksi berhasil?}
    Commit -- Gagal --> Rollback[Rollback seluruh perubahan & HTTP 500]
    Commit -- Berhasil --> Tampil[Kembalikan HTTP 201: profil komposit & 3 rekomendasi profesi]
    Tampil --> End([Selesai])
```

### 6.2 Sequence Diagram (SD 3.3 Diperbarui — Submit Asesmen, Pembentukan Profil Komposit, & Rekomendasi)

```mermaid
sequenceDiagram
    actor Mahasiswa
    participant StudentController as student.py (Controller)
    participant ScoringService as scoring.py (Service)
    participant RecommService as recommendation.py (Service)
    participant DB as SQLAlchemy / MySQL

    Mahasiswa->>StudentController: PUT /api/student/assessment/draft (answers)
    StudentController->>ScoringService: save_assessment_draft(student_id, answers)
    ScoringService->>DB: Upsert 1 AssessmentSession(DRAFT) & AssessmentResponse
    DB-->>ScoringService: Draft tersimpan
    ScoringService-->>StudentController: Ringkasan draft
    StudentController-->>Mahasiswa: HTTP 200 (Draft tersimpan)

    Mahasiswa->>StudentController: POST /api/student/assessment/submit (answers / use_draft)
    StudentController->>ScoringService: generate_composite_profile(student_id, answers, use_draft)
    ScoringService->>DB: Ambil AcademicRecord terbaru, CourseCompetency, & AssessmentQuestion aktif
    ScoringService->>ScoringService: Validasi kelengkapan & hitung normalize_likert, weighted_academic_scores, calculate_composite (80:20)
    ScoringService->>DB: Simpan AssessmentSession(SUBMITTED), CompetencyProfile(active), & CompetencyScore
    ScoringService->>RecommService: rank_careers(composite_scores, careers_with_matrix)
    RecommService-->>ScoringService: Top 3 ranked careers & explanation
    ScoringService->>DB: Simpan RecommendationRun(is_latest=True) & 3 RecommendationItem, lalu commit()
    ScoringService-->>StudentController: Hasil profil kompetensi & Top 3 rekomendasi
    StudentController-->>Mahasiswa: HTTP 201 (Profil & rekomendasi dibuat)
```
