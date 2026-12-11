"""UC02–UC09: profil, asesmen, rekomendasi, skill gap, kegiatan, riwayat."""
import json

from fastapi import HTTPException

from config.settings import CONFIG
from controllers import catalog_controller as cat
from controllers.auth_controller import public_user
from database.connection import get_conn
from models import prediction_model as pm


def update_profile(user: dict, data) -> dict:
    with get_conn() as c:
        c.execute("UPDATE users SET name=?, nim=?, semester=?, university=?, bio=? WHERE id=?",
                  (data.name, data.nim, data.semester, data.university, data.bio, user["id"]))
        return public_user(dict(c.execute("SELECT * FROM users WHERE id=?", (user["id"],)).fetchone()))


def _serialize(row) -> dict:
    return {"id": row["id"], "created_at": row["created_at"], "academic": json.loads(row["academic_json"]),
            "answers": json.loads(row["answers_json"]), "profile": json.loads(row["profile_json"]),
            "ranking": json.loads(row["ranking_json"]), "chosen_profession_id": row["chosen_profession_id"]}


def submit_assessment(user: dict, data) -> dict:
    courses, questions = cat.courses(), cat.questions()
    if any(not 0 <= data.academic.get(c["id"], -1) <= 100 for c in courses):
        raise HTTPException(422, "Semua nilai akademik wajib diisi (0–100)")
    if any(data.answers.get(q["id"]) not in (1, 2, 3, 4, 5) for q in questions):
        raise HTTPException(422, "Semua pertanyaan wajib dijawab (1–5)")
    academic_by_skill = {c["skill"]: data.academic[c["id"]] for c in courses}
    assessment = pm.likert_to_scores(data.answers, questions)
    profile = pm.composite_profile(academic_by_skill, assessment, list(cat.skills()), CONFIG["composite_weights"])
    ranking = pm.rank_professions(profile, cat.professions(), CONFIG["top_recommendations"])
    with get_conn() as c:
        cur = c.execute("INSERT INTO assessments (user_id, academic_json, answers_json, profile_json, ranking_json) VALUES (?,?,?,?,?)",
                        (user["id"], json.dumps(data.academic), json.dumps(data.answers), json.dumps(profile), json.dumps(ranking)))
        return _serialize(c.execute("SELECT * FROM assessments WHERE id=?", (cur.lastrowid,)).fetchone())


def history(user: dict) -> list:
    with get_conn() as c:
        return [_serialize(r) for r in c.execute("SELECT * FROM assessments WHERE user_id=? ORDER BY id DESC", (user["id"],))]


def _own(user: dict, aid: int):
    with get_conn() as c:
        row = c.execute("SELECT * FROM assessments WHERE id=? AND user_id=?", (aid, user["id"])).fetchone()
    if not row:
        raise HTTPException(404, "Hasil tidak ditemukan")
    return row


def detail(user: dict, aid: int) -> dict:
    result = _serialize(_own(user, aid))
    profs = {p["id"]: p for p in cat.professions()}
    chosen_id = result["chosen_profession_id"] or result["ranking"][0]["profession_id"]
    chosen = profs.get(chosen_id)
    gaps = pm.skill_gap(result["profile"], chosen) if chosen else []
    return {**result, "chosen": chosen, "skill_gap": gaps, "activities": pm.recommend_activities(gaps, cat.activities())}


def choose(user: dict, aid: int, profession_id: int) -> dict:
    _own(user, aid)
    with get_conn() as c:
        c.execute("UPDATE assessments SET chosen_profession_id=? WHERE id=?", (profession_id, aid))
    return detail(user, aid)
