
# written before validation.py exists so these fail at first (tdd)
from campuspool.validation import validate_email, validate_name, validate_password


def test_normal_names_are_ok():
    for name in ["Bilaal", "Aisha O'Neill", "Jean-Luc"]:
        assert validate_name(name) is None


def test_name_is_required():
    assert validate_name("") is not None
    assert validate_name("   ") is not None


def test_name_cant_be_too_long():
    assert validate_name("a" * 60) is None
    assert validate_name("a" * 61) is not None


def test_good_password_is_ok():
    assert validate_password("carpool2026") is None


def test_password_needs_10_chars():
    assert validate_password("abc12345") is not None
    assert validate_password("abcde12345") is None


def test_password_needs_a_letter_and_a_number():
    assert validate_password("onlyletters") is not None
    assert validate_password("1234567890") is not None


def test_uni_email_is_ok():
    assert validate_email("priya@outlook.cardiffmet.ac.uk") is None
    assert validate_email("Priya@Outlook.CardiffMet.ac.uk") is None


def test_other_emails_are_rejected():
    assert validate_email("priya@gmail.com") is not None
    assert validate_email("") is not None


def test_old_uni_email_is_rejected():
    assert validate_email("priya@cardiffmet.ac.uk") is not None
