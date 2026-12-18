from campuspool import create_app


def test_health_check_responds(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json == {"ok": True}


def test_stylesheet_loads(client):
    assert client.get("/static/style.css").status_code == 200


def test_no_known_secret_key_when_env_not_set(monkeypatch, tmp_path):
    monkeypatch.delenv("SECRET_KEY", raising=False)
    first = create_app({"DATABASE": str(tmp_path / "a.db")}).config["SECRET_KEY"]
    second = create_app({"DATABASE": str(tmp_path / "b.db")}).config["SECRET_KEY"]
    assert first != "dev-only-change-me"
    assert len(first) == 64
    assert first != second
