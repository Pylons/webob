import calendar
from datetime import date, datetime, timedelta, timezone, tzinfo
from email.utils import formatdate, mktime_tz, parsedate_tz
import time

from webob.util import text_

__all__ = [
    "UTC",
    "timedelta_to_seconds",
    "year",
    "month",
    "week",
    "day",
    "hour",
    "minute",
    "second",
    "parse_date",
    "serialize_date",
    "parse_date_delta",
    "serialize_date_delta",
    "utcnow",
]


def utcnow():
    """
    replacement of deprecated datetime.datetime.utcnow
    """
    return datetime.now(timezone.utc).replace(tzinfo=None)


# Hook point for unit tests. This is UTC based, not local: the values derived
# from it are serialized as GMT, so adding a delta to a local "now" would put
# the result out by the machine's UTC offset. See
# https://github.com/Pylons/webob/issues/430
_now = utcnow


class _UTC(tzinfo):
    def dst(self, dt):
        return timedelta(0)

    def utcoffset(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "UTC"

    def __repr__(self):
        return "UTC"


UTC = _UTC()


def timedelta_to_seconds(td):
    """
    Converts a timedelta instance to seconds.
    """

    return td.seconds + (td.days * 24 * 60 * 60)


day = timedelta(days=1)
week = timedelta(weeks=1)
hour = timedelta(hours=1)
minute = timedelta(minutes=1)
second = timedelta(seconds=1)
# Estimate, I know; good enough for expirations
month = timedelta(days=30)
year = timedelta(days=365)


def parse_date(value):
    if not value:
        return None
    try:
        if not isinstance(value, str):
            value = str(value, "latin-1")
    except Exception:
        return None
    t = parsedate_tz(value)

    if t is None:
        # Could not parse

        return None

    t = mktime_tz(t)

    return datetime.fromtimestamp(t, UTC)


def serialize_date(dt):
    if isinstance(dt, (bytes, str)):
        return text_(dt)

    if isinstance(dt, timedelta):
        # The result is serialized as GMT (``usegmt=True`` below) via
        # ``calendar.timegm``, which reads the time tuple as UTC, so the "now"
        # the delta is added to must be UTC too.
        dt = _now() + dt

    if isinstance(dt, datetime):
        # ``utctimetuple`` converts timezone-aware datetimes to UTC (and
        # treats naive ones as UTC); ``timetuple`` would drop the offset
        # before the result is labelled GMT below.
        dt = dt.utctimetuple()
    elif isinstance(dt, date):
        dt = dt.timetuple()

    if isinstance(dt, (tuple, time.struct_time)):
        dt = calendar.timegm(dt)

    if not (isinstance(dt, float) or isinstance(dt, int)):
        raise ValueError(
            "You must pass in a datetime, date, time tuple, or integer object, "
            "not %r" % dt
        )

    return formatdate(dt, usegmt=True)


def parse_date_delta(value):
    """
    like parse_date, but also handle delta seconds
    """

    if not value:
        return None
    try:
        value = int(value)
    except ValueError:
        return parse_date(value)
    else:
        return _now() + timedelta(seconds=value)


def serialize_date_delta(value):
    if isinstance(value, (float, int)):
        return str(int(value))
    else:
        return serialize_date(value)
