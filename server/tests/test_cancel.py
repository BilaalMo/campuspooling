from test_auth import sign_up
from test_join import driver_posts_a_lift, log_in_as_passenger
from test_lifts import post_lift
from test_login import log_in


def test_driver_sees_who_joined(client):
    driver_posts_a_lift(client)
    log_in_as_passenger(client)
    client.post("/lifts/1/join")
    client.post("/logout")
    log_in(client)
    assert b"<p>Tom</p>" in client.get("/lifts/1").data


def test_driver_can_cancel_and_everything_goes(client, db):
    driver_posts_a_lift(client)
    log_in_as_passenger(client)
    client.post("/lifts/1/join")
    client.post("/lifts/1", data={"body": "see you at 8"})
    client.post("/logout")
    log_in(client)
    client.post("/lifts/1/cancel")
    for table in ["lifts", "bookings", "messages"]:
        assert db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0] == 0


def test_passenger_cant_cancel(client, db):
    driver_posts_a_lift(client)
    log_in_as_passenger(client)
    client.post("/lifts/1/join")
    assert client.post("/lifts/1/cancel").status_code == 403
    assert db.execute("SELECT COUNT(*) FROM lifts").fetchone()[0] == 1


def test_full_lift_says_full(client):
    sign_up(client)
    log_in(client)
    post_lift(client, seats="1")
    client.post("/logout")
    log_in_as_passenger(client)
    client.post("/lifts/1/join")
    client.post("/logout")
    sign_up(client, name="Sam", email="sam@outlook.cardiffmet.ac.uk")
    log_in(client, email="sam@outlook.cardiffmet.ac.uk")
    assert b"<strong>Full</strong>" in client.get("/").data
