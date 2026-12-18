"""Database stuff."""
import os
import sqlite3

from flask import current_app, g


def get_db():
    # one connection per request, stored on g
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"], isolation_level=None)  # autocommit
        g.db.row_factory = sqlite3.Row  # so we can do row["name"]
        # sqlite ignores REFERENCES unless you turn this on for every connection
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    # make the tables if they dont exist yet
    db = get_db()
    schema = os.path.join(os.path.dirname(__file__), "schema.sql")
    with open(schema) as f:
        db.executescript(f.read())


def init_app(app):
    folder = os.path.dirname(app.config["DATABASE"])
    if folder:
        os.makedirs(folder, exist_ok=True)
    app.teardown_appcontext(close_db)
    with app.app_context():
        init_db()
