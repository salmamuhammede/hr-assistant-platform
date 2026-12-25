from datetime import date, time, timedelta

ANNUAL_BALANCE = 21  # sample data
NOTICE_DAYS = 7
REQUESTS: list[dict] = []  # replaced by a database later
TICKETS: list[dict] = []
MEETINGS: list[dict] = []


def get_leave_balance() -> int:
    return ANNUAL_BALANCE - sum(r["days"] for r in REQUESTS)


def check_leave(start: date, days: int) -> str | None:
    """Return the reason the request is not allowed, or None if it is."""
    if days < 1 or days > get_leave_balance():
        return f"Invalid number of days. Balance: {get_leave_balance()}."
    if start < date.today() + timedelta(days=NOTICE_DAYS):
        return f"Leave must be requested {NOTICE_DAYS} days in advance."
    return None


def request_leave(start: date, days: int) -> int:
    REQUESTS.append({"id": len(REQUESTS) + 1, "start": start, "days": days})
    return REQUESTS[-1]["id"]


def create_hr_ticket(subject: str) -> int:
    TICKETS.append({"id": len(TICKETS) + 1, "subject": subject})
    return TICKETS[-1]["id"]


def check_meeting(day: date, at: time) -> str | None:
    if day <= date.today():
        return "Choose a future date."
    if day.weekday() in (4, 5):  # Friday, Saturday
        return "HR works Sunday to Thursday."
    if not time(9) <= at < time(17):
        return "Choose a time between 09:00 and 17:00."
    if any(m["day"] == day and m["at"] == at for m in MEETINGS):
        return "This slot is already booked."
    return None


def book_hr_meeting(day: date, at: time) -> int:
    MEETINGS.append({"id": len(MEETINGS) + 1, "day": day, "at": at})
    return MEETINGS[-1]["id"]
