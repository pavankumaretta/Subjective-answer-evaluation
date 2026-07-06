"""Business logic for evaluating a student answer."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from app.ml.features import FeatureExtractor
from app.schemas import EvaluationRequest
from app.services.model_store import ModelStore

LABEL_SCORE_RANGES = {
    "incorrect": (0.0, 0.35),
    "partial": (0.35, 0.75),
    "correct": (0.75, 1.0),
}


@dataclass
class AnswerEvaluator:
    feature_extractor: FeatureExtractor
    model_store: ModelStore

    def evaluate(self, request: EvaluationRequest) -> dict[str, Any]:
        features = self.feature_extractor.extract_one(
            request.reference_answer,
            request.student_answer,
            request.rubric_keywords,
        )
        model = self.model_store.get()
        label, probabilities = model.predict(features)
        confidence = max(probabilities.values()) if probabilities else 0.0
        lower, upper = LABEL_SCORE_RANGES[label]
        normalized = lower + (upper - lower) * confidence
        score = round(min(request.max_score, normalized * request.max_score), 2)

        feature_map = {
            name: round(float(value), 4)
            for name, value in zip(self.feature_extractor.feature_names, features)
        }
        feedback = self._feedback(label, feature_map)
        return {
            "label": label,
            "score": score,
            "max_score": request.max_score,
            "confidence": round(confidence, 4),
            "class_probabilities": {key: round(value, 4) for key, value in probabilities.items()},
            "feedback": feedback,
            "explanation": {
                "semantic_similarity": feature_map["bert_similarity"] or feature_map["tfidf_similarity"],
                "lexical_overlap": feature_map["jaccard_similarity"],
                "reference_concept_recall": feature_map["reference_token_recall"],
                "rubric_keyword_coverage": feature_map["keyword_coverage"],
                "numeric_consistency": feature_map["numeric_consistency"],
            },
            "disclaimer": "Use this score as decision support, not as the sole basis for grading.",
        }

    @staticmethod
    def _feedback(label: str, features: dict[str, float]) -> list[str]:
        messages: list[str] = []
        if label == "correct":
            messages.append("The response is substantially aligned with the reference answer.")
        elif label == "partial":
            messages.append("The response captures part of the expected answer but omits important concepts.")
        else:
            messages.append("The response has limited alignment with the expected answer.")

        if features["reference_token_recall"] < 0.45:
            messages.append("Include more of the core concepts covered by the reference answer.")
        if features["keyword_coverage"] < 0.5:
            messages.append("Address the rubric keywords more explicitly.")
        if features["numeric_consistency"] < 1.0:
            messages.append("Verify numerical values and units against the reference answer.")
        if features["negation_alignment"] < 1.0:
            messages.append("Review wording that may reverse or negate the intended meaning.")
        return messages
