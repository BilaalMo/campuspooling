
"""Sign up, log in and log out."""
import functools
import sqlite3
from datetime import datetime

import bcrypt
from flask import Blueprint, flash, g, redirect, render_template, request, session

from .db import get_db
from .validation import validate_email, validate_name, validate_password

bp = Blueprint("auth", __name__)


@bp.before_app_request
def load_logged_in_user():
    # runs before every request so templates and routes can use g.user
    user_id = session.get("user_id")
    if user_id is None:
        g.user = None
    else:
        g.user = get_db().execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()


def login_required(view):
    # put @login_required on any page that needs an account
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if g.user is None:
            flash("Log in first")
            return redirect("/login")
        return view(**kwargs)
    return wrapped_view


@bp.route("/")
def home():
    lifts = get_db().execute(
        "SELECT lifts.*, users.name AS driver,"
        " lifts.seats - (SELECT COUNT(*) FROM bookings WHERE bookings.lift_id = lifts.id) AS seats_left"
        " FROM lifts JOIN users ON users.id = lifts.driver_id"
        " WHERE leave_at > ? ORDER BY leave_at",
        (datetime.now().strftime("%Y-%m-%dT%H:%M"),),  # only lifts that havent left yet
    ).fetchall()

    # lifts the logged in user is already on, so the page can show Leave instead of Join
    my_lifts = set()
    if g.user:
        rows = get_db().execute("SELECT lift_id FROM bookings WHERE passenger_id = ?", (g.user["id"],))
        my_lifts = {row["lift_id"] for row in rows}

    return render_template("home.html", lifts=lifts, my_lifts=my_lifts)


@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("register.html")

    name = request.form.get("name", "").strip()

    # lowercase so A@x and a@x count as the same account
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    consent = request.form.get("consent")  # "on" if ticked

    error = validate_name(name) or validate_email(email) or validate_password(password)

    if error is None and consent != "on":
        error = "You need to agree to how we use your data"

    if error:
        return render_template("register.html", error=error, name=name, email=email), 400

    # never store the real password, only the bcrypt hash
    password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

    try:
        get_db().execute(
            "INSERT INTO users (name, email, password_hash, consent_at) VALUES (?, ?, ?, ?)",
            (name, email, password_hash, datetime.now().isoformat(timespec="seconds")),
        )
    except sqlite3.IntegrityError:
        # email column is UNIQUE so the db stops duplicates
        error = "An account with that email already exists"
        return render_template("register.html", error=error, name=name, email=email), 400

    flash("Account made! You can log in now")
    return redirect("/login")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    user = get_db().execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()

    # bcrypt only supports passwords up to 72 bytes
    # use the same error message to avoid revealing account details
    if (
        len(password.encode()) > 72
        or user is None
        or not bcrypt.checkpw(password.encode(), user["password_hash"].encode())
    ):
        return render_template("login.html", error="Wrong email or password", email=email), 401

    session.clear()  # fresh session every time someone logs in
    session["user_id"] = user["id"]
    return redirect("/")


@bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect("/login")


@bp.route("/account")
@login_required
def account():
    return render_template("account.html")
