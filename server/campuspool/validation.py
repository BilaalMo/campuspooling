"""Checks for form input. Each one returns an error message, or None if its fine."""
from datetime import datetime


def validate_name(name):
    if name is None or name.strip() == "":
        return "Name is required"
    if len(name.strip()) > 60:
        return "Name must be 60 characters or less"
    return None


def validate_password(password):
    if password is None or len(password) < 10:
        return "Password must be at least 10 characters"
    has_letter = any(c.isalpha() for c in password)
    has_number = any(c.isdigit() for c in password)
    if not (has_letter and has_number):
        return "Password needs at least one letter and one number"
    return None


def validate_email(email):
    # only cardiff met students can sign up
    if email is None or email.strip() == "":
        return "Email is required"
    if not email.strip().lower().endswith("@outlook.cardiffmet.ac.uk"):
        return "Please use your university email (@outlook.cardiffmet.ac.uk)"
    return None


def validate_place(place):
    if place is None or place.strip() == "":
        return "Fill in where from and where to"
    if len(place.strip()) > 60:
        return "Place names must be 60 characters or less"
    return None


def validate_leave_at(leave_at, now=None):
    # browser sends datetime-local as 2027-01-11T08:30
    try:
        when = datetime.strptime(leave_at, "%Y-%m-%dT%H:%M")
    except (TypeError, ValueError):
        return "Pick a date and time"
    if when <= (now or datetime.now()):
        return "That time has already gone"
    return None


def validate_seats(seats):
    try:
        seats = int(seats)
    except (TypeError, ValueError):
        return "Seats must be a number"
    # 7 is the most a normal car can take
    if seats < 1 or seats > 7:
        return "Seats must be between 1 and 7"
    return None
