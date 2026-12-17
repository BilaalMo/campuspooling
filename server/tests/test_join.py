from test_auth import sign_up
from test_lifts import post_lift
from test_login import log_in


def driver_posts_a_lift(client):
    sign_up(client)
    log_in(client)
    post_lift(client)
    client.post("/logout")


def log_in_as_passenger(client):
    sign_up(client, name="Tom", email="tom@cardiffmet.ac.uk")
    log_in(client, email="tom@cardiffmet.ac.uk")


def test_need_to_log_in_to_join(client):
    driver_posts_a_lift(client)
    response = client.post("/lifts/1/join")
    assert response.headers["Location"] == "/login"


def test_passenger_can_join(client, db):
    driver_posts_a_lift(client)
    log_in_as_passenger(client)
    response = client.post("/lifts/1/join")
    assert response.status_code == 302
    booking = db.execute("SELECT * FROM bookings").fetchone()
    assert booking["lift_id"] == 1
    assert booking["passenger_id"] == 2


def test_join_button_only_when_logged_in(client):
    driver_posts_a_lift(client)
    assert b"Join</button>" not in client.get("/").data
    log_in_as_passenger(client)
    assert b"Join</button>" in client.get("/").data
