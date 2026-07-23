from app.services import ranking_service


def test_rank_candidates_for_job_orders_by_score(monkeypatch):
    monkeypatch.setattr(ranking_service, "embed_text", lambda text: [0.1, 0.2, 0.3])

    fake_matches = [
        {"candidate_id": 1, "metadata": {"name": "Low Match"}, "score": 0.4},
        {"candidate_id": 2, "metadata": {"name": "High Match"}, "score": 0.9},
    ]
    monkeypatch.setattr(
        ranking_service, "query_similar_candidates", lambda embedding, top_k: fake_matches
    )

    results = ranking_service.rank_candidates_for_job("Looking for a Python developer", top_k=2)

    assert len(results) == 2
    assert results[0]["candidate_id"] == 1
    assert results[1]["score"] == 0.9
