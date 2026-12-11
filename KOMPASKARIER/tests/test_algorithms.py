import pytest
from app.services.scoring import normalize_likert, calculate_composite, DomainError
from app.services.recommendation import calculate_match_score
from app.services.skill_gap import calculate_skill_gaps

def test_reverse_scoring_and_normalization():
    assert normalize_likert([5], [True]) == 0
    assert normalize_likert([5], [False]) == 100

def test_composite_80_20():
    assert calculate_composite(75, 85) == 77.0

def test_recommendation_weighted_match():
    score, _ = calculate_match_score(
        {1: 77.0, 2: 86.0, 3: 80.0},
        [
            {"competency_id": 1, "target_score": 80, "weight": .40},
            {"competency_id": 2, "target_score": 80, "weight": .35},
            {"competency_id": 3, "target_score": 75, "weight": .25},
        ],
    )
    assert score == 98.5

def test_skill_gap():
    result = calculate_skill_gaps({1: 77}, [
        {"competency_id": 1, "target_score": 80, "weight": 1.0}
    ])
    assert result[0]["gap_value"] == 3
    assert result[0]["status"] == "NEEDS_IMPROVEMENT"

def test_invalid_likert():
    with pytest.raises(DomainError):
        normalize_likert([6], [False])
