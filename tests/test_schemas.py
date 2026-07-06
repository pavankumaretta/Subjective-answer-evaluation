import pytest

from app.schemas import EvaluationRequest


def test_request_validation():
    request = EvaluationRequest.from_json(
        {
            "question": "Q",
            "reference_answer": "Reference",
            "student_answer": "Student",
            "max_score": 5,
            "rubric_keywords": ["one", "two"],
        }
    )
    assert request.max_score == 5
    assert request.rubric_keywords == ("one", "two")


def test_invalid_max_score():
    with pytest.raises(ValueError):
        EvaluationRequest.from_json(
            {
                "question": "Q",
                "reference_answer": "Reference",
                "student_answer": "Student",
                "max_score": 0,
            }
        )
