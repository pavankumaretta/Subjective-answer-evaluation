import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pytest

os.environ.setdefault("ENABLE_BERT", "false")
os.environ.setdefault("MODEL_PATH", "models/nonexistent-test-model.joblib")

from app import create_app
from app.core.config import Settings


@pytest.fixture()
def app(tmp_path: Path):
    settings = Settings(
        environment="test",
        debug=False,
        enable_bert=False,
        model_path=tmp_path / "missing.joblib",
        metadata_path=tmp_path / "metadata.json",
    )
    application = create_app(settings)
    application.config.update(TESTING=True)
    yield application


@pytest.fixture()
def client(app):
    return app.test_client()
