"""Thread-safe lazy model loading with an interpretable fallback scorer."""

from __future__ import annotations

import logging
from pathlib import Path
from threading import Lock

import numpy as np

from app.ml.modeling import ModelBundle

LOGGER = logging.getLogger(__name__)


class RuleBasedFallback:
    """Deterministic fallback used before a trained model is available."""

    def predict(self, features: np.ndarray) -> tuple[str, dict[str, float]]:
        # Weighted score over semantic/lexical/rubric features.
        bert, tfidf, jaccard, recall, keyword, length_ratio, numeric, negation, _ = features.tolist()
        semantic = bert if bert > 0 else tfidf
        combined = (
            0.35 * semantic
            + 0.20 * tfidf
            + 0.12 * jaccard
            + 0.15 * recall
            + 0.08 * keyword
            + 0.04 * length_ratio
            + 0.03 * numeric
            + 0.03 * negation
        )
        if combined >= 0.68:
            label = "correct"
        elif combined >= 0.34:
            label = "partial"
        else:
            label = "incorrect"
        confidence = min(0.95, 0.55 + abs(combined - 0.5))
        remaining = max(0.0, 1.0 - confidence)
        probabilities = {"incorrect": remaining / 2, "partial": remaining / 2, "correct": remaining / 2}
        probabilities[label] = confidence
        return label, probabilities


class ModelStore:
    def __init__(self, model_path: Path):
        self.model_path = model_path
        self._model = None
        self._lock = Lock()

    def get(self):
        if self._model is not None:
            return self._model
        with self._lock:
            if self._model is None:
                if self.model_path.exists():
                    self._model = ModelBundle.load(self.model_path)
                    LOGGER.info("Loaded trained model from %s", self.model_path)
                else:
                    LOGGER.warning("No trained model found at %s; using fallback scorer", self.model_path)
                    self._model = RuleBasedFallback()
        return self._model
