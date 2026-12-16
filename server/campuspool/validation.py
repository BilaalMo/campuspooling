"""Checks for form input. Each one returns an error message, or None if its fine."""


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
    if not email.strip().lower().endswith("@cardiffmet.ac.uk"):
        return "Please use your university email (@cardiffmet.ac.uk)"
    return None
