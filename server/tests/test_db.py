import sqlite3

import pytest


def test_users_table_gets_made(db):
    tables = [row["name"] for row in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")]
    assert "users" in tables


def test_email_has_to_be_unique(db):
    db.execute("INSERT INTO users (name, email, password_hash) VALUES ('A', 'a@x.com', 'h')")
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("INSERT INTO users (name, email, password_hash) VALUES ('B', 'a@x.com', 'h')")
