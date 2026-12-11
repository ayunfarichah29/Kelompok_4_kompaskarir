"""Model prediksi KompasKarier — identik dengan frontend src/services/prediction.ts.

UC05: profil komposit = 20% nilai akademik + 80% asesmen Likert.
UC06: kecocokan = 100 - rata-rata tertimbang kekurangan terhadap target profesi.
UC07: skill gap per profesi. UC08: kegiatan untuk gap terbesar.
"""
from typing import Dict, List


def likert_to_scores(answers: Dict[int, int], questions: List[dict]) -> Dict[str, float]:
    total: Dict[str, float] = {}
    count: Dict[str, int] = {}
    for q in questions:
        a = answers.get(q["id"])
        if a is None:
            continue
        total[q["skill"]] = total.get(q["skill"], 0) + (a - 1) / 4 * 100
        count[q["skill"]] = count.get(q["skill"], 0) + 1
    return {k: total[k] / count[k] for k in total}


def composite_profile(academic: Dict[str, float], assessment: Dict[str, float], skills: List[str], w: dict) -> Dict[str, int]:
    return {s: round(w["academic"] * academic.get(s, 0) + w["assessment"] * assessment.get(s, 0)) for s in skills}


def match_score(profile: Dict[str, float], prof: dict) -> int:
    total_w = penalty = 0.0
    for skill, target in prof["targets"].items():
        w = prof["weights"].get(skill, 1)
        total_w += w
        penalty += w * max(target - profile.get(skill, 0), 0)
    return 0 if total_w == 0 else round(max(0, 100 - penalty / total_w))


def rank_professions(profile: Dict[str, float], professions: List[dict], n: int = 3) -> List[dict]:
    ranked = [{"profession_id": p["id"], "match": match_score(profile, p)} for p in professions]
    return sorted(ranked, key=lambda r: r["match"], reverse=True)[:n]


def skill_gap(profile: Dict[str, float], prof: dict) -> List[dict]:
    rows = [{"skill": s, "target": t, "score": profile.get(s, 0), "gap": max(t - profile.get(s, 0), 0)} for s, t in prof["targets"].items()]
    return sorted(rows, key=lambda r: r["gap"], reverse=True)


def recommend_activities(gaps: List[dict], activities: List[dict], limit: int = 6) -> List[dict]:
    order = [g["skill"] for g in gaps if g["gap"] > 0]
    picked = [a for a in activities if a["skill"] in order]
    return sorted(picked, key=lambda a: order.index(a["skill"]))[:limit]
