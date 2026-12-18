
def test_unknown_page_gets_our_404(client):
    response = client.get("/not-a-real-page")
    assert response.status_code == 404
    assert b"Page not found" in response.data


def test_crash_gets_our_500_page(app):
    # make a route that breaks on purpose
    @app.route("/break")
    def break_it():
        raise RuntimeError("boom")

    app.config["PROPAGATE_EXCEPTIONS"] = False
    response = app.test_client().get("/break")
    assert response.status_code == 500
    assert b"Something went wrong" in response.data


def test_logout_get_gets_our_405(client):
    response = client.get("/logout")
    assert response.status_code == 405
    assert b"Method not allowed" in response.data


def test_join_get_gets_our_405(client):
    response = client.get("/lifts/1/join")
    assert response.status_code == 405
    assert b"Method not allowed" in response.data


def test_missing_csrf_gets_our_400(app):
    # enable CSRF protection for this test
    app.config["WTF_CSRF_ENABLED"] = True

    response = app.test_client().post("/logout")
    assert response.status_code == 400
    assert b"Form expired" in response.data
