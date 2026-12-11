// Lapisan data frontend. Menyimpan data di browser (mode demo) dengan bentuk
// yang sama seperti respons REST API backend (lihat backend/routes).
import seed from "@/config/kompaskarier-data.json";
import {
  compositeProfile,
  likertToScores,
  rankProfessions,
  type Activity,
  type Profession,
  type Ranked,
  type SkillScores,
} from "./prediction";

export type Role = "STUDENT" | "ADMIN";
export interface User {
  id: number;
  name: string;
  email: string;
  password: string;
  role: Role;
  nim?: string;
  semester?: number;
  university?: string;
  bio?: string;
  createdAt: string;
}
export interface Question { id: number; text: string; skill: string }
export interface AssessmentResult {
  id: number;
  userId: number;
  createdAt: string;
  academic: Record<string, number>;
  answers: Record<number, number>;
  profile: SkillScores;
  ranking: Ranked[];
  chosenProfessionId?: number;
}
interface DB {
  users: User[];
  questions: Question[];
  professions: Profession[];
  activities: Activity[];
  results: AssessmentResult[];
}

export const SKILLS = seed.skills as Record<string, string>;
export const COURSES = seed.courses;
export const WEIGHTS = seed.compositeWeights;
const KEY = "kompaskarier-db-v1";
const SESSION = "kompaskarier-session";

function fresh(): DB {
  return {
    users: [
      { id: 1, name: "Admin Sistem", email: "admin@kompaskarier.id", password: "admin123", role: "ADMIN", createdAt: new Date().toISOString() },
      { id: 2, name: "Mahasiswa Demo", email: "mahasiswa@kompaskarier.id", password: "mahasiswa123", role: "STUDENT", nim: "2201001", semester: 5, university: "Universitas Nusantara", createdAt: new Date().toISOString() },
    ],
    questions: seed.questions,
    professions: seed.professions as Profession[],
    activities: seed.activities,
    results: [],
  };
}
function load(): DB {
  const raw = localStorage.getItem(KEY);
  if (raw) return JSON.parse(raw) as DB;
  const db = fresh();
  save(db);
  return db;
}
function save(db: DB) {
  localStorage.setItem(KEY, JSON.stringify(db));
  window.dispatchEvent(new Event("kk-change"));
}
const nextId = (rows: { id: number }[]) => rows.reduce((m, r) => Math.max(m, r.id), 0) + 1;

// ---------- Auth (UC01) ----------
export const auth = {
  current(): User | null {
    const id = localStorage.getItem(SESSION);
    if (!id) return null;
    return load().users.find((u) => u.id === Number(id)) ?? null;
  },
  login(email: string, password: string): User {
    const u = load().users.find((x) => x.email.toLowerCase() === email.toLowerCase() && x.password === password);
    if (!u) throw new Error("Email atau kata sandi salah.");
    localStorage.setItem(SESSION, String(u.id));
    window.dispatchEvent(new Event("kk-change"));
    return u;
  },
  register(name: string, email: string, password: string): User {
    const db = load();
    if (db.users.some((u) => u.email.toLowerCase() === email.toLowerCase())) throw new Error("Email sudah terdaftar.");
    const u: User = { id: nextId(db.users), name, email, password, role: "STUDENT", createdAt: new Date().toISOString() };
    db.users.push(u);
    save(db);
    localStorage.setItem(SESSION, String(u.id));
    return u;
  },
  logout() {
    localStorage.removeItem(SESSION);
    window.dispatchEvent(new Event("kk-change"));
  },
};

// ---------- Generic CRUD ----------
type Table = "users" | "questions" | "professions" | "activities";
export const data = {
  list<T extends Table>(t: T): DB[T] {
    return load()[t];
  },
  upsert<T extends Table>(t: T, row: DB[T][number]) {
    const db = load();
    const rows = db[t] as { id: number }[];
    const r = row as { id: number };
    const i = rows.findIndex((x) => x.id === r.id);
    if (i >= 0) rows[i] = r;
    else rows.push({ ...r, id: nextId(rows) });
    save(db);
  },
  remove(t: Table, id: number) {
    const db = load();
    (db[t] as { id: number }[]) = (db[t] as { id: number }[]).filter((x) => x.id !== id);
    if (t === "users") db.results = db.results.filter((r) => r.userId !== id);
    save(db);
  },
  updateUser(id: number, patch: Partial<User>) {
    const db = load();
    const u = db.users.find((x) => x.id === id);
    if (u) Object.assign(u, patch);
    save(db);
  },
  reset() {
    save(fresh());
  },
};

// ---------- Asesmen & hasil (UC03–UC09) ----------
export const assessments = {
  submit(userId: number, academic: Record<string, number>, answers: Record<number, number>): AssessmentResult {
    const db = load();
    const academicBySkill: SkillScores = {};
    for (const c of COURSES) academicBySkill[c.skill] = academic[c.id] ?? 0;
    const assess = likertToScores(answers, db.questions);
    const profile = compositeProfile(academicBySkill, assess, Object.keys(SKILLS), WEIGHTS);
    const r: AssessmentResult = {
      id: nextId(db.results),
      userId,
      createdAt: new Date().toISOString(),
      academic,
      answers,
      profile,
      ranking: rankProfessions(profile, db.professions, 3),
    };
    db.results.push(r);
    save(db);
    return r;
  },
  history(userId: number) {
    return load().results.filter((r) => r.userId === userId).sort((a, b) => b.id - a.id);
  },
  all() {
    return load().results;
  },
  get(id: number) {
    return load().results.find((r) => r.id === id) ?? null;
  },
  choose(id: number, professionId: number) {
    const db = load();
    const r = db.results.find((x) => x.id === id);
    if (r) r.chosenProfessionId = professionId;
    save(db);
  },
};
