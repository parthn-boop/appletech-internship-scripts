import io


def test_upload_resume_success(client):
    resume_content = b"Jane Doe\njane@example.com\n5 years of experience in Python and SQL."
    file = io.BytesIO(resume_content)

    response = client.post(
        "/resume/upload",
        files={"file": ("jane_resume.txt", file, "text/plain")},
    )

    assert response.status_code == 201
    data = response.json()
    assert data["candidate"]["email"] == "jane@example.com"


def test_upload_resume_rejects_unsupported_file_type(client):
    file = io.BytesIO(b"not a real resume")
    response = client.post(
        "/resume/upload",
        files={"file": ("resume.exe", file, "application/octet-stream")},
    )
    assert response.status_code == 400


def test_upload_resume_rejects_empty_file(client):
    file = io.BytesIO(b"")
    response = client.post(
        "/resume/upload",
        files={"file": ("empty.txt", file, "text/plain")},
    )
    assert response.status_code == 400
