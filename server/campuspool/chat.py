"""Chat on a lift so the driver and passengers can sort out pick up."""
from flask import Blueprint, abort, flash, g, redirect, render_template, request

from .auth import login_required
from .db import get_db

bp = Blueprint("chat", __name__)


@bp.route("/lifts/<int:lift_id>", methods=["GET", "POST"])
@login_required
def lift_page(lift_id):
    db = get_db()
    lift = db.execute(
        "SELECT lifts.*, users.name AS driver FROM lifts JOIN users ON users.id = lifts.driver_id"
        " WHERE lifts.id = ?",
        (lift_id,),
    ).fetchone()
    if lift is None:
        abort(404)

    # only the driver and people on the lift can see the chat
    on_lift = db.execute(
        "SELECT 1 FROM bookings WHERE lift_id = ? AND passenger_id = ?", (lift_id, g.user["id"])
    ).fetchone()
    if lift["driver_id"] != g.user["id"] and not on_lift:
        abort(403)

    if request.method == "POST":
        body = request.form.get("body", "").strip()
        if not body:
            flash("Message can't be empty")
        elif len(body) > 300:
            flash("Keep messages under 300 characters")
        else:
            db.execute(
                "INSERT INTO messages (lift_id, sender_id, body) VALUES (?, ?, ?)",
                (lift_id, g.user["id"], body),
            )
        return redirect(f"/lifts/{lift_id}")

    messages = db.execute(
        "SELECT messages.*, users.name AS sender FROM messages JOIN users ON users.id = messages.sender_id"
        " WHERE lift_id = ? ORDER BY messages.id",
        (lift_id,),
    ).fetchall()
    passengers = db.execute(
        "SELECT users.name FROM bookings JOIN users ON users.id = bookings.passenger_id"
        " WHERE lift_id = ? ORDER BY bookings.id",
        (lift_id,),
    ).fetchall()
    return render_template("lift.html", lift=lift, messages=messages, passengers=passengers)
