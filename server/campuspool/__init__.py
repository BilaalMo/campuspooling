
"""CampusPool app. create_app() so tests can make their own app + database."""
import os
import secrets

from flask import Flask, render_template
from flask_wtf.csrf import CSRFProtect, CSRFError

csrf = CSRFProtect()


def create_app(test_config=None):
    app = Flask(__name__)

    # secret key and db path come from env vars when deployed
    server_folder = os.path.dirname(app.root_path)
    app.config.update(
        # no shared fallback key any more. if SECRET_KEY isnt set we make a random one,
        # so nobody can forge a session (it just means everyone is logged out on restart)
        SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(32),
        DATABASE=os.environ.get("DATABASE", os.path.join(server_folder, "data", "campuspool.db")),
    )
    if test_config:
        app.config.update(test_config)

    # every form POST needs a csrf token now
    csrf.init_app(app)

    from . import auth, chat, db, lifts
    db.init_app(app)
    app.register_blueprint(auth.bp)
    app.register_blueprint(lifts.bp)
    app.register_blueprint(chat.bp)

    # friendlier pages than the default flask ones
    @app.errorhandler(404)
    def not_found(error):
        return render_template("404.html"), 404

    @app.errorhandler(403)
    def forbidden(error):
        return render_template("403.html"), 403

    @app.errorhandler(405)
    def method_not_allowed(error):
        return render_template("405.html"), 405

    @app.errorhandler(CSRFError)
    def csrf_error(error):
        return render_template("400.html"), 400

    @app.errorhandler(500)
    def server_error(error):
        return render_template("500.html"), 500

    @app.route("/health")
    def health():
        return {"ok": True}

    return app
