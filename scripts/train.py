#!/usr/bin/env python3
"""Train Decision Tree, Random Forest, and XGBoost classifiers.

The script selects the best validation macro-F1 model, evaluates it on a held-
out test split, and saves the model bundle and JSON report.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.ml.features import FeatureExtractor
from app.ml.modeling import LABEL_TO_ID, ModelBundle


def load_rows(path: Path) -> tuple[list[dict], np.ndarray]:
    frame = pd.read_csv(path)
    required = {"reference_answer", "student_answer", "label"}
    missing = required - set(frame.columns)
    if missing:
        raise ValueError(f"Dataset missing columns: {sorted(missing)}")
    frame = frame.dropna(subset=["reference_answer", "student_answer", "label"]).copy()
    frame = frame[frame["label"].isin(LABEL_TO_ID)]
    rows = []
    for record in frame.to_dict(orient="records"):
        keywords = str(record.get("rubric_keywords", ""))
        record["rubric_keywords"] = [item for item in keywords.split("|") if item]
        rows.append(record)
    labels = np.asarray([LABEL_TO_ID[row["label"]] for row in rows], dtype=np.int64)
    return rows, labels


def candidate_models(seed: int):
    models = {
        "decision_tree": DecisionTreeClassifier(
            max_depth=8,
            min_samples_leaf=8,
            class_weight="balanced",
            random_state=seed,
        ),
        "random_forest": RandomForestClassifier(
            n_estimators=120,
            max_depth=14,
            min_samples_leaf=3,
            class_weight="balanced_subsample",
            n_jobs=2,
            random_state=seed,
        ),
    }
    try:
        from xgboost import XGBClassifier

        models["xgboost"] = XGBClassifier(
            n_estimators=60,
            max_depth=5,
            learning_rate=0.08,
            subsample=0.9,
            colsample_bytree=0.9,
            objective="multi:softprob",
            eval_metric="mlogloss",
            tree_method="hist",
            n_jobs=2,
            random_state=seed,
        )
    except Exception as exc:
        print(f"XGBoost unavailable; continuing with sklearn models: {exc}")
    return models


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=Path("data/synthetic_answers.csv"))
    parser.add_argument("--model-out", type=Path, default=Path("models/best_model.joblib"))
    parser.add_argument("--metadata-out", type=Path, default=Path("models/model_metadata.json"))
    parser.add_argument("--report-out", type=Path, default=Path("reports/test_report.json"))
    parser.add_argument("--enable-bert", action="store_true", help="Load sentence-transformers features. Downloads may be required.")
    parser.add_argument("--transformer-model", default="sentence-transformers/bert-base-nli-mean-tokens")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    rows, labels = load_rows(args.data)
    indices = np.arange(len(rows))
    train_val_idx, test_idx = train_test_split(indices, test_size=0.2, stratify=labels, random_state=args.seed)
    train_idx, val_idx = train_test_split(train_val_idx, test_size=0.2, stratify=labels[train_val_idx], random_state=args.seed)

    extractor = FeatureExtractor(args.transformer_model, enable_bert=args.enable_bert)
    print(f"Extracting {len(rows):,} rows; BERT enabled={args.enable_bert}")
    X = extractor.transform(rows)
    actual_bert_enabled = bool(extractor.bert.available)
    if args.enable_bert and not actual_bert_enabled:
        print("Requested BERT features were unavailable; training continued with lexical features.")
    y = labels

    results = {}
    best_name = None
    best_model = None
    best_f1 = -1.0
    for name, model in candidate_models(args.seed).items():
        model.fit(X[train_idx], y[train_idx])
        val_pred = model.predict(X[val_idx])
        val_f1 = float(f1_score(y[val_idx], val_pred, average="macro"))
        val_accuracy = float(accuracy_score(y[val_idx], val_pred))
        results[name] = {"validation_macro_f1": val_f1, "validation_accuracy": val_accuracy}
        print(f"{name}: validation macro-F1={val_f1:.4f}, accuracy={val_accuracy:.4f}")
        if val_f1 > best_f1:
            best_name, best_model, best_f1 = name, model, val_f1

    assert best_model is not None and best_name is not None
    # Retrain the selected model on train + validation data.
    best_model.fit(X[train_val_idx], y[train_val_idx])
    test_pred = best_model.predict(X[test_idx])
    test_accuracy = float(accuracy_score(y[test_idx], test_pred))
    test_macro_f1 = float(f1_score(y[test_idx], test_pred, average="macro"))
    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "dataset": str(args.data),
        "dataset_rows": len(rows),
        "dataset_source": "synthetic" if "synthetic" in args.data.name else "user_provided",
        "bert_enabled": actual_bert_enabled,
        "transformer_model": args.transformer_model if actual_bert_enabled else None,
        "selected_model": best_name,
        "candidate_validation_metrics": results,
        "test_accuracy": test_accuracy,
        "test_macro_f1": test_macro_f1,
        "classification_report": classification_report(y[test_idx], test_pred, target_names=["incorrect", "partial", "correct"], output_dict=True),
        "confusion_matrix": confusion_matrix(y[test_idx], test_pred).tolist(),
        "feature_names": extractor.feature_names,
        "limitations": [
            "Synthetic test performance does not establish real-world grading accuracy.",
            "Human review is required for high-stakes grading.",
            "Evaluate fairness and calibration on institution-specific data before deployment.",
        ],
    }
    metadata = {
        "model_name": best_name,
        "created_at": report["generated_at"],
        "feature_names": extractor.feature_names,
        "labels": LABEL_TO_ID,
        "bert_enabled": actual_bert_enabled,
        "transformer_model": args.transformer_model if actual_bert_enabled else None,
        "test_accuracy": test_accuracy,
        "test_macro_f1": test_macro_f1,
        "dataset_rows": len(rows),
        "dataset_source": report["dataset_source"],
    }
    bundle = ModelBundle(best_model, extractor.feature_names, LABEL_TO_ID, metadata)
    bundle.save(args.model_out, args.metadata_out)
    args.report_out.parent.mkdir(parents=True, exist_ok=True)
    args.report_out.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(f"Selected {best_name}; test accuracy={test_accuracy:.4f}, macro-F1={test_macro_f1:.4f}")
    print(f"Saved model to {args.model_out}")
    print(f"Saved report to {args.report_out}")


if __name__ == "__main__":
    main()
