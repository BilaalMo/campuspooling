"""Posting lifts."""
from flask import Blueprint, flash, g, redirect, render_template, request

from .auth import login_required
from .db import get_db

bp = Blueprint("lifts", __name__)


@bp.route("/lifts/new", methods=["GET", "POST"])
@login_required
def new_lift():
    if request.method == "GET":
        return render_template("new_lift.html")

    from_place = request.form.get("from_place", "").strip()
    to_place = request.form.get("to_place", "").strip()
    leave_at = request.form.get("leave_at", "")
    seats = request.form.get("seats", "")

    # TODO proper checks (date in the past, silly seat numbers)
    if not from_place or not to_place or not leave_at or not seats:
        return render_template("new_lift.html", error="Fill in every box"), 400

    get_db().execute(
        "INSERT INTO lifts (driver_id, from_place, to_place, leave_at, seats) VALUES (?, ?, ?, ?, ?)",
        (g.user["id"], from_place, to_place, leave_at, int(seats)),
    )
    flash("Lift posted")
    return redirect("/")
