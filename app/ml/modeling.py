"""Training and inference model helpers."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any

import joblib
import numpy as np
from sklearn.base import ClassifierMixin

LABEL_TO_ID = {"incorrect": 0, "partial": 1, "correct": 2}
ID_TO_LABEL = {value: key for key, value in LABEL_TO_ID.items()}


@dataclass
class ModelBundle:
    model: ClassifierMixin
    feature_names: list[str]
    label_to_id: dict[str, int]
    metadata: dict[str, Any]

    def save(self, model_path: Path, metadata_path: Path) -> None:
        model_path.parent.mkdir(parents=True, exist_ok=True)
        metadata_path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(self, model_path)
        metadata_path.write_text(json.dumps(self.metadata, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, model_path: Path) -> "ModelBundle":
        return joblib.load(model_path)

    def predict(self, features: np.ndarray) -> tuple[str, dict[str, float]]:
        predicted_id = int(self.model.predict(features.reshape(1, -1))[0])
        probabilities: dict[str, float] = {}
        if hasattr(self.model, "predict_proba"):
            values = self.model.predict_proba(features.reshape(1, -1))[0]
            classes = [int(item) for item in self.model.classes_]
            probabilities = {ID_TO_LABEL[class_id]: float(prob) for class_id, prob in zip(classes, values)}
        else:
            probabilities = {ID_TO_LABEL[predicted_id]: 1.0}
        return ID_TO_LABEL[predicted_id], probabilities
