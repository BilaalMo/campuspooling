"""Sign up (log in comes next)."""
import sqlite3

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

    error = validate_name(name) or validate_email(email) or validate_password(password)
    if error:
        return render_template("register.html", error=error, name=name, email=email), 400

    # never store the real password, only the bcrypt hash
    password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    try:
        get_db().execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            (name, email, password_hash),
        )
    except sqlite3.IntegrityError:
        # email column is UNIQUE so the db stops duplicates
        error = "An account with that email already exists"
        return render_template("register.html", error=error, name=name, email=email), 400

    flash("Account made!")
    return redirect("/")
