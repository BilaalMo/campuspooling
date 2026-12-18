
from test_auth import sign_up


def log_in(client, email="priya@outlook.cardiffmet.ac.uk", password="carpool2026"):
    return client.post("/login", data={"email": email, "password": password})


def test_login_page_loads(client):
    assert client.get("/login").status_code == 200


def test_can_log_in_after_signing_up(client):
    sign_up(client)
    response = log_in(client)
    assert response.status_code == 302
    with client.session_transaction() as session:
        assert session["user_id"] is not None


def test_wrong_password_and_unknown_email_get_the_same_message(client):
    sign_up(client)
    wrong_password = log_in(client, password="wrongpass123")
    no_account = log_in(client, email="nobody@outlook.cardiffmet.ac.uk")
    assert wrong_password.status_code == 401
    assert no_account.status_code == 401
    assert b"Wrong email or password" in wrong_password.data
    assert b"Wrong email or password" in no_account.data


def test_name_shows_when_logged_in(client):
    sign_up(client)
    log_in(client)
    assert b"Priya" in client.get("/").data


def test_log_out_clears_the_session(client):
    sign_up(client)
    log_in(client)
    client.post("/logout")
    with client.session_transaction() as session:
        assert "user_id" not in session


def test_long_password_does_not_crash_login(client):
    sign_up(client)
    response = log_in(client, password="a" * 73)
    assert response.status_code == 401
    assert b"Wrong email or password" in response.data

    with client.session_transaction() as session:
        assert "user_id" not in session


def test_long_unicode_password_does_not_crash_login(client):
    sign_up(client)
    response = log_in(client, password="é" * 37)
    assert response.status_code == 401
    assert b"Wrong email or password" in response.data

    with client.session_transaction() as session:
        assert "user_id" not in session
