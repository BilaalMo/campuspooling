from test_auth import sign_up
from test_lifts import post_lift
from test_login import log_in
from test_join import driver_posts_a_lift, log_in_as_passenger


def test_lift_page_shows_the_lift(client):
    driver_posts_a_lift(client)
    log_in_as_passenger(client)
    client.post("/lifts/1/join")
    page = client.get("/lifts/1").data
    assert b"Canton to Cardiff Met Llandaff" in page
    assert b"No messages yet" in page


def test_send_a_message(client):
    driver_posts_a_lift(client)
    log_in_as_passenger(client)
    client.post("/lifts/1/join")
    client.post("/lifts/1", data={"body": "can you pick me up by the shop?"})
    page = client.get("/lifts/1").data
    assert b"Tom:</strong> can you pick me up by the shop?" in page


def test_missing_lift_is_404(client):
    log_in_as_passenger(client)
    assert client.get("/lifts/99").status_code == 404


def test_people_not_on_the_lift_cant_see_chat(client):
    driver_posts_a_lift(client)
    log_in_as_passenger(client)
    response = client.get("/lifts/1")
    assert response.status_code == 403
    assert b"Not allowed" in response.data


def test_driver_can_see_chat(client):
    sign_up(client)
    log_in(client)
    post_lift(client)
    assert client.get("/lifts/1").status_code == 200


def test_outsider_cant_post_a_message(client, db):
    driver_posts_a_lift(client)
    log_in_as_passenger(client)
    client.post("/lifts/1", data={"body": "hi"})
    assert db.execute("SELECT COUNT(*) FROM messages").fetchone()[0] == 0


def test_empty_and_long_messages_rejected(client, db):
    driver_posts_a_lift(client)
    log_in_as_passenger(client)
    client.post("/lifts/1/join")
    client.post("/lifts/1", data={"body": "   "})
    client.post("/lifts/1", data={"body": "a" * 301})
    assert db.execute("SELECT COUNT(*) FROM messages").fetchone()[0] == 0
