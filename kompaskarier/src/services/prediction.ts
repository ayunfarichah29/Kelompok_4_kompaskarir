// Mesin prediksi KompasKarier (UC05: Hitung Profil Komposit 80:20).
// Logika yang sama diimplementasikan di backend/models/prediction_model.py.

export type SkillScores = Record<string, number>;

export interface Profession {
  id: number;
  name: string;
  description: string;
  targets: SkillScores;
  weights: SkillScores;
}

export interface Activity {
  id: number;
  title: string;
  type: string;
  skill: string;
}

export interface Ranked {
  professionId: number;
  match: number;
}

/** Skala Likert 1–5 → 0–100 per skill (rata-rata pertanyaan di skill itu). */
export function likertToScores(
  answers: Record<number, number>,
  questions: { id: number; skill: string }[],
): SkillScores {
  const sum: SkillScores = {};
  const count: SkillScores = {};
  for (const q of questions) {
    const a = answers[q.id];
    if (a === undefined) continue;
    sum[q.skill] = (sum[q.skill] ?? 0) + ((a - 1) / 4) * 100;
    count[q.skill] = (count[q.skill] ?? 0) + 1;
  }
  const out: SkillScores = {};
  for (const k of Object.keys(sum)) out[k] = (sum[k] ?? 0) / (count[k] ?? 1);
  return out;
}

/** Komposit = academic% × nilai akademik + assessment% × asesmen. */
export function compositeProfile(
  academic: SkillScores,
  assessment: SkillScores,
  skills: string[],
  w = { academic: 0.2, assessment: 0.8 },
): SkillScores {
  const out: SkillScores = {};
  for (const s of skills) {
    out[s] = Math.round(w.academic * (academic[s] ?? 0) + w.assessment * (assessment[s] ?? 0));
  }
  return out;
}

/** Kecocokan 0–100: 100 dikurangi rata-rata tertimbang kekurangan terhadap target. */
export function matchScore(profile: SkillScores, p: Profession): number {
  let totalW = 0;
  let penalty = 0;
  for (const [skill, target] of Object.entries(p.targets)) {
    const w = p.weights[skill] ?? 1;
    totalW += w;
    penalty += w * Math.max(target - (profile[skill] ?? 0), 0);
  }
  return totalW === 0 ? 0 : Math.round(Math.max(0, 100 - penalty / totalW));
}

/** UC06: urutkan profesi, kembalikan top-N (default 3). */
export function rankProfessions(profile: SkillScores, professions: Profession[], n = 3): Ranked[] {
  return professions
    .map((p) => ({ professionId: p.id, match: matchScore(profile, p) }))
    .sort((a, b) => b.match - a.match)
    .slice(0, n);
}

/** UC07: skill gap (target − skor, minimal 0), diurutkan dari gap terbesar. */
export function skillGap(profile: SkillScores, p: Profession) {
  return Object.entries(p.targets)
    .map(([skill, target]) => ({
      skill,
      target,
      score: profile[skill] ?? 0,
      gap: Math.max(target - (profile[skill] ?? 0), 0),
    }))
    .sort((a, b) => b.gap - a.gap);
}

/** UC08: kegiatan untuk skill dengan gap > 0, prioritas gap terbesar. */
export function recommendActivities(
  gaps: { skill: string; gap: number }[],
  activities: Activity[],
  limit = 6,
): Activity[] {
  const order = gaps.filter((g) => g.gap > 0).map((g) => g.skill);
  return activities
    .filter((a) => order.includes(a.skill))
    .sort((a, b) => order.indexOf(a.skill) - order.indexOf(b.skill))
    .slice(0, limit);
}
