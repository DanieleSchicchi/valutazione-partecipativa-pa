from datetime import datetime, timezone

def utc_now() -> datetime:
    """
    Returns the current UTC datetime as a naive datetime object.
    Replaces deprecated datetime.utcnow() in Python 3.12+.
    """
    return datetime.now(timezone.utc).replace(tzinfo=None)
