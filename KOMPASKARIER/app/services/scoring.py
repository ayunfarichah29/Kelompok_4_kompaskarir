from collections import defaultdict

class DomainError(ValueError):
    pass

def normalize_likert(raw_scores, reverse_flags):
    if not raw_scores:
        raise DomainError("Jawaban asesmen belum tersedia.")
    adjusted = []
    for raw, reverse in zip(raw_scores, reverse_flags):
        if not isinstance(raw, int) or raw < 1 or raw > 5:
            raise DomainError("Jawaban Likert harus berupa bilangan bulat 1 sampai 5.")
        adjusted.append(6 - raw if reverse else raw)
    mean_score = sum(adjusted) / len(adjusted)
    return ((mean_score - 1) / 4) * 100

def calculate_composite(likert_score, academic_score, likert_weight=0.80, academic_weight=0.20):
    if abs((likert_weight + academic_weight) - 1.0) > 1e-9:
        raise DomainError("Total bobot scoring harus sama dengan 1,00.")
    for value in (likert_score, academic_score):
        if value < 0 or value > 100:
            raise DomainError("Sub-skor harus berada pada rentang 0 sampai 100.")
    return likert_weight * likert_score + academic_weight * academic_score

def weighted_academic_scores(records, course_maps):
    # records: {course_id: numeric_score}; course_maps: {competency_id: [(course_id, relevance_weight)]}
    output = {}
    for competency_id, mappings in course_maps.items():
        available = [(records[cid], weight) for cid, weight in mappings if cid in records]
        if not available:
            raise DomainError(f"Nilai akademik belum dipetakan untuk kompetensi ID {competency_id}.")
        total_weight = sum(weight for _, weight in available)
        if total_weight <= 0:
            raise DomainError("Bobot relevansi mata kuliah harus positif.")
        output[competency_id] = sum(score * weight for score, weight in available) / total_weight
    return output
