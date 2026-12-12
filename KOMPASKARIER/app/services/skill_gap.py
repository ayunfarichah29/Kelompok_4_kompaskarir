from .scoring import DomainError


def calculate_skill_gaps(competency_scores, career_matrix):
    if not career_matrix:
        raise DomainError("Matriks kompetensi profesi belum diisi.")
    results = []
    for row in career_matrix:
        cid = row["competency_id"]
        if cid not in competency_scores:
            raise DomainError(f"Skor kompetensi {cid} belum tersedia.")
        current = competency_scores[cid]
        target = row["target_score"]
        gap = max(target - current, 0)
        results.append({
            "competency_id": cid,
            "current_score": round(current, 2),
            "target_score": target,
            "gap_value": round(gap, 2),
            "priority_score": round(gap * row["weight"], 2),
            "status": "NEEDS_IMPROVEMENT" if gap > 0 else "MEETS",
        })
    return sorted(results, key=lambda item: item["priority_score"], reverse=True)
