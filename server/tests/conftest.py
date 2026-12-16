# shared test setup, pytest picks this up automatically
import sqlite3

import pytest

from campuspool import create_app


@pytest.fixture
def app(tmp_path):
    # new app for each test with its own empty database
    return create_app({
        "TESTING": True,
        "SECRET_KEY": "test-secret",
        "DATABASE": str(tmp_path / "test.db"),
        "WTF_CSRF_ENABLED": False,  # tests post forms directly
    })


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def db(app):
    # straight connection so tests can check whats in the db
    connection = sqlite3.connect(app.config["DATABASE"])
    connection.row_factory = sqlite3.Row
    yield connection
    connection.close()
