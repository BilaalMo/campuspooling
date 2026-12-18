from test_auth import sign_up
from test_lifts import post_lift
from test_login import log_in


def driver_posts_a_lift(client):
    sign_up(client)
    log_in(client)
    post_lift(client)
    client.post("/logout")


def log_in_as_passenger(client):
    sign_up(client, name="Tom", email="tom@outlook.cardiffmet.ac.uk")
    log_in(client, email="tom@outlook.cardiffmet.ac.uk")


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


def test_cant_join_your_own_lift(client, db):
    driver_posts_a_lift(client)
    log_in(client)
    client.post("/lifts/1/join")
    assert db.execute("SELECT COUNT(*) FROM bookings").fetchone()[0] == 0


def test_cant_join_twice(client, db):
    driver_posts_a_lift(client)
    log_in_as_passenger(client)
    client.post("/lifts/1/join")
    client.post("/lifts/1/join")
    assert db.execute("SELECT COUNT(*) FROM bookings").fetchone()[0] == 1


def test_cant_join_a_full_lift(client, db):
    sign_up(client)
    log_in(client)
    post_lift(client, seats="1")
    client.post("/logout")
    log_in_as_passenger(client)
    client.post("/lifts/1/join")
    client.post("/logout")
    sign_up(client, name="Sam", email="sam@outlook.cardiffmet.ac.uk")
    log_in(client, email="sam@outlook.cardiffmet.ac.uk")
    client.post("/lifts/1/join", follow_redirects=True)
    assert db.execute("SELECT COUNT(*) FROM bookings").fetchone()[0] == 1


def test_seats_left_goes_down(client):
    driver_posts_a_lift(client)
    log_in_as_passenger(client)
    client.post("/lifts/1/join")
    assert b"2 of 3 seats left" in client.get("/").data


def test_joining_a_missing_lift_is_404(client):
    log_in_as_passenger(client)
    assert client.post("/lifts/99/join").status_code == 404


def test_can_leave_a_lift(client, db):
    driver_posts_a_lift(client)
    log_in_as_passenger(client)
    client.post("/lifts/1/join")
    assert b"Leave</button>" in client.get("/").data
    client.post("/lifts/1/leave")
    assert db.execute("SELECT COUNT(*) FROM bookings").fetchone()[0] == 0
    assert b"3 of 3 seats left" in client.get("/").data


def test_leaving_a_lift_you_werent_on(client):
    driver_posts_a_lift(client)
    log_in_as_passenger(client)
    response = client.post("/lifts/1/leave", follow_redirects=True)
    assert b"weren&#39;t on that lift" in response.data


def add_old_lift(db):
    # straight into the db because the form wont let you post a lift in the past
    db.execute(
        "INSERT INTO lifts (driver_id, from_place, to_place, leave_at, seats)"
        " VALUES (1, 'Roath', 'Llandaff', '2020-01-01T09:00', 3)"
    )
    db.commit()


def test_cant_join_a_lift_that_has_left(client, db):
    driver_posts_a_lift(client)
    add_old_lift(db)
    log_in_as_passenger(client)
    response = client.post("/lifts/2/join", follow_redirects=True)
    assert b"already left" in response.data
    assert db.execute("SELECT COUNT(*) FROM bookings").fetchone()[0] == 0


def test_old_lifts_dont_show_on_home(client, db):
    driver_posts_a_lift(client)
    add_old_lift(db)
    page = client.get("/").data
    assert b"Canton to Cardiff Met Llandaff" in page
    assert b"Roath to Llandaff" not in page
