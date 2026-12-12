from .scoring import DomainError


def _calculate_match_score(competency_scores, career_matrix):
    # career_matrix: list of dicts: competency_id, target_score, weight
    if not career_matrix:
        raise DomainError("Matriks kompetensi profesi belum diisi.")
    total_weight = sum(row["weight"] for row in career_matrix)
    if abs(total_weight - 1.0) > 1e-6:
        raise DomainError("Jumlah bobot indikator setiap profesi harus sama dengan 1,00.")
    weighted = 0.0
    explanation = []
    for row in career_matrix:
        cid = row["competency_id"]
        target = row["target_score"]
        weight = row["weight"]
        if cid not in competency_scores:
            raise DomainError(f"Skor kompetensi {cid} belum tersedia.")
        ratio = 1.0 if target == 0 else min(competency_scores[cid] / target, 1.0)
        contribution = ratio * weight
        weighted += contribution
        explanation.append({
            "competency_id": cid,
            "current_score": round(competency_scores[cid], 2),
            "target_score": target,
            "weight": weight,
            "contribution": round(contribution * 100, 2),
        })
    return weighted * 100, explanation


def calculate_match_score(competency_scores, career_matrix):
    score, explanation = _calculate_match_score(competency_scores, career_matrix)
    return round(score, 2), explanation


def rank_careers(competency_scores, careers_with_matrix):
    ranked = []
    for career, matrix in careers_with_matrix:
        exact_score, explanation = _calculate_match_score(competency_scores, matrix)
        highest_weight = max(row["weight"] for row in matrix)
        strongest_indicator_score = max(
            competency_scores[row["competency_id"]]
            for row in matrix
            if row["weight"] == highest_weight
        )
        ranked.append({
            "career": career,
            "match_score": round(exact_score, 2),
            "explanation": explanation,
            "strongest_indicator_score": strongest_indicator_score,
            "_rank_score": exact_score,
        })
    ranked.sort(key=lambda item: (
        -item["_rank_score"],
        -item["strongest_indicator_score"],
        item["career"].name.casefold(),
    ))
    return [
        {key: value for key, value in item.items() if key != "_rank_score"}
        for item in ranked[:3]
    ]
