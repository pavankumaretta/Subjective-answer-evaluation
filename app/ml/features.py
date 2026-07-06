"""Feature extraction for subjective-answer evaluation.

The project combines lexical, structural, rubric, and optional BERT-derived
semantic features. BERT support is implemented with sentence-transformers.
When the model is unavailable, the pipeline remains usable with deterministic
lexical features so local tests and CI do not require a large model download.
"""

from __future__ import annotations

from dataclasses import dataclass
import logging
import math
import re
from typing import Iterable, Sequence

import numpy as np
from collections import Counter

LOGGER = logging.getLogger(__name__)
TOKEN_RE = re.compile(r"[A-Za-z0-9]+")
NUMBER_RE = re.compile(r"[-+]?\d*\.?\d+")
NEGATIONS = {"not", "never", "no", "none", "without", "cannot", "can't", "isn't", "doesn't"}


def normalize_text(text: str) -> str:
    return " ".join(TOKEN_RE.findall(text.lower()))


def tokenize(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())


def safe_divide(numerator: float, denominator: float) -> float:
    return float(numerator / denominator) if denominator else 0.0


def jaccard_similarity(left: Sequence[str], right: Sequence[str]) -> float:
    left_set, right_set = set(left), set(right)
    union = left_set | right_set
    return safe_divide(len(left_set & right_set), len(union))


def token_recall(reference_tokens: Sequence[str], student_tokens: Sequence[str]) -> float:
    reference_set, student_set = set(reference_tokens), set(student_tokens)
    return safe_divide(len(reference_set & student_set), len(reference_set))


def keyword_coverage(student_answer: str, keywords: Iterable[str]) -> float:
    normalized_student = normalize_text(student_answer)
    cleaned = [normalize_text(keyword) for keyword in keywords if normalize_text(keyword)]
    return safe_divide(sum(keyword in normalized_student for keyword in cleaned), len(cleaned)) if cleaned else 0.0


def numeric_consistency(reference: str, student: str) -> float:
    reference_numbers = set(NUMBER_RE.findall(reference))
    if not reference_numbers:
        return 1.0
    student_numbers = set(NUMBER_RE.findall(student))
    return safe_divide(len(reference_numbers & student_numbers), len(reference_numbers))


def negation_alignment(reference_tokens: Sequence[str], student_tokens: Sequence[str]) -> float:
    reference_negated = any(token in NEGATIONS for token in reference_tokens)
    student_negated = any(token in NEGATIONS for token in student_tokens)
    return 1.0 if reference_negated == student_negated else 0.0


def pair_tfidf_cosine(reference: str, student: str) -> float:
    """Compute a lightweight two-document TF-IDF cosine similarity."""
    reference_tokens = tokenize(reference)
    student_tokens = tokenize(student)
    if not reference_tokens or not student_tokens:
        return 0.0

    ref_counts = Counter(reference_tokens)
    stu_counts = Counter(student_tokens)
    vocabulary = set(ref_counts) | set(stu_counts)
    ref_vector = []
    stu_vector = []
    for term in vocabulary:
        document_frequency = int(term in ref_counts) + int(term in stu_counts)
        idf = math.log((2 + 1) / (document_frequency + 1)) + 1.0
        ref_vector.append(ref_counts.get(term, 0) * idf)
        stu_vector.append(stu_counts.get(term, 0) * idf)

    numerator = sum(a * b for a, b in zip(ref_vector, stu_vector))
    ref_norm = math.sqrt(sum(value * value for value in ref_vector))
    stu_norm = math.sqrt(sum(value * value for value in stu_vector))
    return safe_divide(numerator, ref_norm * stu_norm)


class BertEmbedder:
    """Lazy sentence-transformer wrapper with graceful degradation."""

    def __init__(self, model_name: str, enabled: bool = True):
        self.model_name = model_name
        self.enabled = enabled
        self._model = None
        self.available = False

    def _load(self) -> None:
        if self._model is not None or not self.enabled:
            return
        try:
            from sentence_transformers import SentenceTransformer

            self._model = SentenceTransformer(self.model_name)
            self.available = True
            LOGGER.info("Loaded transformer model: %s", self.model_name)
        except Exception as exc:  # pragma: no cover - depends on runtime/network
            LOGGER.warning("BERT embeddings disabled: %s", exc)
            self.enabled = False
            self.available = False

    def similarity(self, reference: str, student: str) -> float:
        self._load()
        if not self.available or self._model is None:
            return 0.0
        embeddings = self._model.encode(
            [reference, student],
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        return float(np.dot(embeddings[0], embeddings[1]))


@dataclass
class FeatureExtractor:
    transformer_model: str = "sentence-transformers/bert-base-nli-mean-tokens"
    enable_bert: bool = True

    def __post_init__(self) -> None:
        self.bert = BertEmbedder(self.transformer_model, self.enable_bert)

    @property
    def feature_names(self) -> list[str]:
        return [
            "bert_similarity",
            "tfidf_similarity",
            "jaccard_similarity",
            "reference_token_recall",
            "keyword_coverage",
            "length_ratio",
            "numeric_consistency",
            "negation_alignment",
            "student_token_count_log",
        ]

    def extract_one(
        self,
        reference_answer: str,
        student_answer: str,
        rubric_keywords: Iterable[str] = (),
    ) -> np.ndarray:
        reference_tokens = tokenize(reference_answer)
        student_tokens = tokenize(student_answer)
        length_ratio = min(
            safe_divide(len(student_tokens), max(len(reference_tokens), 1)),
            2.0,
        ) / 2.0
        values = [
            self.bert.similarity(reference_answer, student_answer),
            pair_tfidf_cosine(reference_answer, student_answer),
            jaccard_similarity(reference_tokens, student_tokens),
            token_recall(reference_tokens, student_tokens),
            keyword_coverage(student_answer, rubric_keywords),
            length_ratio,
            numeric_consistency(reference_answer, student_answer),
            negation_alignment(reference_tokens, student_tokens),
            math.log1p(len(student_tokens)) / 10.0,
        ]
        return np.asarray(values, dtype=np.float32)

    def transform(self, rows: Sequence[dict]) -> np.ndarray:
        return np.vstack(
            [
                self.extract_one(
                    row["reference_answer"],
                    row["student_answer"],
                    row.get("rubric_keywords", ()),
                )
                for row in rows
            ]
        )
