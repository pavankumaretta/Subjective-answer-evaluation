def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["status"] == "ok"


def test_evaluate_valid_request(client):
    response = client.post(
        "/api/v1/evaluate",
        json={
            "question": "Why does caching help?",
            "reference_answer": "Caching reduces repeated database calls and lowers response latency.",
            "student_answer": "Caching stores common data so fewer database queries are needed and responses are faster.",
            "rubric_keywords": ["caching", "database", "latency"],
            "max_score": 10,
        },
    )
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["label"] in {"incorrect", "partial", "correct"}
    assert 0 <= payload["score"] <= 10
    assert "explanation" in payload


def test_evaluate_rejects_missing_fields(client):
    response = client.post("/api/v1/evaluate", json={"question": "Only a question"})
    assert response.status_code == 400
    assert response.get_json()["error"] == "validation_error"
