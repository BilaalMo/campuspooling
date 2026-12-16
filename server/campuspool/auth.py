"""Sign up (log in comes next)."""
import sqlite3
from datetime import datetime

import bcrypt
from flask import Blueprint, flash, redirect, render_template, request

from .db import get_db
from .validation import validate_email, validate_name, validate_password

bp = Blueprint("auth", __name__)


@bp.route("/")
def home():
    return render_template("home.html")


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

    flash("Account made!")
    return redirect("/")
