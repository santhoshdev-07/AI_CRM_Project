from datetime import datetime, timezone


def utcnow_naive() -> datetime:
    """Return UTC in the naive form used by legacy timestamp columns."""
    return datetime.now(timezone.utc).replace(tzinfo=None)
