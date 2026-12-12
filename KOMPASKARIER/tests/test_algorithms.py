import pytest
from types import SimpleNamespace
from app.services.scoring import normalize_likert, calculate_composite, DomainError
from app.services.recommendation import calculate_match_score, rank_careers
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

def test_recommendation_tie_breaks_by_highest_weight_indicator_then_name():
    careers = [
        (
            SimpleNamespace(name="Alpha"),
            [
                {"competency_id": 3, "target_score": 100, "weight": .60},
                {"competency_id": 4, "target_score": 100, "weight": .40},
            ],
        ),
        (
            SimpleNamespace(name="Zulu"),
            [
                {"competency_id": 1, "target_score": 100, "weight": .60},
                {"competency_id": 2, "target_score": 100, "weight": .40},
            ],
        ),
        (
            SimpleNamespace(name="Beta"),
            [
                {"competency_id": 5, "target_score": 100, "weight": .60},
                {"competency_id": 6, "target_score": 100, "weight": .40},
            ],
        ),
    ]

    ranked = rank_careers(
        {1: 90, 2: 70, 3: 70, 4: 100, 5: 90, 6: 70},
        careers,
    )

    assert [item["career"].name for item in ranked] == ["Beta", "Zulu", "Alpha"]
    assert all(item["match_score"] == 82.0 for item in ranked)

def test_recommendation_ranks_unrounded_scores_before_tie_breaks():
    careers = [
        (
            SimpleNamespace(name="Alpha"),
            [
                {"competency_id": 1, "target_score": 100, "weight": .50},
                {"competency_id": 2, "target_score": 100, "weight": .50},
            ],
        ),
        (
            SimpleNamespace(name="Zulu"),
            [
                {"competency_id": 3, "target_score": 100, "weight": .50},
                {"competency_id": 4, "target_score": 100, "weight": .50},
            ],
        ),
    ]

    ranked = rank_careers(
        {1: 90.009, 2: 89.991, 3: 90.007, 4: 90.001},
        careers,
    )

    assert [item["career"].name for item in ranked] == ["Zulu", "Alpha"]
    assert [item["match_score"] for item in ranked] == [90.0, 90.0]

def test_skill_gap():
    result = calculate_skill_gaps({1: 77}, [
        {"competency_id": 1, "target_score": 80, "weight": 1.0}
    ])
    assert result[0]["gap_value"] == 3
    assert result[0]["status"] == "NEEDS_IMPROVEMENT"

def test_skill_gap_meets_target_and_reports_missing_score():
    result = calculate_skill_gaps({1: 85}, [
        {"competency_id": 1, "target_score": 80, "weight": 1.0}
    ])
    assert result[0]["gap_value"] == 0
    assert result[0]["status"] == "MEETS"

    with pytest.raises(DomainError, match="belum tersedia"):
        calculate_skill_gaps({}, [
            {"competency_id": 1, "target_score": 80, "weight": 1.0}
        ])

def test_invalid_likert():
    with pytest.raises(DomainError):
        normalize_likert([6], [False])
