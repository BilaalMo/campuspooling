from datetime import datetime, timedelta

from test_auth import sign_up
from test_login import log_in


# a week from now so the tests dont start failing once a fixed date has gone
NEXT_WEEK = (datetime.now() + timedelta(days=7)).replace(hour=8, minute=30).strftime("%Y-%m-%dT%H:%M")


def post_lift(client, **changes):
    data = {"from_place": "Canton", "to_place": "Cardiff Met Llandaff",
            "leave_at": NEXT_WEEK, "seats": "3"}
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
    assert b"Fill in where from and where to" in response.data


def test_lift_in_the_past_is_rejected(client, db):
    sign_up(client)
    log_in(client)
    response = post_lift(client, leave_at="2020-01-01T09:00")
    assert response.status_code == 400
    assert b"already gone" in response.data
    assert db.execute("SELECT COUNT(*) FROM lifts").fetchone()[0] == 0


def test_form_keeps_what_you_typed_after_an_error(client):
    sign_up(client)
    log_in(client)
    response = post_lift(client, seats="12")
    assert b"between 1 and 7" in response.data
    assert b'value="Canton"' in response.data


def test_home_says_when_there_are_no_lifts(client):
    assert b"No lifts posted yet" in client.get("/").data


def test_posted_lift_shows_on_home_page(client):
    sign_up(client)
    log_in(client)
    post_lift(client)
    page = client.get("/").data
    assert b"Canton to Cardiff Met Llandaff" in page
    assert NEXT_WEEK.replace("T", " ").encode() in page
    assert b"3 of 3 seats left" in page
    assert b"driver Priya" in page
