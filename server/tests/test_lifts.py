from test_auth import sign_up
from test_login import log_in


def post_lift(client, **changes):
    data = {"from_place": "Canton", "to_place": "Cardiff Met Llandaff",
            "leave_at": "2027-01-11T08:30", "seats": "3"}
    data.update(changes)
    return client.post("/lifts/new", data=data)


def test_need_to_log_in_to_post_a_lift(client):
    response = client.get("/lifts/new")
    assert response.status_code == 302
    assert response.headers["Location"] == "/login"


def test_can_post_a_lift(client, db):
    sign_up(client)
    log_in(client)
    response = post_lift(client)
    assert response.status_code == 302
    lift = db.execute("SELECT * FROM lifts").fetchone()
    assert lift["from_place"] == "Canton"
    assert lift["seats"] == 3


def test_empty_box_is_rejected(client):
    sign_up(client)
    log_in(client)
    response = post_lift(client, from_place="")
    assert response.status_code == 400
    assert b"Fill in every box" in response.data


def test_home_says_when_there_are_no_lifts(client):
    assert b"No lifts posted yet" in client.get("/").data


def test_posted_lift_shows_on_home_page(client):
    sign_up(client)
    log_in(client)
    post_lift(client)
    page = client.get("/").data
    assert b"Canton to Cardiff Met Llandaff" in page
    assert b"2027-01-11 08:30" in page
    assert b"driver Priya" in page
