-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Dec 11, 2026 at 03:47 AM
-- Server version: 8.4.7
-- PHP Version: 8.0.30

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `kompaskarier`
--
CREATE DATABASE IF NOT EXISTS `kompaskarier`
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
USE `kompaskarier`;

-- --------------------------------------------------------

--
-- Table structure for table `academic_records`
--

CREATE TABLE `academic_records` (
  `id` int UNSIGNED NOT NULL,
  `student_id` int UNSIGNED NOT NULL,
  `course_id` int UNSIGNED NOT NULL,
  `semester_taken` tinyint UNSIGNED NOT NULL,
  `numeric_score` decimal(5,2) NOT NULL
) ;

-- --------------------------------------------------------

--
-- Table structure for table `assessment_questions`
--

CREATE TABLE `assessment_questions` (
  `id` int UNSIGNED NOT NULL,
  `competency_id` int UNSIGNED NOT NULL,
  `question_code` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL,
  `version_no` int UNSIGNED NOT NULL DEFAULT '1',
  `statement` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `is_reverse_scored` tinyint(1) NOT NULL DEFAULT '0',
  `is_active` tinyint(1) NOT NULL DEFAULT '1'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `assessment_questions`
--

INSERT INTO `assessment_questions` (`id`, `competency_id`, `question_code`, `version_no`, `statement`, `is_reverse_scored`, `is_active`) VALUES
(1, 1, 'AS-K01-01', 1, 'Saya mampu menulis program Python menggunakan variabel, tipe data, percabangan, dan perulangan.', 0, 1),
(2, 1, 'AS-K01-02', 1, 'Saya kesulitan memahami dan menulis kode Python untuk menyelesaikan tugas pemrograman sederhana.', 1, 1),
(3, 2, 'AS-K02-01', 1, 'Saya mampu membuat query SQL untuk mengambil, menambahkan, memperbarui, dan mengolah data dalam basis data.', 0, 1),
(4, 2, 'AS-K02-02', 1, 'Saya kesulitan menggunakan SQL untuk mengambil dan mengelola data dari basis data.', 1, 1),
(5, 3, 'AS-K03-01', 1, 'Saya mampu menerapkan konsep statistika deskriptif dan probabilitas untuk memahami data.', 0, 1),
(6, 3, 'AS-K03-02', 1, 'Saya kesulitan memahami ukuran statistik seperti rata-rata, median, standar deviasi, dan probabilitas.', 1, 1),
(7, 4, 'AS-K04-01', 1, 'Saya mampu menerapkan konsep matematika seperti aljabar linier dan kalkulus dalam permasalahan Sains Data.', 0, 1),
(8, 4, 'AS-K04-02', 1, 'Saya kesulitan menggunakan konsep matematika untuk memahami metode atau algoritma Sains Data.', 1, 1),
(9, 5, 'AS-K05-01', 1, 'Saya mampu membersihkan data dan melakukan eksplorasi untuk menemukan pola atau informasi awal.', 0, 1),
(10, 5, 'AS-K05-02', 1, 'Saya kesulitan menemukan dan menangani data yang kosong, duplikat, atau tidak konsisten.', 1, 1),
(11, 6, 'AS-K06-01', 1, 'Saya mampu memilih dan membuat visualisasi yang sesuai untuk menyampaikan informasi dari data.', 0, 1),
(12, 6, 'AS-K06-02', 1, 'Saya kesulitan menentukan jenis grafik yang tepat untuk menyajikan suatu data.', 1, 1),
(13, 7, 'AS-K07-01', 1, 'Saya mampu memahami konsep dasar dan menerapkan algoritma Machine Learning pada suatu dataset.', 0, 1),
(14, 7, 'AS-K07-02', 1, 'Saya kesulitan memahami tahapan penerapan algoritma Machine Learning.', 1, 1),
(15, 8, 'AS-K08-01', 1, 'Saya mampu memahami dan menyusun proses ekstraksi, transformasi, dan pemuatan data (ETL).', 0, 1),
(16, 8, 'AS-K08-02', 1, 'Saya kesulitan memahami alur pemindahan dan pengolahan data dari satu sumber ke sistem lain.', 1, 1),
(17, 9, 'AS-K09-01', 1, 'Saya mampu memahami konsep Data Warehouse dan teknologi pengolahan data berukuran besar.', 0, 1),
(18, 9, 'AS-K09-02', 1, 'Saya kesulitan memahami perbedaan basis data biasa dengan Data Warehouse dan teknologi Big Data.', 1, 1),
(19, 10, 'AS-K10-01', 1, 'Saya mampu menerapkan tahapan pengembangan perangkat lunak secara terstruktur.', 0, 1),
(20, 10, 'AS-K10-02', 1, 'Saya kesulitan memahami struktur kode dan tahapan pengembangan sebuah aplikasi.', 1, 1),
(21, 11, 'AS-K11-01', 1, 'Saya mampu memahami proses penerapan model Machine Learning ke lingkungan penggunaan.', 0, 1),
(22, 11, 'AS-K11-02', 1, 'Saya kesulitan memahami proses deployment dan pemeliharaan model Machine Learning.', 1, 1),
(23, 12, 'AS-K12-01', 1, 'Saya mampu menggunakan tools Business Intelligence untuk mengolah dan menyajikan data dalam dashboard.', 0, 1),
(24, 12, 'AS-K12-02', 1, 'Saya kesulitan menggunakan tools Business Intelligence untuk membuat dashboard yang informatif.', 1, 1),
(25, 13, 'AS-K13-01', 1, 'Saya mampu memahami kebutuhan bisnis dan merumuskan masalah yang dapat diselesaikan menggunakan data.', 0, 1),
(26, 13, 'AS-K13-02', 1, 'Saya kesulitan menghubungkan permasalahan bisnis dengan analisis data yang diperlukan.', 1, 1),
(27, 14, 'AS-K14-01', 1, 'Saya mampu menjelaskan hasil analisis data secara jelas kepada orang lain.', 0, 1),
(28, 14, 'AS-K14-02', 1, 'Saya kesulitan menyampaikan hasil analisis data agar mudah dipahami oleh orang lain.', 1, 1),
(29, 15, 'AS-K15-01', 1, 'Saya mampu menyusun langkah penyelesaian ketika menghadapi permasalahan teknis atau analisis data.', 0, 1),
(30, 15, 'AS-K15-02', 1, 'Saya kesulitan menentukan langkah yang harus dilakukan ketika menghadapi suatu masalah.', 1, 1),
(31, 16, 'AS-K16-01', 1, 'Saya mampu mengevaluasi informasi dan mempertimbangkan bukti sebelum menarik kesimpulan.', 0, 1),
(32, 16, 'AS-K16-02', 1, 'Saya cenderung menerima informasi atau hasil analisis tanpa memeriksa kembali bukti yang mendasarinya.', 1, 1);

-- --------------------------------------------------------

--
-- Table structure for table `assessment_responses`
--

CREATE TABLE `assessment_responses` (
  `id` int UNSIGNED NOT NULL,
  `session_id` int UNSIGNED NOT NULL,
  `question_id` int UNSIGNED NOT NULL,
  `raw_score` tinyint UNSIGNED NOT NULL,
  `adjusted_score` tinyint UNSIGNED NOT NULL
) ;

-- --------------------------------------------------------

--
-- Table structure for table `assessment_sessions`
--

CREATE TABLE `assessment_sessions` (
  `id` int UNSIGNED NOT NULL,
  `student_id` int UNSIGNED NOT NULL,
  `session_number` int UNSIGNED NOT NULL,
  `status` enum('DRAFT','SUBMITTED') COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'DRAFT',
  `submitted_at` datetime DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `careers`
--

CREATE TABLE `careers` (
  `id` int UNSIGNED NOT NULL,
  `name` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` text COLLATE utf8mb4_unicode_ci,
  `is_active` tinyint(1) NOT NULL DEFAULT '1'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `careers`
--

INSERT INTO `careers` (`id`, `name`, `description`, `is_active`) VALUES
(1, 'Data Scientist', 'Membangun model analitik dan prediktif serta melakukan eksperimen statistik.', 1),
(2, 'Data Analyst', 'Mengumpulkan, membersihkan, dan menganalisis data untuk menghasilkan laporan dan wawasan.', 1),
(3, 'Data Engineer', 'Merancang dan memelihara pipeline serta infrastruktur data.', 1),
(4, 'Machine Learning Engineer', 'Mengembangkan, melatih, dan menerapkan model machine learning.', 1),
(5, 'Business Intelligence Analyst', 'Mengolah data menjadi dashboard dan laporan untuk mendukung keputusan bisnis.', 1);

-- --------------------------------------------------------

--
-- Table structure for table `career_competencies`
--

CREATE TABLE `career_competencies` (
  `career_id` int UNSIGNED NOT NULL,
  `competency_id` int UNSIGNED NOT NULL,
  `target_score` decimal(5,2) NOT NULL,
  `weight` decimal(5,4) NOT NULL
) ;

--
-- Dumping data for table `career_competencies`
--

INSERT INTO `career_competencies` (`career_id`, `competency_id`, `target_score`, `weight`) VALUES
(1, 1, 80.00, 0.1200),
(1, 3, 80.00, 0.1200),
(1, 4, 80.00, 0.1000),
(1, 5, 80.00, 0.1200),
(1, 6, 80.00, 0.0600),
(1, 7, 80.00, 0.1600),
(1, 13, 80.00, 0.0800),
(1, 14, 80.00, 0.0600),
(1, 15, 80.00, 0.0900),
(1, 16, 80.00, 0.0900),
(2, 1, 80.00, 0.1000),
(2, 2, 80.00, 0.1500),
(2, 3, 80.00, 0.1200),
(2, 5, 80.00, 0.1300),
(2, 6, 80.00, 0.1200),
(2, 12, 80.00, 0.1000),
(2, 13, 80.00, 0.1000),
(2, 14, 80.00, 0.0600),
(2, 15, 80.00, 0.0600),
(2, 16, 80.00, 0.0600),
(3, 1, 80.00, 0.1500),
(3, 2, 80.00, 0.2000),
(3, 8, 80.00, 0.2000),
(3, 9, 80.00, 0.1800),
(3, 10, 80.00, 0.1500),
(3, 15, 80.00, 0.1200),
(4, 4, 80.00, 0.1500),
(4, 7, 80.00, 0.2200),
(4, 10, 80.00, 0.1500),
(4, 11, 80.00, 0.2000),
(4, 15, 80.00, 0.1400),
(4, 16, 80.00, 0.1400),
(5, 2, 80.00, 0.1500),
(5, 3, 80.00, 0.1000),
(5, 6, 80.00, 0.1600),
(5, 12, 80.00, 0.1800),
(5, 13, 80.00, 0.1400),
(5, 14, 80.00, 0.1000),
(5, 15, 80.00, 0.0900),
(5, 16, 80.00, 0.0800);

-- --------------------------------------------------------

--
-- Table structure for table `career_selections`
--

CREATE TABLE `career_selections` (
  `id` int UNSIGNED NOT NULL,
  `student_id` int UNSIGNED NOT NULL,
  `run_id` int UNSIGNED NOT NULL,
  `item_id` int UNSIGNED NOT NULL,
  `selected_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `competencies`
--

CREATE TABLE `competencies` (
  `id` int UNSIGNED NOT NULL,
  `code` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL,
  `name` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `category` enum('HARD_SKILL','SOFT_SKILL') COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` text COLLATE utf8mb4_unicode_ci
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `competencies`
--

INSERT INTO `competencies` (`id`, `code`, `name`, `category`, `description`) VALUES
(1, 'K01', 'Pemrograman Python', 'HARD_SKILL', 'Menggunakan Python untuk pengolahan, analisis, dan otomasi data.'),
(2, 'K02', 'Query SQL dan Basis Data', 'HARD_SKILL', 'Mengambil, mengelola, dan memanipulasi data menggunakan SQL dan basis data relasional.'),
(3, 'K03', 'Statistika', 'HARD_SKILL', 'Memahami statistik deskriptif dan inferensial serta menginterpretasikan hasil analisis.'),
(4, 'K04', 'Matematika untuk Sains Data', 'HARD_SKILL', 'Memahami aljabar linear, kalkulus dasar, dan konsep matematika yang mendukung analisis serta pemodelan.'),
(5, 'K05', 'Data Cleaning dan Exploratory Data Analysis', 'HARD_SKILL', 'Membersihkan data, menangani data bermasalah, dan mengeksplorasi karakteristik serta pola data.'),
(6, 'K06', 'Visualisasi Data', 'HARD_SKILL', 'Menyajikan data dalam bentuk grafik atau visual yang informatif dan mudah dipahami.'),
(7, 'K07', 'Machine Learning', 'HARD_SKILL', 'Memahami algoritma, proses pelatihan, validasi, dan evaluasi model machine learning.'),
(8, 'K08', 'ETL dan Data Pipeline', 'HARD_SKILL', 'Mengekstrak, mentransformasikan, dan memuat data serta membangun alur pemrosesan data.'),
(9, 'K09', 'Data Warehouse dan Big Data', 'HARD_SKILL', 'Memahami konsep penyimpanan data terstruktur, data warehouse, dan pengelolaan data berskala besar.'),
(10, 'K10', 'Rekayasa Perangkat Lunak', 'HARD_SKILL', 'Memahami struktur kode, modularisasi, pengujian, version control, dan pemeliharaan perangkat lunak.'),
(11, 'K11', 'Deployment dan MLOps', 'HARD_SKILL', 'Menerapkan model ke lingkungan produksi serta memahami pemantauan dan pemeliharaan model.'),
(12, 'K12', 'BI Tools dan Dashboard', 'HARD_SKILL', 'Menggunakan perangkat business intelligence untuk membuat dashboard dan laporan interaktif.'),
(13, 'K13', 'Pemahaman Bisnis dan Perumusan Masalah', 'HARD_SKILL', 'Memahami kebutuhan bisnis dan menerjemahkannya menjadi rumusan kebutuhan atau pertanyaan analisis data.'),
(14, 'K14', 'Komunikasi Hasil Analisis', 'SOFT_SKILL', 'Menjelaskan proses dan hasil analisis serta menyampaikan insight secara jelas kepada pihak lain.'),
(15, 'K15', 'Problem Solving', 'SOFT_SKILL', 'Mengidentifikasi masalah, menyusun alternatif solusi, memilih tindakan yang sesuai, dan mengevaluasi hasil penyelesaian.'),
(16, 'K16', 'Critical Thinking', 'SOFT_SKILL', 'Mengevaluasi informasi dan bukti secara objektif, menguji asumsi, serta menarik kesimpulan secara logis.');

-- --------------------------------------------------------

--
-- Table structure for table `competency_profiles`
--

CREATE TABLE `competency_profiles` (
  `id` int UNSIGNED NOT NULL,
  `student_id` int UNSIGNED NOT NULL,
  `session_id` int UNSIGNED NOT NULL,
  `config_id` int UNSIGNED NOT NULL,
  `profile_version` int UNSIGNED NOT NULL,
  `is_active` tinyint(1) NOT NULL DEFAULT '1',
  `generated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `competency_scores`
--

CREATE TABLE `competency_scores` (
  `id` int UNSIGNED NOT NULL,
  `profile_id` int UNSIGNED NOT NULL,
  `competency_id` int UNSIGNED NOT NULL,
  `likert_score` decimal(5,2) NOT NULL,
  `academic_score` decimal(5,2) NOT NULL,
  `composite_score` decimal(5,2) NOT NULL,
  `status` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'CALCULATED'
) ;

-- --------------------------------------------------------

--
-- Table structure for table `courses`
--

CREATE TABLE `courses` (
  `id` int UNSIGNED NOT NULL,
  `code` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `name` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `credits` tinyint UNSIGNED NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `courses`
--

INSERT INTO `courses` (`id`, `code`, `name`, `credits`) VALUES
(2, 'MK001', 'Pengantar Algoritma dan Pemrograman', 3),
(3, 'MK002', 'Algoritma dan Pemrograman', 3),
(4, 'MK003', 'Struktur Data', 3),
(5, 'MK004', 'Pemrograman Web', 3),
(6, 'MK005', 'Aljabar Linier Terapan', 3),
(7, 'MK006', 'Statistika dan Probabilitas', 2),
(8, 'MK007', 'Statistika Lanjut', 3),
(9, 'MK008', 'Analisis Numerik', 3),
(10, 'MK009', 'Program Linier', 3),
(11, 'MK010', 'Statistika Komputasi', 3),
(12, 'MK011', 'Kalkulus Terapan', 3),
(13, 'MK012', 'Pengenalan Sains Data', 2),
(14, 'MK013', 'Analisis Time Series', 3),
(15, 'MK014', 'Visualisasi Data', 3),
(16, 'MK015', 'Data Mining', 3),
(17, 'MK016', 'Big Data', 4),
(18, 'MK017', 'Machine Learning', 3),
(19, 'MK018', 'Data Modeling', 3),
(20, 'MK019', 'Data Governance', 2),
(21, 'MK020', 'Rekayasa Perangkat Lunak', 4),
(22, 'MK021', 'Keamanan Data', 3),
(23, 'MK022', 'Komunikasi Data dan Networking', 4),
(24, 'MK023', 'Metode Penelitian Kuantitatif', 3),
(25, 'MK024', 'Proyek Sains Data', 4),
(26, 'MK025', 'Matematika Bisnis', 3);

-- --------------------------------------------------------

--
-- Table structure for table `course_competencies`
--

CREATE TABLE `course_competencies` (
  `course_id` int UNSIGNED NOT NULL,
  `competency_id` int UNSIGNED NOT NULL,
  `relevance_weight` decimal(5,4) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `course_competencies`
--

INSERT INTO `course_competencies` (`course_id`, `competency_id`, `relevance_weight`) VALUES
(2, 1, 1.0000),
(2, 15, 0.5000),
(2, 16, 0.5000),
(3, 1, 1.0000),
(3, 15, 0.5000),
(3, 16, 0.5000),
(4, 1, 1.0000),
(4, 10, 0.5000),
(4, 15, 0.5000),
(5, 1, 0.7500),
(5, 10, 1.0000),
(6, 4, 1.0000),
(6, 16, 0.5000),
(7, 3, 1.0000),
(7, 4, 0.5000),
(8, 3, 1.0000),
(8, 4, 0.7500),
(9, 3, 0.7500),
(9, 4, 1.0000),
(10, 4, 1.0000),
(10, 15, 0.5000),
(11, 1, 0.5000),
(11, 3, 1.0000),
(11, 4, 0.7500),
(12, 4, 1.0000),
(12, 16, 0.5000),
(13, 3, 0.7500),
(13, 5, 0.7500),
(13, 13, 1.0000),
(14, 3, 1.0000),
(14, 5, 0.5000),
(14, 7, 0.5000),
(15, 5, 0.5000),
(15, 6, 1.0000),
(15, 12, 0.7500),
(15, 14, 0.7500),
(16, 3, 0.7500),
(16, 5, 1.0000),
(16, 7, 0.7500),
(17, 2, 0.5000),
(17, 8, 1.0000),
(17, 9, 1.0000),
(18, 1, 0.5000),
(18, 3, 0.7500),
(18, 4, 0.7500),
(18, 7, 1.0000),
(18, 15, 0.5000),
(19, 2, 1.0000),
(19, 9, 0.7500),
(20, 2, 0.7500),
(20, 9, 1.0000),
(20, 13, 0.5000),
(21, 1, 0.5000),
(21, 10, 1.0000),
(21, 11, 0.5000),
(22, 2, 0.7500),
(22, 10, 0.5000),
(22, 16, 0.5000),
(23, 2, 0.5000),
(23, 8, 0.7500),
(23, 9, 0.7500),
(24, 3, 0.7500),
(24, 13, 1.0000),
(24, 15, 0.5000),
(24, 16, 0.7500),
(25, 1, 0.5000),
(25, 2, 0.5000),
(25, 5, 0.7500),
(25, 6, 0.7500),
(25, 7, 0.7500),
(25, 10, 0.5000),
(25, 14, 0.7500),
(25, 15, 1.0000),
(26, 3, 0.5000),
(26, 4, 0.7500),
(26, 13, 1.0000);

-- --------------------------------------------------------

--
-- Table structure for table `learning_resources`
--

CREATE TABLE `learning_resources` (
  `id` int UNSIGNED NOT NULL,
  `title` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` text COLLATE utf8mb4_unicode_ci,
  `activity_type` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `provider` varchar(150) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `url` varchar(500) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `is_active` tinyint(1) NOT NULL DEFAULT '1'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `learning_resources`
--

INSERT INTO `learning_resources` (`id`, `title`, `description`, `activity_type`, `provider`, `url`, `is_active`) VALUES
(1, 'Belajar Dasar Python', 'Pelajari sintaks, variabel, percabangan, perulangan, fungsi, dan struktur data Python.', 'KURSUS', 'Kaggle Learn', 'https://www.kaggle.com/learn/python', 1),
(2, 'Belajar SQL Interaktif', 'Latihan SELECT, WHERE, JOIN, GROUP BY, dan pengelolaan basis data.', 'LATIHAN', 'SQLBolt', 'https://sqlbolt.com/', 1),
(3, 'Dasar Statistika dan Probabilitas', 'Pelajari statistika deskriptif, probabilitas, distribusi, dan inferensi statistik.', 'KURSUS', 'Khan Academy', 'https://www.khanacademy.org/math/statistics-probability', 1),
(4, 'Pembelajaran Aljabar Linier', 'Pelajari vektor, matriks, transformasi linier, dan konsep matematika pendukung sains data.', 'MATERI', '3Blue1Brown', 'https://www.3blue1brown.com/topics/linear-algebra', 1),
(5, 'Latihan Data Cleaning', 'Pelajari penanganan missing values, data tidak konsisten, dan persiapan data untuk analisis.', 'KURSUS', 'Kaggle Learn', 'https://www.kaggle.com/learn/data-cleaning', 1),
(6, 'Latihan Visualisasi Data', 'Pelajari pemilihan grafik, penyajian informasi, dan visualisasi data.', 'KURSUS', 'Kaggle Learn', 'https://www.kaggle.com/learn/data-visualization', 1),
(7, 'Machine Learning Crash Course', 'Pelajari dasar machine learning, supervised learning, model, dan evaluasi.', 'KURSUS', 'Google', 'https://developers.google.com/machine-learning/crash-course', 1),
(8, 'Data Engineering Zoomcamp', 'Pelajari proses ETL, data pipeline, orkestrasi, dan pengolahan data.', 'KURSUS', 'DataTalks.Club', 'https://github.com/DataTalksClub/data-engineering-zoomcamp', 1),
(9, 'Pengenalan Apache Spark', 'Pelajari konsep pemrosesan data skala besar menggunakan Apache Spark.', 'DOKUMENTASI', 'Apache Spark', 'https://spark.apache.org/docs/latest/', 1),
(10, 'Git dan Kolaborasi Pengembangan Perangkat Lunak', 'Pelajari dasar penggunaan Git, GitHub, repository, dan kolaborasi kode.', 'LATIHAN', 'GitHub Skills', 'https://skills.github.com/', 1),
(11, 'MLOps Zoomcamp', 'Pelajari pengelolaan siklus hidup machine learning, deployment, dan monitoring model.', 'KURSUS', 'DataTalks.Club', 'https://github.com/DataTalksClub/mlops-zoomcamp', 1),
(12, 'Belajar Power BI', 'Pelajari pengolahan data, pembuatan visualisasi, dashboard, dan laporan interaktif.', 'KURSUS', 'Microsoft Learn', 'https://learn.microsoft.com/en-us/training/powerplatform/power-bi/', 1),
(13, 'Problem Framing dalam Sains Data', 'Latihan mengidentifikasi permasalahan bisnis dan menerjemahkannya menjadi permasalahan analisis data.', 'MATERI', 'Google for Developers', 'https://developers.google.com/machine-learning/problem-framing', 1),
(14, 'Storytelling with Data', 'Pelajari cara mengomunikasikan hasil analisis melalui visualisasi dan penyampaian informasi.', 'MATERI', 'Storytelling with Data', 'https://www.storytellingwithdata.com/', 1),
(15, 'Latihan Problem Solving', 'Kerjakan tantangan algoritma dan pemrograman untuk meningkatkan kemampuan pemecahan masalah.', 'LATIHAN', 'HackerRank', 'https://www.hackerrank.com/domains/algorithms', 1),
(16, 'Latihan Critical Thinking', 'Latihan mengevaluasi informasi, memeriksa asumsi, membandingkan bukti, dan menyusun kesimpulan secara logis.', 'LATIHAN', 'Latihan Mandiri KOMPASKARIER', NULL, 1);

-- --------------------------------------------------------

--
-- Table structure for table `recommendation_items`
--

CREATE TABLE `recommendation_items` (
  `id` int UNSIGNED NOT NULL,
  `run_id` int UNSIGNED NOT NULL,
  `career_id` int UNSIGNED NOT NULL,
  `rank` tinyint UNSIGNED NOT NULL,
  `match_score` decimal(5,2) NOT NULL,
  `explanation_json` json DEFAULT NULL
) ;

-- --------------------------------------------------------

--
-- Table structure for table `recommendation_runs`
--

CREATE TABLE `recommendation_runs` (
  `id` int UNSIGNED NOT NULL,
  `profile_id` int UNSIGNED NOT NULL,
  `is_latest` tinyint(1) NOT NULL DEFAULT '1',
  `algorithm_version` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `resource_competencies`
--

CREATE TABLE `resource_competencies` (
  `resource_id` int UNSIGNED NOT NULL,
  `competency_id` int UNSIGNED NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `resource_competencies`
--

INSERT INTO `resource_competencies` (`resource_id`, `competency_id`) VALUES
(1, 1),
(2, 2),
(3, 3),
(4, 4),
(5, 5),
(6, 6),
(7, 7),
(8, 8),
(9, 9),
(10, 10),
(11, 11),
(12, 12),
(13, 13),
(14, 14),
(15, 15),
(16, 16);

-- --------------------------------------------------------

--
-- Table structure for table `scoring_configurations`
--

CREATE TABLE `scoring_configurations` (
  `id` int UNSIGNED NOT NULL,
  `likert_weight` decimal(4,2) NOT NULL DEFAULT '0.80',
  `academic_weight` decimal(4,2) NOT NULL DEFAULT '0.20',
  `version_no` int UNSIGNED NOT NULL,
  `is_active` tinyint(1) NOT NULL DEFAULT '1'
) ;

INSERT INTO `scoring_configurations` (`id`, `likert_weight`, `academic_weight`, `version_no`, `is_active`) VALUES
(1, 0.80, 0.20, 1, 1);

-- --------------------------------------------------------

--
-- Table structure for table `skill_gap_results`
--

CREATE TABLE `skill_gap_results` (
  `id` int UNSIGNED NOT NULL,
  `selection_id` int UNSIGNED NOT NULL,
  `competency_id` int UNSIGNED NOT NULL,
  `current_score` decimal(5,2) NOT NULL,
  `target_score` decimal(5,2) NOT NULL,
  `gap_value` decimal(5,2) NOT NULL,
  `priority_score` decimal(5,2) NOT NULL,
  `status` enum('MEETS','NEEDS_IMPROVEMENT') COLLATE utf8mb4_unicode_ci NOT NULL
) ;

-- --------------------------------------------------------

--
-- Table structure for table `student_profiles`
--

CREATE TABLE `student_profiles` (
  `id` int UNSIGNED NOT NULL,
  `user_id` int UNSIGNED NOT NULL,
  `nim` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL,
  `full_name` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `study_program` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `semester` tinyint UNSIGNED NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `student_profiles`
--

INSERT INTO `student_profiles` (`id`, `user_id`, `nim`, `full_name`, `study_program`, `semester`) VALUES
(1, 1, 'TEST-KOMPAS-001', 'Mahasiswa Uji', 'Sains Data', 5);

-- --------------------------------------------------------

--
-- Table structure for table `users`
--

CREATE TABLE `users` (
  `id` int UNSIGNED NOT NULL,
  `identifier` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `email` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `password_hash` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `role` enum('STUDENT','ADMIN') COLLATE utf8mb4_unicode_ci NOT NULL,
  `is_active` tinyint(1) NOT NULL DEFAULT '1'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `users`
--

INSERT INTO `users` (`id`, `identifier`, `email`, `password_hash`, `role`, `is_active`) VALUES
(1, 'TEST-KOMPAS-001', 'mahasiswa.uji@kompaskarier.test', 'scrypt:32768:8:1$7jh3qYk3Sz62BAM9$069d2a9db3206c4b5d7af5d78eef3ce735421c95042af69d1fd62663c7a63fd011228537c25fd75b6832684ff27f145ff789e46bc4a6367144d200a1d5093240', 'STUDENT', 1),
(2, 'admin', 'admin@kompaskarier.local', 'scrypt:32768:8:1$dGYv0xyxKrSeX3lM$ac8e957b899726026f0929663be9268f139ceaabba22a3ad9bdc1c676d97eaf2ad6d09b0fa0bb8976a70e07fc24ff297e117e6cb9ff02786205b583842ec0761', 'ADMIN', 1);

--
-- Indexes for dumped tables
--

--
-- Indexes for table `academic_records`
--
ALTER TABLE `academic_records`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `student_id` (`student_id`,`course_id`,`semester_taken`),
  ADD KEY `fk_academic_records_course` (`course_id`);

--
-- Indexes for table `assessment_questions`
--
ALTER TABLE `assessment_questions`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `question_code` (`question_code`,`version_no`),
  ADD KEY `fk_assessment_questions_competency` (`competency_id`);

--
-- Indexes for table `assessment_responses`
--
ALTER TABLE `assessment_responses`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `session_id` (`session_id`,`question_id`),
  ADD KEY `fk_assessment_responses_question` (`question_id`);

--
-- Indexes for table `assessment_sessions`
--
ALTER TABLE `assessment_sessions`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `student_id` (`student_id`,`session_number`);

--
-- Indexes for table `careers`
--
ALTER TABLE `careers`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `name` (`name`);

--
-- Indexes for table `career_competencies`
--
ALTER TABLE `career_competencies`
  ADD PRIMARY KEY (`career_id`,`competency_id`),
  ADD KEY `fk_career_competencies_competency` (`competency_id`);

--
-- Indexes for table `career_selections`
--
ALTER TABLE `career_selections`
  ADD PRIMARY KEY (`id`),
  ADD KEY `fk_career_selections_student` (`student_id`),
  ADD KEY `fk_career_selections_run` (`run_id`),
  ADD KEY `fk_career_selections_item` (`item_id`);

--
-- Indexes for table `competencies`
--
ALTER TABLE `competencies`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `code` (`code`);

--
-- Indexes for table `competency_profiles`
--
ALTER TABLE `competency_profiles`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `student_id` (`student_id`,`profile_version`),
  ADD KEY `fk_competency_profiles_session` (`session_id`),
  ADD KEY `fk_competency_profiles_config` (`config_id`);

--
-- Indexes for table `competency_scores`
--
ALTER TABLE `competency_scores`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `profile_id` (`profile_id`,`competency_id`),
  ADD KEY `fk_competency_scores_competency` (`competency_id`);

--
-- Indexes for table `courses`
--
ALTER TABLE `courses`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `code` (`code`);

--
-- Indexes for table `course_competencies`
--
ALTER TABLE `course_competencies`
  ADD PRIMARY KEY (`course_id`,`competency_id`),
  ADD KEY `fk_course_competencies_competency` (`competency_id`);

--
-- Indexes for table `learning_resources`
--
ALTER TABLE `learning_resources`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `recommendation_items`
--
ALTER TABLE `recommendation_items`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `run_id` (`run_id`,`career_id`),
  ADD UNIQUE KEY `run_id_2` (`run_id`,`rank`),
  ADD KEY `fk_recommendation_items_career` (`career_id`);

--
-- Indexes for table `recommendation_runs`
--
ALTER TABLE `recommendation_runs`
  ADD PRIMARY KEY (`id`),
  ADD KEY `fk_recommendation_runs_profile` (`profile_id`);

--
-- Indexes for table `resource_competencies`
--
ALTER TABLE `resource_competencies`
  ADD PRIMARY KEY (`resource_id`,`competency_id`),
  ADD KEY `fk_resource_competencies_competency` (`competency_id`);

--
-- Indexes for table `scoring_configurations`
--
ALTER TABLE `scoring_configurations`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `version_no` (`version_no`);

--
-- Indexes for table `skill_gap_results`
--
ALTER TABLE `skill_gap_results`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `selection_id` (`selection_id`,`competency_id`),
  ADD KEY `fk_skill_gap_results_competency` (`competency_id`);

--
-- Indexes for table `student_profiles`
--
ALTER TABLE `student_profiles`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `user_id` (`user_id`),
  ADD UNIQUE KEY `nim` (`nim`);

--
-- Indexes for table `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `identifier` (`identifier`),
  ADD UNIQUE KEY `email` (`email`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `academic_records`
--
ALTER TABLE `academic_records`
  MODIFY `id` int UNSIGNED NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `assessment_questions`
--
ALTER TABLE `assessment_questions`
  MODIFY `id` int UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=33;

--
-- AUTO_INCREMENT for table `assessment_responses`
--
ALTER TABLE `assessment_responses`
  MODIFY `id` int UNSIGNED NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `assessment_sessions`
--
ALTER TABLE `assessment_sessions`
  MODIFY `id` int UNSIGNED NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `careers`
--
ALTER TABLE `careers`
  MODIFY `id` int UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT for table `career_selections`
--
ALTER TABLE `career_selections`
  MODIFY `id` int UNSIGNED NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `competencies`
--
ALTER TABLE `competencies`
  MODIFY `id` int UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=17;

--
-- AUTO_INCREMENT for table `competency_profiles`
--
ALTER TABLE `competency_profiles`
  MODIFY `id` int UNSIGNED NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `competency_scores`
--
ALTER TABLE `competency_scores`
  MODIFY `id` int UNSIGNED NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `courses`
--
ALTER TABLE `courses`
  MODIFY `id` int UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=27;

--
-- AUTO_INCREMENT for table `learning_resources`
--
ALTER TABLE `learning_resources`
  MODIFY `id` int UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=17;

--
-- AUTO_INCREMENT for table `recommendation_items`
--
ALTER TABLE `recommendation_items`
  MODIFY `id` int UNSIGNED NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `recommendation_runs`
--
ALTER TABLE `recommendation_runs`
  MODIFY `id` int UNSIGNED NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `scoring_configurations`
--
ALTER TABLE `scoring_configurations`
  MODIFY `id` int UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT for table `skill_gap_results`
--
ALTER TABLE `skill_gap_results`
  MODIFY `id` int UNSIGNED NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `student_profiles`
--
ALTER TABLE `student_profiles`
  MODIFY `id` int UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT for table `users`
--
ALTER TABLE `users`
  MODIFY `id` int UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `academic_records`
--
ALTER TABLE `academic_records`
  ADD CONSTRAINT `fk_academic_records_course` FOREIGN KEY (`course_id`) REFERENCES `courses` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_academic_records_student` FOREIGN KEY (`student_id`) REFERENCES `student_profiles` (`id`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `assessment_questions`
--
ALTER TABLE `assessment_questions`
  ADD CONSTRAINT `fk_assessment_questions_competency` FOREIGN KEY (`competency_id`) REFERENCES `competencies` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE;

--
-- Constraints for table `assessment_responses`
--
ALTER TABLE `assessment_responses`
  ADD CONSTRAINT `fk_assessment_responses_question` FOREIGN KEY (`question_id`) REFERENCES `assessment_questions` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_assessment_responses_session` FOREIGN KEY (`session_id`) REFERENCES `assessment_sessions` (`id`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `assessment_sessions`
--
ALTER TABLE `assessment_sessions`
  ADD CONSTRAINT `fk_assessment_sessions_student` FOREIGN KEY (`student_id`) REFERENCES `student_profiles` (`id`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `career_competencies`
--
ALTER TABLE `career_competencies`
  ADD CONSTRAINT `fk_career_competencies_career` FOREIGN KEY (`career_id`) REFERENCES `careers` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_career_competencies_competency` FOREIGN KEY (`competency_id`) REFERENCES `competencies` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE;

--
-- Constraints for table `career_selections`
--
ALTER TABLE `career_selections`
  ADD CONSTRAINT `fk_career_selections_item` FOREIGN KEY (`item_id`) REFERENCES `recommendation_items` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_career_selections_run` FOREIGN KEY (`run_id`) REFERENCES `recommendation_runs` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_career_selections_student` FOREIGN KEY (`student_id`) REFERENCES `student_profiles` (`id`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `competency_profiles`
--
ALTER TABLE `competency_profiles`
  ADD CONSTRAINT `fk_competency_profiles_config` FOREIGN KEY (`config_id`) REFERENCES `scoring_configurations` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_competency_profiles_session` FOREIGN KEY (`session_id`) REFERENCES `assessment_sessions` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_competency_profiles_student` FOREIGN KEY (`student_id`) REFERENCES `student_profiles` (`id`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `competency_scores`
--
ALTER TABLE `competency_scores`
  ADD CONSTRAINT `fk_competency_scores_competency` FOREIGN KEY (`competency_id`) REFERENCES `competencies` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_competency_scores_profile` FOREIGN KEY (`profile_id`) REFERENCES `competency_profiles` (`id`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `course_competencies`
--
ALTER TABLE `course_competencies`
  ADD CONSTRAINT `fk_course_competencies_competency` FOREIGN KEY (`competency_id`) REFERENCES `competencies` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_course_competencies_course` FOREIGN KEY (`course_id`) REFERENCES `courses` (`id`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `recommendation_items`
--
ALTER TABLE `recommendation_items`
  ADD CONSTRAINT `fk_recommendation_items_career` FOREIGN KEY (`career_id`) REFERENCES `careers` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_recommendation_items_run` FOREIGN KEY (`run_id`) REFERENCES `recommendation_runs` (`id`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `recommendation_runs`
--
ALTER TABLE `recommendation_runs`
  ADD CONSTRAINT `fk_recommendation_runs_profile` FOREIGN KEY (`profile_id`) REFERENCES `competency_profiles` (`id`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `resource_competencies`
--
ALTER TABLE `resource_competencies`
  ADD CONSTRAINT `fk_resource_competencies_competency` FOREIGN KEY (`competency_id`) REFERENCES `competencies` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_resource_competencies_resource` FOREIGN KEY (`resource_id`) REFERENCES `learning_resources` (`id`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `skill_gap_results`
--
ALTER TABLE `skill_gap_results`
  ADD CONSTRAINT `fk_skill_gap_results_competency` FOREIGN KEY (`competency_id`) REFERENCES `competencies` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_skill_gap_results_selection` FOREIGN KEY (`selection_id`) REFERENCES `career_selections` (`id`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `student_profiles`
--
ALTER TABLE `student_profiles`
  ADD CONSTRAINT `fk_student_profiles_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
