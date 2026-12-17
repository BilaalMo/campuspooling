from datetime import datetime

from campuspool.validation import validate_leave_at, validate_place, validate_seats

NOW = datetime(2026, 12, 17, 8, 0)


def test_place_is_required():
    assert validate_place("Canton") is None
    assert validate_place("  ") is not None


def test_place_cant_be_too_long():
    assert validate_place("a" * 61) is not None


def test_leave_time_must_be_in_the_future():
    assert validate_leave_at("2026-12-17T09:00", now=NOW) is None
    assert validate_leave_at("2026-12-17T07:59", now=NOW) is not None
    assert validate_leave_at("2026-12-17T08:00", now=NOW) is not None


def test_leave_time_must_be_a_real_date():
    assert validate_leave_at("tomorrow", now=NOW) is not None
    assert validate_leave_at("", now=NOW) is not None


def test_seats_between_1_and_7():
    for seats in ["1", "4", "7"]:
        assert validate_seats(seats) is None
    for seats in ["0", "8", "-2", "three", ""]:
        assert validate_seats(seats) is not None
