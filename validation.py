"""Input validation. Each function returns the cleaned value or raises ValidationError."""
from datetime import date, datetime

from .config import (CATEGORIES, DATE_FMT, DESC_MAX, MINUTES_MAX, MINUTES_MIN,
                     PRIORITIES, STATUSES, TITLE_MAX)
from .exceptions import ValidationError


def validate_title(value) -> str:
    value = ("" if value is None else str(value)).strip()
    if not value:
        raise ValidationError("Title cannot be empty.")
    if len(value) > TITLE_MAX:
        raise ValidationError(f"Title too long ({len(value)} chars, max {TITLE_MAX}).")
    return value


def validate_description(value) -> str:
    value = ("" if value is None else str(value)).strip()
    if len(value) > DESC_MAX:
        raise ValidationError(f"Description too long (max {DESC_MAX} chars).")
    return value


def _choice(value, allowed, label):
    value = ("" if value is None else str(value)).strip()
    for option in allowed:  # case-insensitive match, return canonical form
        if option.lower() == value.lower():
            return option
    raise ValidationError(f"Invalid {label} '{value}'. Choose from: {', '.join(allowed)}.")


def validate_category(value) -> str:
    return _choice(value, CATEGORIES, "category")


def validate_priority(value) -> str:
    return _choice(value, PRIORITIES, "priority")


def validate_status(value) -> str:
    return _choice(value, STATUSES, "status")


def validate_date(value, allow_empty=True, label="date") -> str:
    """Return the date as a YYYY-MM-DD string ('' if empty and allowed)."""
    value = ("" if value is None else str(value)).strip()
    if not value:
        if allow_empty:
            return ""
        raise ValidationError(f"{label.capitalize()} is required.")
    try:
        return datetime.strptime(value, DATE_FMT).strftime(DATE_FMT)
    except ValueError:
        raise ValidationError(f"Invalid {label} '{value}'. Use YYYY-MM-DD (a real calendar date).")


def validate_minutes(value, allow_empty=True, label="minutes") -> str:
    """Return minutes as a string of an int ('' if empty and allowed)."""
    if value is None or str(value).strip() == "":
        if allow_empty:
            return ""
        raise ValidationError(f"{label.capitalize()} is required.")
    try:
        number = int(str(value).strip())
    except ValueError:
        raise ValidationError(f"{label.capitalize()} must be a whole number, got '{value}'.")
    if not MINUTES_MIN <= number <= MINUTES_MAX:
        raise ValidationError(f"{label.capitalize()} must be between {MINUTES_MIN} and {MINUTES_MAX}.")
    return str(number)


def validate_task_id(value) -> int:
    try:
        number = int(str(value).strip())
    except (ValueError, TypeError):
        raise ValidationError(f"Task ID must be a whole number, got '{value}'.")
    if number < 1:
        raise ValidationError("Task ID must be 1 or greater.")
    return number


def validate_date_order(created: str, due: str) -> None:
    if created and due and due < created:
        raise ValidationError(f"Due date {due} cannot be before created date {created}.")


def today_str() -> str:
    return date.today().strftime(DATE_FMT)
