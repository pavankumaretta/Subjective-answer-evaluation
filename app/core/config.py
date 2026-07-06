"""Environment-backed application settings."""

from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path


def _as_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    app_name: str = "Subjective Answer Evaluation System"
    environment: str = "development"
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = False
    log_level: str = "INFO"
    model_path: Path = Path("models/best_model.joblib")
    metadata_path: Path = Path("models/model_metadata.json")
    transformer_model: str = "sentence-transformers/bert-base-nli-mean-tokens"
    enable_bert: bool = True
    s3_bucket: str | None = None
    s3_prefix: str = "subjective-answer-evaluator"
    max_request_chars: int = 20_000

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            app_name=os.getenv("APP_NAME", cls.app_name),
            environment=os.getenv("APP_ENV", cls.environment),
            host=os.getenv("HOST", cls.host),
            port=int(os.getenv("PORT", str(cls.port))),
            debug=_as_bool(os.getenv("DEBUG"), cls.debug),
            log_level=os.getenv("LOG_LEVEL", cls.log_level),
            model_path=Path(os.getenv("MODEL_PATH", str(cls.model_path))),
            metadata_path=Path(os.getenv("METADATA_PATH", str(cls.metadata_path))),
            transformer_model=os.getenv("TRANSFORMER_MODEL", cls.transformer_model),
            enable_bert=_as_bool(os.getenv("ENABLE_BERT"), cls.enable_bert),
            s3_bucket=os.getenv("S3_BUCKET") or None,
            s3_prefix=os.getenv("S3_PREFIX", cls.s3_prefix),
            max_request_chars=int(os.getenv("MAX_REQUEST_CHARS", str(cls.max_request_chars))),
        )
