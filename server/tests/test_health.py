from app import app


def test_health_check_responds():
    client = app.test_client()
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json == {"ok": True}
