import calendar
import re
from datetime import date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
DAY_INDEX = {day.lower(): index for index, day in enumerate(DAYS)}
DAY_INDEX.update({
    full.lower(): index
    for index, full in enumerate(
        ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    )
})
WEEK = 7 * 1440


def add_months(value: date, months: int) -> date:
    year, month = divmod(value.month - 1 + months, 12)
    year, month = year + value.year, month + 1
    return date(year, month, min(value.day, calendar.monthrange(year, month)[1]))


def _as_of(config: dict[str, Any]) -> date:
    try:
        return date.fromisoformat(config.get("as_of", "2026-12-01"))
    except (TypeError, ValueError):
        return date(2026, 12, 1)


def _age_result(applicant: dict[str, Any], area: dict[str, Any], as_of: date) -> tuple[str, str]:
    dob = applicant.get("date_of_birth")
    try:
        born = date.fromisoformat(dob) if isinstance(dob, str) else None
        if born is None or born > as_of:
            raise ValueError("invalid date of birth")
    except ValueError:
        return "unclear", "date of birth missing or invalid"
    years = as_of.year - born.year - ((as_of.month, as_of.day) < (born.month, born.day))
    minimum = area.get("min_age", 0)
    guardian_below = area.get("guardian_below", minimum)
    if years < minimum:
        result, detail = "fail", f"age {years} below minimum {minimum}"
    elif years < guardian_below:
        guardian = applicant.get("_guardian")
        name = guardian.get("name") if isinstance(guardian, dict) else None
        if isinstance(name, str) and name.strip():
            contact = any(
                isinstance(guardian.get(field), str) and guardian[field].strip()
                for field in ("email", "phone")
            )
            result = "pass" if contact else "unclear"
            detail = f"guardian named: {name.strip()}" if contact else "guardian named but no contact details"
        else:
            result, detail = "fail", f"under {guardian_below}, needs a named guardian"
    else:
        result, detail = "pass", f"age {years} meets minimum {minimum}"
    stated = applicant.get("stated_age")
    if stated is not None and str(stated) != str(years):
        detail += f"; stated_age {stated} differs from DOB-derived age {years}"
    return result, detail


def _induction_result(app: dict[str, Any], area: dict[str, Any], as_of: date) -> tuple[str, str]:
    entries = app.get("inductions")
    matching = [
        item.get("completed_on")
        for item in entries if isinstance(item, dict) and item.get("induction") == area.get("induction")
    ] if isinstance(entries, list) else []
    if not matching:
        return "fail", "no induction on record"
    try:
        completed = [date.fromisoformat(value) for value in matching if isinstance(value, str)]
        if len(completed) != len(matching):
            raise ValueError("invalid completion date")
        latest = max(completed)
    except ValueError:
        return "unclear", "induction completion date is invalid"
    if latest > as_of:
        return "unclear", f"induction date {latest.isoformat()} is in the future"
    expiry = add_months(latest, 12)
    if as_of <= expiry:
        return "pass", f"valid until {expiry.isoformat()}"
    return "fail", f"expired on {expiry.isoformat()}"


def _duration(start: str, end: str) -> int | None:
    if not isinstance(start, str) or not isinstance(end, str):
        return None
    if not re.fullmatch(r"\d{2}:\d{2}", start) or not re.fullmatch(r"\d{2}:\d{2}", end):
        return None
    try:
        start_minutes = int(start[:2]) * 60 + int(start[3:])
        end_minutes = int(end[:2]) * 60 + int(end[3:])
        if start_minutes >= 1440 or end_minutes >= 1440 or start_minutes == end_minutes:
            return None
        if int(start[3:]) >= 60 or int(end[3:]) >= 60:
            return None
        return (end_minutes - start_minutes) % 1440
    except ValueError:
        return None


def _week_minutes(day: str, hhmm: str, source_tz: str, monday: date, slot_tz: str) -> int:
    day_index = DAY_INDEX[day.strip().lower()]
    hours, minutes = (int(part) for part in hhmm.split(":"))
    local_day = monday + timedelta(days=day_index)
    local = datetime.combine(local_day, time(), tzinfo=ZoneInfo(source_tz))
    converted = (local + timedelta(hours=hours, minutes=minutes)).astimezone(ZoneInfo(slot_tz))
    return ((converted.date() - monday).days * 1440 + converted.hour * 60 + converted.minute) % WEEK


def _overlap(first: int, first_length: int, second: int, second_length: int) -> int:
    return max(
        0,
        *(min(first + first_length, second + second_length + shift)
          - max(first, second + shift) for shift in (-WEEK, 0, WEEK)),
    )


def _usable_windows(windows: list[Any]) -> list[tuple[dict[str, Any], int]]:
    usable = []
    for window in windows:
        if not isinstance(window, dict):
            continue
        day = window.get("day")
        if not isinstance(day, str) or day.strip().lower() not in DAY_INDEX:
            continue
        length = _duration(window.get("from"), window.get("to"))
        if length:
            usable.append((window, length))
    return usable


def _best_slot_overlap(usable: list[tuple[dict[str, Any], int]], area: dict[str, Any], timezone: str, slot_tz: str, monday: date) -> tuple[int, str, str]:
    best = (0, "", "")
    slots = area.get("open_slots", [])
    for window, window_length in usable:
        try:
            start = _week_minutes(window["day"], window["from"], timezone, monday, slot_tz)
        except (ValueError, KeyError, TypeError, ZoneInfoNotFoundError):
            continue
        for slot in slots if isinstance(slots, list) else []:
            if not isinstance(slot, list) or len(slot) != 3:
                continue
            slot_day, slot_from, slot_to = slot
            slot_length = _duration(slot_from, slot_to)
            if not slot_length or not isinstance(slot_day, str) or slot_day.lower() not in DAY_INDEX:
                continue
            try:
                slot_start = _week_minutes(slot_day, slot_from, slot_tz, monday, slot_tz)
            except (ValueError, KeyError, TypeError, ZoneInfoNotFoundError):
                continue
            amount = _overlap(start, window_length, slot_start, slot_length)
            if amount > best[0]:
                best = (amount, slot_day, f"{slot_from}-{slot_to}")
    return best


def _availability_result(app: dict[str, Any], area: dict[str, Any], config: dict[str, Any], monday: date) -> tuple[str, str]:
    availability = app.get("availability")
    availability = availability if isinstance(availability, dict) else {}
    timezone = availability.get("timezone")
    if not isinstance(timezone, str) or not timezone.strip():
        return "unclear", "no timezone"
    windows = availability.get("windows")
    notes = availability.get("notes")
    if not isinstance(windows, list) or not windows:
        detail = "no windows given" + (f"; notes: {notes}" if isinstance(notes, str) and notes else "")
        return "unclear", detail
    slot_tz = config.get("slot_timezone", "Asia/Kolkata")
    try:
        ZoneInfo(timezone)
        ZoneInfo(slot_tz)
    except (ZoneInfoNotFoundError, TypeError):
        return "unclear", "no timezone"
    usable = _usable_windows(windows)
    if not usable:
        return "unclear", "no usable availability windows"
    best = _best_slot_overlap(usable, area, timezone, slot_tz, monday)
    if best[0] >= 60:
        return "pass", f"overlap {best[0]} min on {best[1]} {best[2]} IST"
    return "fail", f"best overlap {best[0]} min, need 60"


def check_application(app: dict[str, Any], areas_cfg: dict[str, Any]) -> list[tuple[str, str, str, str, str]]:
    app_id = app.get("application_id", "")
    area_list = areas_cfg.get("areas", [])
    area_map = {
        item.get("area_id"): item for item in area_list
        if isinstance(item, dict) and isinstance(item.get("area_id"), str)
    } if isinstance(area_list, list) else {}
    as_of = _as_of(areas_cfg)
    monday = as_of - timedelta(days=as_of.weekday())
    applicant = app.get("applicant")
    applicant = applicant if isinstance(applicant, dict) else {}
    applicant = {**applicant, "_guardian": app.get("guardian")}
    requested = app.get("requested_areas")
    requested = requested if isinstance(requested, list) else []
    rows = []
    seen = set()
    for area_id in requested:
        if not isinstance(area_id, str) or not area_id.strip() or area_id in seen:
            continue
        seen.add(area_id)
        area = area_map.get(area_id)
        if area is None:
            rows.append((app_id, area_id, "area_open", "fail", f"unknown area {area_id}"))
            continue
        if area.get("status") != "open":
            details = ["closed"]
            if area.get("closed_until"):
                details.append(f"closed until {area['closed_until']}")
            if area.get("note"):
                details.append(str(area["note"]))
            rows.append((app_id, area_id, "area_open", "fail", "; ".join(details) or "closed"))
            continue
        rows.append((app_id, area_id, "area_open", "pass", "open"))
        age_result, age_detail = _age_result(applicant, area, as_of)
        rows.append((app_id, area_id, "age", age_result, age_detail))
        induction_result, induction_detail = _induction_result(app, area, as_of)
        rows.append((app_id, area_id, "induction", induction_result, induction_detail))
        availability_result, availability_detail = _availability_result(app, area, areas_cfg, monday)
        rows.append((app_id, area_id, "availability", availability_result, availability_detail))
    return rows