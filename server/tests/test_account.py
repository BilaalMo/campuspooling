from test_auth import sign_up
from test_login import log_in


def test_account_page_needs_login(client):
    response = client.get("/account")
    assert response.status_code == 302
    assert response.headers["Location"] == "/login"


def test_account_page_shows_your_details(client):
    sign_up(client)
    log_in(client)
    response = client.get("/account")
    assert response.status_code == 200
    assert b"Priya" in response.data
    assert b"priya@outlook.cardiffmet.ac.uk" in response.data
