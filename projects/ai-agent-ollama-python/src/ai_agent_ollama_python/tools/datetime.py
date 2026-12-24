from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


def get_current_timestamp(timezone: str = "UTC") -> str:
    """Return the current date, time, and ISO-8601 timestamp for an IANA timezone.

    Args:
        timezone: IANA timezone name (Area/City format) matching the country or
            city the user asked about. Examples: 'Asia/Kolkata' for India,
            'Asia/Tokyo' for Japan, 'Europe/London' for the UK,
            'America/New_York' for US Eastern, 'Australia/Sydney' for Australia,
            or 'UTC' if unspecified.
    """
    cleaned = timezone.strip()
    try:
        tz = ZoneInfo(cleaned)
    except ZoneInfoNotFoundError as exc:
        raise ValueError(
            f"Unknown timezone '{timezone}'. Pass an IANA Area/City key such as "
            "'Asia/Kolkata', 'Europe/London', 'Asia/Tokyo', or 'America/New_York'."
        ) from exc

    now = datetime.now(tz)
    return now.strftime('%A, %B %d, %Y %I:%M:%S %p %Z')
