"""CampusPool app. create_app() so tests can make their own app + database."""
import os

from flask import Flask
from flask_wtf.csrf import CSRFProtect

csrf = CSRFProtect()


def create_app(test_config=None):
    app = Flask(__name__)

    # secret key and db path come from env vars when deployed
    server_folder = os.path.dirname(app.root_path)
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-only-change-me"),
        DATABASE=os.environ.get("DATABASE", os.path.join(server_folder, "data", "campuspool.db")),
    )
    if test_config:
        app.config.update(test_config)

    # every form POST needs a csrf token now
    csrf.init_app(app)

    from . import auth, db, lifts
    db.init_app(app)
    app.register_blueprint(auth.bp)
    app.register_blueprint(lifts.bp)

    @app.route("/health")
    def health():
        return {"ok": True}

    return app
