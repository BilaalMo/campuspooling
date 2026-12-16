# shared test setup, pytest picks this up automatically
import pytest

from campuspool import create_app


@pytest.fixture
def app():
    # new app for each test
    return create_app({"TESTING": True, "SECRET_KEY": "test-secret"})


@pytest.fixture
def client(app):
    return app.test_client()
