"""Request validation and response helpers."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


VALID_LABELS = {"incorrect", "partial", "correct"}


@dataclass(frozen=True)
class EvaluationRequest:
    question: str
    reference_answer: str
    student_answer: str
    max_score: float = 10.0
    rubric_keywords: tuple[str, ...] = ()

    @classmethod
    def from_json(cls, payload: dict[str, Any], max_chars: int = 20_000) -> "EvaluationRequest":
        if not isinstance(payload, dict):
            raise ValueError("Request body must be a JSON object.")

        required = ["question", "reference_answer", "student_answer"]
        missing = [field for field in required if not str(payload.get(field, "")).strip()]
        if missing:
            raise ValueError(f"Missing required fields: {', '.join(missing)}")

        question = str(payload["question"]).strip()
        reference = str(payload["reference_answer"]).strip()
        student = str(payload["student_answer"]).strip()
        total_chars = len(question) + len(reference) + len(student)
        if total_chars > max_chars:
            raise ValueError(f"Input exceeds the {max_chars}-character limit.")

        try:
            max_score = float(payload.get("max_score", 10.0))
        except (TypeError, ValueError) as exc:
            raise ValueError("max_score must be numeric.") from exc
        if not 0 < max_score <= 1000:
            raise ValueError("max_score must be greater than 0 and no more than 1000.")

        keywords_raw = payload.get("rubric_keywords", [])
        if keywords_raw is None:
            keywords_raw = []
        if not isinstance(keywords_raw, list):
            raise ValueError("rubric_keywords must be a JSON array of strings.")
        keywords = tuple(str(item).strip() for item in keywords_raw if str(item).strip())

        return cls(
            question=question,
            reference_answer=reference,
            student_answer=student,
            max_score=max_score,
            rubric_keywords=keywords,
        )
