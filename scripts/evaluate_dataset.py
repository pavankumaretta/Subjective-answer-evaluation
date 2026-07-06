#!/usr/bin/env python3
"""Evaluate a saved model against a labeled CSV dataset."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, classification_report, f1_score

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.ml.features import FeatureExtractor
from app.ml.modeling import LABEL_TO_ID, ModelBundle


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--model", type=Path, default=Path("models/best_model.joblib"))
    parser.add_argument("--output", type=Path, default=Path("reports/evaluation_report.json"))
    args = parser.parse_args()

    bundle = ModelBundle.load(args.model)
    frame = pd.read_csv(args.data).dropna(subset=["reference_answer", "student_answer", "label"])
    rows = []
    for record in frame.to_dict(orient="records"):
        record["rubric_keywords"] = str(record.get("rubric_keywords", "")).split("|")
        rows.append(record)
    y = np.asarray([LABEL_TO_ID[row["label"]] for row in rows])
    extractor = FeatureExtractor(
        bundle.metadata.get("transformer_model") or "sentence-transformers/bert-base-nli-mean-tokens",
        enable_bert=bool(bundle.metadata.get("bert_enabled")),
    )
    X = extractor.transform(rows)
    pred = bundle.model.predict(X)
    report = {
        "rows": len(rows),
        "accuracy": float(accuracy_score(y, pred)),
        "macro_f1": float(f1_score(y, pred, average="macro")),
        "classification_report": classification_report(y, pred, target_names=["incorrect", "partial", "correct"], output_dict=True),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
