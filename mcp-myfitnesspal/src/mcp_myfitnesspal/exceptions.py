from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager


class MFPShapeError(Exception):
    """Raised when a MyFitnessPal response is missing expected fields.

    This typically means MyFitnessPal changed their HTML structure.
    The fix is to update the python-myfitnesspal library.
    """


_DAY_ATTRS = ("meals", "totals", "goals")


def validate_day_shape(day: object, date: str) -> None:
    """Raise MFPShapeError if the Day object is missing expected attributes."""
    missing = [attr for attr in _DAY_ATTRS if not hasattr(day, attr)]
    if missing:
        raise MFPShapeError(
            f"MFP response for {date} is missing fields: {missing}. "
            "MyFitnessPal may have changed their format — "
            "check for python-myfitnesspal updates."
        )


_SCRAPE_FAILURES = (KeyError, TypeError, IndexError)


@contextmanager
def scrape_guard(operation: str) -> Iterator[None]:
    """Convert parse-type failures from python-myfitnesspal into MFPShapeError.

    The library scrapes HTML, so a login redirect (expired cookies) and a changed
    page layout both surface as bare KeyError/TypeError. Report both possible
    causes with the fix for each instead of the raw exception text.
    """
    try:
        yield
    except _SCRAPE_FAILURES as exc:
        raise MFPShapeError(
            f"MyFitnessPal {operation} could not be parsed ({type(exc).__name__}: {exc}). "
            "Most likely the session cookies have expired: run "
            "`poetry run python scripts/login.py`, then reconnect the server (/mcp). "
            "If a fresh login still fails, MyFitnessPal changed its page format — "
            "check for python-myfitnesspal updates."
        ) from exc
