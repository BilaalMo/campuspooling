def test_health_check_responds(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json == {"ok": True}
