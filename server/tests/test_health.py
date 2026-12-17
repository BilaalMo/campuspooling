def test_health_check_responds(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json == {"ok": True}


def test_stylesheet_loads(client):
    assert client.get("/static/style.css").status_code == 200
