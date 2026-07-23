def test_match_candidates_success(client):
    job_response = client.post(
        "/jobs",
        json={
            "title": "Data Scientist",
            "description": "Looking for a data scientist with Python and ML experience.",
        },
    )
    job_id = job_response.json()["id"]

    response = client.post("/match", json={"job_id": job_id, "top_k": 5})

    assert response.status_code == 200
    data = response.json()
    assert data["job_id"] == job_id
    assert len(data["results"]) == 1
    assert data["results"][0]["candidate_id"] == 1


def test_match_candidates_job_not_found(client):
    response = client.post("/match", json={"job_id": 9999, "top_k": 5})
    assert response.status_code == 404
