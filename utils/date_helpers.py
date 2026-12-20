import calendar
from datetime import date, datetime


def parse_date(value: str | date) -> date:
    if isinstance(value, date):
        return value
    return datetime.strptime(value[:10], "%Y-%m-%d").date()


def format_date(value: date) -> str:
    return value.strftime("%Y-%m-%d")


def add_months(source_date: date, months: int = 1) -> date:
    """Add months accurately, clamping day to the end of the target month."""
    month_index = source_date.month - 1 + months
    year = source_date.year + month_index // 12
    month = month_index % 12 + 1
    last_day = calendar.monthrange(year, month)[1]
    day = min(source_date.day, last_day)
    return date(year, month, day)


def calculate_next_renewal(current_renewal_date: str | date, today: date | None = None, months: int = 1) -> date:
    """
    Subscription renewal rule:
    - If expired (current_renewal_date < today), start from today.
    - If still active (current_renewal_date >= today), extend from current_renewal_date.
    """
    today = today or date.today()
    current = parse_date(current_renewal_date)
    base_date = today if current < today else current
    return add_months(base_date, months)
