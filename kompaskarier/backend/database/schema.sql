-- Skema database KompasKarier (SQL standar; diuji dengan SQLite, kompatibel MySQL/PostgreSQL dengan penyesuaian tipe AUTOINCREMENT)

CREATE TABLE IF NOT EXISTS users (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  name          VARCHAR(100) NOT NULL,
  email         VARCHAR(255) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role          VARCHAR(10)  NOT NULL DEFAULT 'STUDENT' CHECK (role IN ('STUDENT','ADMIN')),
  nim           VARCHAR(20),
  semester      INTEGER,
  university    VARCHAR(120),
  bio           TEXT,
  created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS skills (
  code  VARCHAR(40) PRIMARY KEY,
  label VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS courses (
  code       VARCHAR(40) PRIMARY KEY,
  name       VARCHAR(120) NOT NULL,
  skill_code VARCHAR(40) NOT NULL REFERENCES skills(code)
);

CREATE TABLE IF NOT EXISTS questions (
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  text       VARCHAR(300) NOT NULL,
  skill_code VARCHAR(40) NOT NULL REFERENCES skills(code),
  is_active  BOOLEAN DEFAULT 1
);

CREATE TABLE IF NOT EXISTS professions (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  name        VARCHAR(120) NOT NULL,
  description TEXT
);

-- Target skor dan bobot per skill untuk tiap profesi (UC11)
CREATE TABLE IF NOT EXISTS profession_targets (
  profession_id INTEGER NOT NULL REFERENCES professions(id) ON DELETE CASCADE,
  skill_code    VARCHAR(40) NOT NULL REFERENCES skills(code),
  target        INTEGER NOT NULL CHECK (target BETWEEN 0 AND 100),
  weight        REAL NOT NULL DEFAULT 1,
  PRIMARY KEY (profession_id, skill_code)
);

CREATE TABLE IF NOT EXISTS activities (
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  title      VARCHAR(200) NOT NULL,
  type       VARCHAR(40) NOT NULL,
  skill_code VARCHAR(40) NOT NULL REFERENCES skills(code)
);

CREATE TABLE IF NOT EXISTS assessments (
  id                    INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id               INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  academic_json         TEXT NOT NULL,   -- nilai mata kuliah (JSON)
  answers_json          TEXT NOT NULL,   -- jawaban Likert (JSON)
  profile_json          TEXT NOT NULL,   -- profil komposit 80:20 (JSON)
  ranking_json          TEXT NOT NULL,   -- top-3 profesi (JSON)
  chosen_profession_id  INTEGER REFERENCES professions(id),
  created_at            TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_assessments_user ON assessments(user_id);
