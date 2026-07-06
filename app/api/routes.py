"""HTTP endpoints."""

from __future__ import annotations

from datetime import datetime, timezone
import logging
from pathlib import Path

from flask import Blueprint, current_app, jsonify, render_template, request

from app.ml.features import FeatureExtractor
from app.schemas import EvaluationRequest
from app.services.evaluator import AnswerEvaluator
from app.services.model_store import ModelStore

LOGGER = logging.getLogger(__name__)
api_bp = Blueprint("api", __name__)
def _get_evaluator() -> AnswerEvaluator:
    evaluator = current_app.extensions.get("answer_evaluator")
    if evaluator is None:
        settings = current_app.config["SETTINGS"]
        evaluator = AnswerEvaluator(
            feature_extractor=FeatureExtractor(
                transformer_model=settings.transformer_model,
                enable_bert=settings.enable_bert,
            ),
            model_store=ModelStore(Path(settings.model_path)),
        )
        current_app.extensions["answer_evaluator"] = evaluator
    return evaluator


@api_bp.get("/")
def index():
    return render_template("index.html")


@api_bp.get("/health")
def health():
    return jsonify(
        status="ok",
        service=current_app.config["SETTINGS"].app_name,
        timestamp=datetime.now(timezone.utc).isoformat(),
    )


@api_bp.get("/ready")
def ready():
    settings = current_app.config["SETTINGS"]
    return jsonify(
        status="ready",
        model_exists=Path(settings.model_path).exists(),
        bert_enabled=settings.enable_bert,
    )


@api_bp.post("/api/v1/evaluate")
def evaluate():
    settings = current_app.config["SETTINGS"]
    try:
        payload = request.get_json(silent=False)
        evaluation_request = EvaluationRequest.from_json(payload, settings.max_request_chars)
        result = _get_evaluator().evaluate(evaluation_request)
        return jsonify(result), 200
    except ValueError as exc:
        return jsonify(error="validation_error", message=str(exc)), 400
    except Exception as exc:  # pragma: no cover - integration safety net
        LOGGER.exception("Evaluation failed")
        return jsonify(error="internal_error", message="Evaluation failed."), 500
