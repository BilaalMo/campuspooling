"""Posting and joining lifts."""
from datetime import datetime

from flask import Blueprint, abort, flash, g, redirect, render_template, request

from .auth import login_required
from .db import get_db
from .validation import validate_leave_at, validate_place, validate_seats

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

    error = (validate_place(from_place) or validate_place(to_place)
             or validate_leave_at(leave_at) or validate_seats(seats))
    if error:
        # send back what they typed so they dont have to fill it all in again
        return render_template("new_lift.html", error=error, form=request.form), 400

    get_db().execute(
        "INSERT INTO lifts (driver_id, from_place, to_place, leave_at, seats) VALUES (?, ?, ?, ?, ?)",
        (g.user["id"], from_place, to_place, leave_at, int(seats)),
    )
    flash("Lift posted")
    return redirect("/")


@bp.route("/lifts/<int:lift_id>/join", methods=["POST"])
@login_required
def join_lift(lift_id):
    db = get_db()
    lift = db.execute("SELECT * FROM lifts WHERE id = ?", (lift_id,)).fetchone()
    if lift is None:
        abort(404)

    taken = db.execute("SELECT COUNT(*) FROM bookings WHERE lift_id = ?", (lift_id,)).fetchone()[0]
    already = db.execute(
        "SELECT 1 FROM bookings WHERE lift_id = ? AND passenger_id = ?", (lift_id, g.user["id"])
    ).fetchone()

    if lift["leave_at"] <= datetime.now().strftime("%Y-%m-%dT%H:%M"):
        flash("That lift has already left")
    elif lift["driver_id"] == g.user["id"]:
        flash("You can't join your own lift")
    elif already:
        flash("You're already on this lift")
    elif taken >= lift["seats"]:
        flash("Sorry, that lift is full")
    else:
        db.execute("INSERT INTO bookings (lift_id, passenger_id) VALUES (?, ?)", (lift_id, g.user["id"]))
        flash("You joined the lift")
    return redirect("/")


@bp.route("/lifts/<int:lift_id>/leave", methods=["POST"])
@login_required
def leave_lift(lift_id):
    deleted = get_db().execute(
        "DELETE FROM bookings WHERE lift_id = ? AND passenger_id = ?", (lift_id, g.user["id"])
    ).rowcount
    if deleted:
        flash("You left the lift")
    else:
        flash("You weren't on that lift")
    return redirect("/")


@bp.route("/lifts/<int:lift_id>/cancel", methods=["POST"])
@login_required
def cancel_lift(lift_id):
    db = get_db()
    lift = db.execute("SELECT * FROM lifts WHERE id = ?", (lift_id,)).fetchone()
    if lift is None:
        abort(404)
    if lift["driver_id"] != g.user["id"]:
        abort(403)
    # delete chat and bookings first, the foreign keys block deleting a lift that still has them
    db.execute("DELETE FROM messages WHERE lift_id = ?", (lift_id,))
    db.execute("DELETE FROM bookings WHERE lift_id = ?", (lift_id,))
    db.execute("DELETE FROM lifts WHERE id = ?", (lift_id,))
    flash("Lift cancelled")
    return redirect("/")
