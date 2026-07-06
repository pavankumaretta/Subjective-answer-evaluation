# API Reference

## `GET /health`

Liveness endpoint.

```json
{
  "status": "ok",
  "service": "Subjective Answer Evaluation System",
  "timestamp": "2026-07-06T12:00:00+00:00"
}
```

## `GET /ready`

Reports whether a trained model artifact is present and whether BERT features are enabled.

## `POST /api/v1/evaluate`

### Request

```json
{
  "question": "Explain why caching improves performance.",
  "reference_answer": "Caching stores frequently requested data in a faster layer, reducing repeated database calls and latency.",
  "student_answer": "Caching keeps common data in memory so fewer database queries are needed and responses are faster.",
  "max_score": 10,
  "rubric_keywords": ["caching", "database", "latency"]
}
```

### Response

```json
{
  "label": "correct",
  "score": 9.3,
  "max_score": 10,
  "confidence": 0.93,
  "class_probabilities": {
    "incorrect": 0.02,
    "partial": 0.05,
    "correct": 0.93
  },
  "feedback": [
    "The response is substantially aligned with the reference answer."
  ],
  "explanation": {
    "semantic_similarity": 0.81,
    "lexical_overlap": 0.47,
    "reference_concept_recall": 0.62,
    "rubric_keyword_coverage": 0.67,
    "numeric_consistency": 1.0
  },
  "disclaimer": "Use this score as decision support, not as the sole basis for grading."
}
```

### Validation errors

Invalid payloads return HTTP `400` with:

```json
{
  "error": "validation_error",
  "message": "Missing required fields: student_answer"
}
```
