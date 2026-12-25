from datetime import date, time, timedelta

from loguru import logger

from app.db.database import connect

ANNUAL_BALANCE = 21  # sample data
NOTICE_DAYS = 7


def get_leave_balance() -> int:
    with connect() as db:
        (used,) = db.execute(
            "SELECT COALESCE(SUM(days), 0) FROM leave_requests"
        ).fetchone()
    return ANNUAL_BALANCE - used


def insert(sql: str, values: tuple) -> int:
    with connect() as db:
        return db.execute(sql, values).lastrowid


def check_leave(start: date, days: int) -> str | None:
    """Return the reason the request is not allowed, or None if it is."""
    if days < 1 or days > get_leave_balance():
        logger.warning("Leave rejected: invalid number of days ({})", days)
        return f"Invalid number of days. Balance: {get_leave_balance()}."
    if start < date.today() + timedelta(days=NOTICE_DAYS):
        logger.warning("Leave rejected: not enough notice ({})", start)
        return f"Leave must be requested {NOTICE_DAYS} days in advance."
    return None


def request_leave(start: date, days: int) -> int:
    number = insert(
        "INSERT INTO leave_requests (start, days) VALUES (?, ?)",
        (start.isoformat(), days),
    )
    logger.success("Leave request #{} saved", number)
    return number


def create_hr_ticket(subject: str) -> int:
    number = insert("INSERT INTO tickets (subject) VALUES (?)", (subject,))
    logger.success("Ticket #{} saved", number)
    return number


def is_booked(day: date, at: time) -> bool:
    with connect() as db:
        query = "SELECT 1 FROM meetings WHERE day = ? AND at = ?"
        return (
            db.execute(query, (day.isoformat(), at.isoformat())).fetchone() is not None
        )


def check_meeting(day: date, at: time) -> str | None:
    problem = None
    if day <= date.today():
        problem = "Choose a future date."
    elif day.weekday() in (4, 5):  # Friday, Saturday
        problem = "HR works Sunday to Thursday."
    elif not time(9) <= at < time(17):
        problem = "Choose a time between 09:00 and 17:00."
    elif is_booked(day, at):
        problem = "This slot is already booked."
    if problem:
        logger.warning("Meeting rejected: {}", problem)
    return problem


def book_hr_meeting(day: date, at: time) -> int:
    number = insert(
        "INSERT INTO meetings (day, at) VALUES (?, ?)",
        (day.isoformat(), at.isoformat()),
    )
    logger.success("Meeting #{} saved", number)
    return number
