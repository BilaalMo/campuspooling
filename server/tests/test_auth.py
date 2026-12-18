def sign_up(client, name="Priya", email="priya@outlook.cardiffmet.ac.uk", password="carpool2026", consent="on"):
    data = {"name": name, "email": email, "password": password}
    if consent:
        data["consent"] = consent
    return client.post("/register", data=data)


def test_sign_up_page_loads(client):
    assert client.get("/register").status_code == 200


def test_sign_up_saves_the_user(client, db):
    response = sign_up(client)
    assert response.status_code == 302
    user = db.execute("SELECT * FROM users WHERE email = 'priya@outlook.cardiffmet.ac.uk'").fetchone()
    assert user["name"] == "Priya"


def test_password_is_hashed_not_saved_as_is(client, db):
    sign_up(client)
    user = db.execute("SELECT * FROM users").fetchone()
    assert user["password_hash"] != "carpool2026"
    assert user["password_hash"].startswith("$2b$")


def test_weak_password_is_rejected(client, db):
    response = sign_up(client, password="short")
    assert response.status_code == 400
    assert db.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0


def test_same_email_twice_gets_a_message(client):
    sign_up(client)
    response = sign_up(client, name="Someone Else")
    assert response.status_code == 400
    assert b"already exists" in response.data


def test_gmail_cant_sign_up(client, db):
    response = sign_up(client, email="priya@gmail.com")
    assert response.status_code == 400
    assert b"university email" in response.data


def test_email_case_doesnt_make_a_second_account(client):
    sign_up(client)
    response = sign_up(client, email="PRIYA@outlook.cardiffmet.ac.uk")
    assert b"already exists" in response.data


def test_no_consent_no_account(client, db):
    response = sign_up(client, consent=None)
    assert response.status_code == 400
    assert db.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0


def test_consent_time_is_saved(client, db):
    sign_up(client)
    assert db.execute("SELECT consent_at FROM users").fetchone()[0] is not None


def test_csrf_blocks_forms_without_a_token(tmp_path):
    # csrf is turned off in the normal test app, so make one with it on
    from campuspool import create_app
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "csrf.db")})
    # a form that would be fine apart from the missing token
    data = {"name": "Priya", "email": "priya@outlook.cardiffmet.ac.uk", "password": "carpool2026", "consent": "on"}
    response = app.test_client().post("/register", data=data)
    assert response.status_code == 400
    assert b"Form expired" in response.data
    