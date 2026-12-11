"""Database seeder for KOMPASKARIER master data and demo accounts."""

from app.extensions import db
from app.models import (
    AssessmentQuestion,
    Career,
    CareerCompetency,
    Competency,
    Course,
    CourseCompetency,
    LearningResource,
    ResourceCompetency,
    ScoringConfiguration,
    StudentProfile,
    User,
)

COMPETENCIES_DATA = [
    ("K01", "Pemrograman Python", "HARD_SKILL", "Menggunakan Python untuk pengolahan, analisis, dan otomasi data."),
    ("K02", "Query SQL dan Basis Data", "HARD_SKILL", "Mengambil, mengelola, dan memanipulasi data menggunakan SQL dan basis data relasional."),
    ("K03", "Statistika", "HARD_SKILL", "Memahami statistik deskriptif dan inferensial serta menginterpretasikan hasil analisis."),
    ("K04", "Matematika untuk Sains Data", "HARD_SKILL", "Memahami aljabar linear, kalkulus dasar, dan konsep matematika yang mendukung analisis serta pemodelan."),
    ("K05", "Data Cleaning dan Exploratory Data Analysis", "HARD_SKILL", "Membersihkan data, menangani data bermasalah, dan mengeksplorasi karakteristik serta pola data."),
    ("K06", "Visualisasi Data", "HARD_SKILL", "Menyajikan data dalam bentuk grafik atau visual yang informatif dan mudah dipahami."),
    ("K07", "Machine Learning", "HARD_SKILL", "Memahami algoritma, proses pelatihan, validasi, dan evaluasi model machine learning."),
    ("K08", "ETL dan Data Pipeline", "HARD_SKILL", "Mengekstrak, mentransformasikan, dan memuat data serta membangun alur pemrosesan data."),
    ("K09", "Data Warehouse dan Big Data", "HARD_SKILL", "Memahami konsep penyimpanan data terstruktur, data warehouse, dan pengelolaan data berskala besar."),
    ("K10", "Rekayasa Perangkat Lunak", "HARD_SKILL", "Memahami struktur kode, modularisasi, pengujian, version control, dan pemeliharaan perangkat lunak."),
    ("K11", "Deployment dan MLOps", "HARD_SKILL", "Menerapkan model ke lingkungan produksi serta memahami pemantauan dan pemeliharaan model."),
    ("K12", "BI Tools dan Dashboard", "HARD_SKILL", "Menggunakan perangkat business intelligence untuk membuat dashboard dan laporan interaktif."),
    ("K13", "Pemahaman Bisnis dan Perumusan Masalah", "HARD_SKILL", "Memahami kebutuhan bisnis dan menerjemahkannya menjadi rumusan kebutuhan atau pertanyaan analisis data."),
    ("K14", "Komunikasi Hasil Analisis", "SOFT_SKILL", "Menjelaskan proses dan hasil analisis serta menyampaikan insight secara jelas kepada pihak lain."),
    ("K15", "Problem Solving", "SOFT_SKILL", "Mengidentifikasi masalah, menyusun alternatif solusi, memilih tindakan yang sesuai, dan mengevaluasi hasil penyelesaian."),
    ("K16", "Critical Thinking", "SOFT_SKILL", "Mengevaluasi informasi dan bukti secara objektif, menguji asumsi, serta menarik kesimpulan secara logis."),
]

COURSES_DATA = [
    ("MK001", "Pengantar Algoritma dan Pemrograman", 3),
    ("MK002", "Algoritma dan Pemrograman", 3),
    ("MK003", "Struktur Data", 3),
    ("MK004", "Pemrograman Web", 3),
    ("MK005", "Aljabar Linier Terapan", 3),
    ("MK006", "Statistika dan Probabilitas", 2),
    ("MK007", "Statistika Lanjut", 3),
    ("MK008", "Analisis Numerik", 3),
    ("MK009", "Program Linier", 3),
    ("MK010", "Statistika Komputasi", 3),
    ("MK011", "Kalkulus Terapan", 3),
    ("MK012", "Pengenalan Sains Data", 2),
    ("MK013", "Analisis Time Series", 3),
    ("MK014", "Visualisasi Data", 3),
    ("MK015", "Data Mining", 3),
    ("MK016", "Big Data", 4),
    ("MK017", "Machine Learning", 3),
    ("MK018", "Data Modeling", 3),
    ("MK019", "Data Governance", 2),
    ("MK020", "Rekayasa Perangkat Lunak", 4),
    ("MK021", "Keamanan Data", 3),
    ("MK022", "Komunikasi Data dan Networking", 4),
    ("MK023", "Metode Penelitian Kuantitatif", 3),
    ("MK024", "Proyek Sains Data", 4),
    ("MK025", "Matematika Bisnis", 3),
]

COURSE_COMPETENCIES_DATA = [
    ("MK001", "K01", 1.0000), ("MK001", "K15", 0.5000), ("MK001", "K16", 0.5000),
    ("MK002", "K01", 1.0000), ("MK002", "K15", 0.5000), ("MK002", "K16", 0.5000),
    ("MK003", "K01", 1.0000), ("MK003", "K10", 0.5000), ("MK003", "K15", 0.5000),
    ("MK004", "K01", 0.7500), ("MK004", "K10", 1.0000),
    ("MK005", "K04", 1.0000), ("MK005", "K16", 0.5000),
    ("MK006", "K03", 1.0000), ("MK006", "K04", 0.5000),
    ("MK007", "K03", 1.0000), ("MK007", "K04", 0.7500),
    ("MK008", "K03", 0.7500), ("MK008", "K04", 1.0000),
    ("MK009", "K04", 1.0000), ("MK009", "K15", 0.5000),
    ("MK010", "K01", 0.5000), ("MK010", "K03", 1.0000), ("MK010", "K04", 0.7500),
    ("MK011", "K04", 1.0000), ("MK011", "K16", 0.5000),
    ("MK012", "K03", 0.7500), ("MK012", "K05", 0.7500), ("MK012", "K13", 1.0000),
    ("MK013", "K03", 1.0000), ("MK013", "K05", 0.5000), ("MK013", "K07", 0.5000),
    ("MK014", "K05", 0.5000), ("MK014", "K06", 1.0000), ("MK014", "K12", 0.7500), ("MK014", "K14", 0.7500),
    ("MK015", "K03", 0.7500), ("MK015", "K05", 1.0000), ("MK015", "K07", 0.7500),
    ("MK016", "K02", 0.5000), ("MK016", "K08", 1.0000), ("MK016", "K09", 1.0000),
    ("MK017", "K01", 0.5000), ("MK017", "K03", 0.7500), ("MK017", "K04", 0.7500), ("MK017", "K07", 1.0000), ("MK017", "K15", 0.5000),
    ("MK018", "K02", 1.0000), ("MK018", "K09", 0.7500),
    ("MK019", "K02", 0.7500), ("MK019", "K09", 1.0000), ("MK019", "K13", 0.5000),
    ("MK020", "K01", 0.5000), ("MK020", "K10", 1.0000), ("MK020", "K11", 0.5000),
    ("MK021", "K02", 0.7500), ("MK021", "K10", 0.5000), ("MK021", "K16", 0.5000),
    ("MK022", "K02", 0.5000), ("MK022", "K08", 0.7500), ("MK022", "K09", 0.7500),
    ("MK023", "K03", 0.7500), ("MK023", "K13", 1.0000), ("MK023", "K15", 0.5000), ("MK023", "K16", 0.7500),
    ("MK024", "K01", 0.5000), ("MK024", "K02", 0.5000), ("MK024", "K05", 0.7500), ("MK024", "K06", 0.7500),
    ("MK024", "K07", 0.7500), ("MK024", "K10", 0.5000), ("MK024", "K14", 0.7500), ("MK024", "K15", 1.0000),
    ("MK025", "K03", 0.5000), ("MK025", "K04", 0.7500), ("MK025", "K13", 1.0000),
]

QUESTIONS_DATA = [
    ("K01", "AS-K01-01", "Saya mampu menulis program Python menggunakan variabel, tipe data, percabangan, dan perulangan.", False),
    ("K01", "AS-K01-02", "Saya kesulitan memahami dan menulis kode Python untuk menyelesaikan tugas pemrograman sederhana.", True),
    ("K02", "AS-K02-01", "Saya mampu membuat query SQL untuk mengambil, menambahkan, memperbarui, dan mengolah data dalam basis data.", False),
    ("K02", "AS-K02-02", "Saya kesulitan menggunakan SQL untuk mengambil dan mengelola data dari basis data.", True),
    ("K03", "AS-K03-01", "Saya mampu menerapkan konsep statistika deskriptif dan probabilitas untuk memahami data.", False),
    ("K03", "AS-K03-02", "Saya kesulitan memahami ukuran statistik seperti rata-rata, median, standar deviasi, dan probabilitas.", True),
    ("K04", "AS-K04-01", "Saya mampu menerapkan konsep matematika seperti aljabar linier dan kalkulus dalam permasalahan Sains Data.", False),
    ("K04", "AS-K04-02", "Saya kesulitan menggunakan konsep matematika untuk memahami metode atau algoritma Sains Data.", True),
    ("K05", "AS-K05-01", "Saya mampu membersihkan data dan melakukan eksplorasi untuk menemukan pola atau informasi awal.", False),
    ("K05", "AS-K05-02", "Saya kesulitan menemukan dan menangani data yang kosong, duplikat, atau tidak konsisten.", True),
    ("K06", "AS-K06-01", "Saya mampu memilih dan membuat visualisasi yang sesuai untuk menyampaikan informasi dari data.", False),
    ("K06", "AS-K06-02", "Saya kesulitan menentukan jenis grafik yang tepat untuk menyajikan suatu data.", True),
    ("K07", "AS-K07-01", "Saya mampu memahami konsep dasar dan menerapkan algoritma Machine Learning pada suatu dataset.", False),
    ("K07", "AS-K07-02", "Saya kesulitan memahami tahapan penerapan algoritma Machine Learning.", True),
    ("K08", "AS-K08-01", "Saya mampu memahami dan menyusun proses ekstraksi, transformasi, dan pemuatan data (ETL).", False),
    ("K08", "AS-K08-02", "Saya kesulitan memahami alur pemindahan dan pengolahan data dari satu sumber ke sistem lain.", True),
    ("K09", "AS-K09-01", "Saya mampu memahami konsep Data Warehouse dan teknologi pengolahan data berukuran besar.", False),
    ("K09", "AS-K09-02", "Saya kesulitan memahami perbedaan basis data biasa dengan Data Warehouse dan teknologi Big Data.", True),
    ("K10", "AS-K10-01", "Saya mampu menerapkan tahapan pengembangan perangkat lunak secara terstruktur.", False),
    ("K10", "AS-K10-02", "Saya kesulitan memahami struktur kode dan tahapan pengembangan sebuah aplikasi.", True),
    ("K11", "AS-K11-01", "Saya mampu memahami proses penerapan model Machine Learning ke lingkungan penggunaan.", False),
    ("K11", "AS-K11-02", "Saya kesulitan memahami proses deployment dan pemeliharaan model Machine Learning.", True),
    ("K12", "AS-K12-01", "Saya mampu menggunakan tools Business Intelligence untuk mengolah dan menyajikan data dalam dashboard.", False),
    ("K12", "AS-K12-02", "Saya kesulitan menggunakan tools Business Intelligence untuk membuat dashboard yang informatif.", True),
    ("K13", "AS-K13-01", "Saya mampu memahami kebutuhan bisnis dan merumuskan masalah yang dapat diselesaikan menggunakan data.", False),
    ("K13", "AS-K13-02", "Saya kesulitan menghubungkan permasalahan bisnis dengan analisis data yang diperlukan.", True),
    ("K14", "AS-K14-01", "Saya mampu menjelaskan hasil analisis data secara jelas kepada orang lain.", False),
    ("K14", "AS-K14-02", "Saya kesulitan menyampaikan hasil analisis data agar mudah dipahami oleh orang lain.", True),
    ("K15", "AS-K15-01", "Saya mampu menyusun langkah penyelesaian ketika menghadapi permasalahan teknis atau analisis data.", False),
    ("K15", "AS-K15-02", "Saya kesulitan menentukan langkah yang harus dilakukan ketika menghadapi suatu masalah.", True),
    ("K16", "AS-K16-01", "Saya mampu mengevaluasi informasi dan mempertimbangkan bukti sebelum menarik kesimpulan.", False),
    ("K16", "AS-K16-02", "Saya cenderung menerima informasi atau hasil analisis tanpa memeriksa kembali bukti yang mendasarinya.", True),
]

CAREERS_DATA = [
    ("Data Scientist", "Membangun model analitik dan prediktif serta melakukan eksperimen statistik."),
    ("Data Analyst", "Mengumpulkan, membersihkan, dan menganalisis data untuk menghasilkan laporan dan wawasan."),
    ("Data Engineer", "Merancang dan memelihara pipeline serta infrastruktur data."),
    ("Machine Learning Engineer", "Mengembangkan, melatih, dan menerapkan model machine learning."),
    ("Business Intelligence Analyst", "Mengolah data menjadi dashboard dan laporan untuk mendukung keputusan bisnis."),
]

CAREER_COMPETENCIES_DATA = [
    ("Data Scientist", "K01", 80.0, 0.12),
    ("Data Scientist", "K03", 80.0, 0.12),
    ("Data Scientist", "K04", 80.0, 0.10),
    ("Data Scientist", "K05", 80.0, 0.12),
    ("Data Scientist", "K06", 80.0, 0.06),
    ("Data Scientist", "K07", 80.0, 0.16),
    ("Data Scientist", "K13", 80.0, 0.08),
    ("Data Scientist", "K14", 80.0, 0.06),
    ("Data Scientist", "K15", 80.0, 0.09),
    ("Data Scientist", "K16", 80.0, 0.09),
    ("Data Analyst", "K01", 80.0, 0.10),
    ("Data Analyst", "K02", 80.0, 0.15),
    ("Data Analyst", "K03", 80.0, 0.12),
    ("Data Analyst", "K05", 80.0, 0.13),
    ("Data Analyst", "K06", 80.0, 0.12),
    ("Data Analyst", "K12", 80.0, 0.10),
    ("Data Analyst", "K13", 80.0, 0.10),
    ("Data Analyst", "K14", 80.0, 0.06),
    ("Data Analyst", "K15", 80.0, 0.06),
    ("Data Analyst", "K16", 80.0, 0.06),
    ("Data Engineer", "K01", 80.0, 0.15),
    ("Data Engineer", "K02", 80.0, 0.20),
    ("Data Engineer", "K08", 80.0, 0.20),
    ("Data Engineer", "K09", 80.0, 0.18),
    ("Data Engineer", "K10", 80.0, 0.15),
    ("Data Engineer", "K15", 80.0, 0.12),
    ("Machine Learning Engineer", "K04", 80.0, 0.15),
    ("Machine Learning Engineer", "K07", 80.0, 0.22),
    ("Machine Learning Engineer", "K10", 80.0, 0.15),
    ("Machine Learning Engineer", "K11", 80.0, 0.20),
    ("Machine Learning Engineer", "K15", 80.0, 0.14),
    ("Machine Learning Engineer", "K16", 80.0, 0.14),
    ("Business Intelligence Analyst", "K02", 80.0, 0.15),
    ("Business Intelligence Analyst", "K03", 80.0, 0.10),
    ("Business Intelligence Analyst", "K06", 80.0, 0.16),
    ("Business Intelligence Analyst", "K12", 80.0, 0.18),
    ("Business Intelligence Analyst", "K13", 80.0, 0.14),
    ("Business Intelligence Analyst", "K14", 80.0, 0.10),
    ("Business Intelligence Analyst", "K15", 80.0, 0.09),
    ("Business Intelligence Analyst", "K16", 80.0, 0.08),
]

LEARNING_RESOURCES_DATA = [
    ("K01", "Belajar Dasar Python", "Pelajari sintaks, variabel, percabangan, perulangan, fungsi, dan struktur data Python.", "KURSUS", "Kaggle Learn", "https://www.kaggle.com/learn/python"),
    ("K02", "Belajar SQL Interaktif", "Latihan SELECT, WHERE, JOIN, GROUP BY, dan pengelolaan basis data.", "LATIHAN", "SQLBolt", "https://sqlbolt.com/"),
    ("K03", "Dasar Statistika dan Probabilitas", "Pelajari statistika deskriptif, probabilitas, distribusi, dan inferensi statistik.", "KURSUS", "Khan Academy", "https://www.khanacademy.org/math/statistics-probability"),
    ("K04", "Pembelajaran Aljabar Linier", "Pelajari vektor, matriks, transformasi linier, dan konsep matematika pendukung sains data.", "MATERI", "3Blue1Brown", "https://www.3blue1brown.com/topics/linear-algebra"),
    ("K05", "Latihan Data Cleaning", "Pelajari penanganan missing values, data tidak konsisten, dan persiapan data untuk analisis.", "KURSUS", "Kaggle Learn", "https://www.kaggle.com/learn/data-cleaning"),
    ("K06", "Latihan Visualisasi Data", "Pelajari pemilihan grafik, penyajian informasi, dan visualisasi data.", "KURSUS", "Kaggle Learn", "https://www.kaggle.com/learn/data-visualization"),
    ("K07", "Machine Learning Crash Course", "Pelajari dasar machine learning, supervised learning, model, dan evaluasi.", "KURSUS", "Google", "https://developers.google.com/machine-learning/crash-course"),
    ("K08", "Data Engineering Zoomcamp", "Pelajari proses ETL, data pipeline, orkestrasi, dan pengolahan data.", "KURSUS", "DataTalks.Club", "https://github.com/DataTalksClub/data-engineering-zoomcamp"),
    ("K09", "Pengenalan Apache Spark", "Pelajari konsep pemrosesan data skala besar menggunakan Apache Spark.", "DOKUMENTASI", "Apache Spark", "https://spark.apache.org/docs/latest/"),
    ("K10", "Git dan Kolaborasi Pengembangan Perangkat Lunak", "Pelajari dasar penggunaan Git, GitHub, repository, dan kolaborasi kode.", "LATIHAN", "GitHub Skills", "https://skills.github.com/"),
    ("K11", "MLOps Zoomcamp", "Pelajari pengelolaan siklus hidup machine learning, deployment, dan monitoring model.", "KURSUS", "DataTalks.Club", "https://github.com/DataTalksClub/mlops-zoomcamp"),
    ("K12", "Belajar Power BI", "Pelajari pengolahan data, pembuatan visualisasi, dashboard, dan laporan interaktif.", "KURSUS", "Microsoft Learn", "https://learn.microsoft.com/en-us/training/powerplatform/power-bi/"),
    ("K13", "Problem Framing dalam Sains Data", "Latihan mengidentifikasi permasalahan bisnis dan menerjemahkannya menjadi permasalahan analisis data.", "MATERI", "Google for Developers", "https://developers.google.com/machine-learning/problem-framing"),
    ("K14", "Storytelling with Data", "Pelajari cara mengomunikasikan hasil analisis melalui visualisasi dan penyampaian informasi.", "MATERI", "Storytelling with Data", "https://www.storytellingwithdata.com/"),
    ("K15", "Latihan Problem Solving", "Kerjakan tantangan algoritma dan pemrograman untuk meningkatkan kemampuan pemecahan masalah.", "LATIHAN", "HackerRank", "https://www.hackerrank.com/domains/algorithms"),
    ("K16", "Latihan Critical Thinking", "Latihan mengevaluasi informasi, memeriksa asumsi, membandingkan bukti, dan menyusun kesimpulan secara logis.", "LATIHAN", "Latihan Mandiri KOMPASKARIER", None),
]


def seed_all(include_demo_users: bool = True) -> dict:
    """Seed all master data and optional demo accounts idempotently."""
    comp_map = {}
    for code, name, category, description in COMPETENCIES_DATA:
        obj = Competency.query.filter_by(code=code).first()
        if not obj:
            obj = Competency(code=code, name=name, category=category, description=description)
            db.session.add(obj)
            db.session.flush()
        comp_map[code] = obj

    course_map = {}
    for code, name, credits in COURSES_DATA:
        obj = Course.query.filter_by(code=code).first()
        if not obj:
            obj = Course(code=code, name=name, credits=credits)
            db.session.add(obj)
            db.session.flush()
        course_map[code] = obj

    for course_code, comp_code, weight in COURSE_COMPETENCIES_DATA:
        cid = course_map[course_code].id
        comp_id = comp_map[comp_code].id
        if not db.session.get(CourseCompetency, (cid, comp_id)):
            db.session.add(CourseCompetency(course_id=cid, competency_id=comp_id, relevance_weight=weight))

    for comp_code, q_code, statement, is_rev in QUESTIONS_DATA:
        if not AssessmentQuestion.query.filter_by(question_code=q_code, version_no=1).first():
            db.session.add(
                AssessmentQuestion(
                    competency_id=comp_map[comp_code].id,
                    question_code=q_code,
                    version_no=1,
                    statement=statement,
                    is_reverse_scored=is_rev,
                    is_active=True,
                )
            )

    career_map = {}
    for name, description in CAREERS_DATA:
        obj = Career.query.filter_by(name=name).first()
        if not obj:
            obj = Career(name=name, description=description, is_active=True)
            db.session.add(obj)
            db.session.flush()
        career_map[name] = obj

    for career_name, comp_code, target_score, weight in CAREER_COMPETENCIES_DATA:
        car_id = career_map[career_name].id
        comp_id = comp_map[comp_code].id
        if not db.session.get(CareerCompetency, (car_id, comp_id)):
            db.session.add(
                CareerCompetency(
                    career_id=car_id,
                    competency_id=comp_id,
                    target_score=target_score,
                    weight=weight,
                )
            )

    for comp_code, title, description, activity_type, provider, url in LEARNING_RESOURCES_DATA:
        res = LearningResource.query.filter_by(title=title).first()
        if not res:
            res = LearningResource(
                title=title,
                description=description,
                activity_type=activity_type,
                provider=provider,
                url=url,
                is_active=True,
            )
            db.session.add(res)
            db.session.flush()
        comp_id = comp_map[comp_code].id
        if not db.session.get(ResourceCompetency, (res.id, comp_id)):
            db.session.add(ResourceCompetency(resource_id=res.id, competency_id=comp_id))

    if not ScoringConfiguration.query.filter_by(version_no=1).first():
        db.session.add(
            ScoringConfiguration(
                likert_weight=0.80,
                academic_weight=0.20,
                version_no=1,
                is_active=True,
            )
        )

    if include_demo_users:
        admin_user = User.query.filter_by(identifier="admin").first()
        if not admin_user:
            admin_user = User(
                identifier="admin",
                email="admin@kompaskarier.local",
                role="ADMIN",
                is_active=True,
            )
            admin_user.set_password("AdminKompas2026!")
            db.session.add(admin_user)

        student_user = User.query.filter_by(identifier="TEST-KOMPAS-001").first()
        if not student_user:
            student_user = User(
                identifier="TEST-KOMPAS-001",
                email="mahasiswa.uji@kompaskarier.test",
                role="STUDENT",
                is_active=True,
            )
            student_user.set_password("UjiKompas2026!")
            db.session.add(student_user)
            db.session.flush()

        if not StudentProfile.query.filter_by(user_id=student_user.id).first():
            db.session.add(
                StudentProfile(
                    user_id=student_user.id,
                    nim="TEST-KOMPAS-001",
                    full_name="Mahasiswa Uji",
                    study_program="Sains Data",
                    semester=5,
                )
            )

    db.session.commit()
    return {
        "competencies": Competency.query.count(),
        "courses": Course.query.count(),
        "course_competencies": CourseCompetency.query.count(),
        "assessment_questions": AssessmentQuestion.query.count(),
        "careers": Career.query.count(),
        "career_competencies": CareerCompetency.query.count(),
        "learning_resources": LearningResource.query.count(),
        "resource_competencies": ResourceCompetency.query.count(),
        "scoring_configurations": ScoringConfiguration.query.count(),
    }


if __name__ == "__main__":
    from app import create_app

    app = create_app()
    with app.app_context():
        summary = seed_all(include_demo_users=True)
        print("Seeding selesai:", summary)
