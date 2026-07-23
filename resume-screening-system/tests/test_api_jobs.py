def test_create_job_success(client):
    payload = {
        "title": "Backend Engineer",
        "description": "We need a backend engineer skilled in Python, FastAPI, and SQL.",
        "required_skills": "python,fastapi,sql",
    }
    response = client.post("/jobs", json=payload)

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Backend Engineer"
    assert data["id"] is not None


def test_create_job_rejects_short_title(client):
    payload = {"title": "A", "description": "This is a valid long description."}
    response = client.post("/jobs", json=payload)
    assert response.status_code == 422
