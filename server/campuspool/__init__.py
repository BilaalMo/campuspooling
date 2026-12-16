"""CampusPool app. create_app() so tests can make their own app."""
import os

from flask import Flask


def create_app(test_config=None):
    app = Flask(__name__)

    # secret key comes from an env var when deployed
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-change-me")
    if test_config:
        app.config.update(test_config)

    @app.route("/health")
    def health():
        return {"ok": True}

    return app
