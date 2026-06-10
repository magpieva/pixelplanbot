import logging
from datetime import datetime, timedelta, timezone

import requests
from dateutil.rrule import rrulestr
from dateutil.tz import UTC
from icalendar import Calendar

logger = logging.getLogger(__name__)


def _to_datetime(dt_value):
    if isinstance(dt_value, datetime):
        return dt_value if dt_value.tzinfo else dt_value.replace(tzinfo=UTC)
    return datetime(dt_value.year, dt_value.month, dt_value.day, tzinfo=UTC)


def _fetch_events(ics_url: str):
    resp = requests.get(ics_url, timeout=15)
    resp.raise_for_status()
    return [c for c in Calendar.from_ical(resp.text).walk() if c.name == "VEVENT"]


def _expand_occurrences(event, dtstart, until):
    if "RRULE" not in event:
        return [dtstart] if dtstart <= until else []

    rrule = rrulestr(event.get("RRULE").to_ical().decode(), dtstart=dtstart)
    exdates = {
        _to_datetime(d.dt) for d in event.get("EXDATE", {}).get("dts", []) if d.dt
    } if "EXDATE" in event else set()

    return [occ for occ in rrule.between(dtstart, until, inc=True) if occ not in exdates]


def get_upcoming_events(ics_url: str, max_results=10):
    now = datetime.now(tz=UTC)
    events = []

    for vevent in _fetch_events(ics_url):
        dtstart = _to_datetime(vevent.get("DTSTART").dt)
        occurrences = _expand_occurrences(vevent, dtstart, dtstart + timedelta(days=90))
        for occ in occurrences:
            if occ >= now:
                events.append((occ, vevent))

    events.sort(key=lambda x: x[0])
    return [e for _, e in events[:max_results]]


def get_events_in_range(ics_url: str, minutes_ahead=60):
    now = datetime.now(tz=UTC)
    until = now + timedelta(minutes=minutes_ahead)
    found = []

    for vevent in _fetch_events(ics_url):
        dtstart = _to_datetime(vevent.get("DTSTART").dt)
        occurrences = _expand_occurrences(vevent, dtstart, until)
        for occ in occurrences:
            if now <= occ <= until:
                found.append((occ, vevent))

    seen = set()
    deduped = []
    for occ_dt, vevent in found:
        uid = str(vevent.get("UID", ""))
        key = (uid, occ_dt.isoformat())
        if key not in seen:
            seen.add(key)
            deduped.append((occ_dt, vevent))

    deduped.sort(key=lambda x: x[0])
    return [e for _, e in deduped]


def get_today_events(ics_url: str):
    MSK = timezone(timedelta(hours=3))
    now_msk = datetime.now(MSK)
    day_start_msk = now_msk.replace(hour=0, minute=0, second=0, microsecond=0)
    day_end_msk = day_start_msk + timedelta(days=1)

    day_start_utc = day_start_msk.astimezone(UTC)
    day_end_utc = day_end_msk.astimezone(UTC)
    found = []

    for vevent in _fetch_events(ics_url):
        dtstart = _to_datetime(vevent.get("DTSTART").dt)
        occurrences = _expand_occurrences(vevent, dtstart, day_end_utc)
        for occ in occurrences:
            if day_start_utc <= occ < day_end_utc:
                found.append((occ, vevent))

    seen = set()
    deduped = []
    for occ_dt, vevent in found:
        uid = str(vevent.get("UID", ""))
        key = (uid, occ_dt.isoformat())
        if key not in seen:
            seen.add(key)
            deduped.append((occ_dt, vevent))

    deduped.sort(key=lambda x: x[0])
    return [e for _, e in deduped]
