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
