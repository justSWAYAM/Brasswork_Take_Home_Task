import csv
import json
import re
import unicodedata
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

Record = tuple[int, dict[str, Any]]
Reject = tuple[int, str, str]


def norm_text(value: str) -> str:
    value = unicodedata.normalize("NFKC", value or "")
    value = "".join(char for char in value if unicodedata.category(char) != "Cf")
    return " ".join(value.casefold().split())


def _validate(value: Any) -> str | None:
    if not isinstance(value, dict):
        return "line is not a JSON object"
    application_id = value.get("application_id")
    if not isinstance(application_id, str) or not application_id.strip():
        return "missing application_id"
    applicant = value.get("applicant")
    if not isinstance(applicant, dict):
        return "missing applicant"
    name = applicant.get("name")
    if not isinstance(name, str) or not name.strip():
        return "missing applicant name"
    contact = any(
        isinstance(applicant.get(field), str) and applicant[field].strip()
        for field in ("email", "phone")
    )
    if not contact:
        return "no contact (email or phone)"
    areas = value.get("requested_areas")
    if not isinstance(areas, list) or not any(
        isinstance(area, str) and area.strip() for area in areas
    ):
        return "no requested areas"
    return None


def load_applications(path: str | Path) -> tuple[list[Record], list[Reject]]:
    records: list[Record] = []
    rejects: list[Reject] = []
    for line_number, raw in enumerate(Path(path).read_bytes().splitlines(), 1):
        application_id = ""
        try:
            if not raw.strip():
                rejects.append((line_number, application_id, "blank line"))
                continue
            if line_number == 1 and raw.startswith(b"\xef\xbb\xbf"):
                raw = raw[3:]
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError:
                rejects.append((line_number, application_id, "invalid UTF-8"))
                continue
            try:
                value = json.loads(text)
            except json.JSONDecodeError as exc:
                rejects.append((line_number, application_id, f"invalid JSON: {exc.msg}"))
                continue
            if isinstance(value, dict) and isinstance(value.get("application_id"), str):
                application_id = value["application_id"]
            reason = _validate(value)
            if reason:
                rejects.append((line_number, application_id, reason))
            else:
                records.append((line_number, value))
        except Exception as exc:
            rejects.append((line_number, application_id, f"unexpected error: {exc}"))
    return records, rejects


def _identity(record: dict[str, Any]) -> tuple[str, str]:
    applicant = record.get("applicant") or {}
    name = norm_text(applicant.get("name", ""))
    dob = applicant.get("date_of_birth")
    if isinstance(dob, str) and dob.strip():
        return name, dob.strip()
    email = applicant.get("email")
    phone = applicant.get("phone")
    normalized_email = norm_text(email) if isinstance(email, str) else ""
    fallback = normalized_email or re.sub(r"\D", "", phone if isinstance(phone, str) else "")
    return name, fallback


def _submitted_at(record: dict[str, Any]) -> datetime:
    value = record.get("submitted_at")
    if not isinstance(value, str):
        return datetime.min.replace(tzinfo=timezone.utc)
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            return datetime.min.replace(tzinfo=timezone.utc)
        return parsed.astimezone(timezone.utc)
    except ValueError:
        return datetime.min.replace(tzinfo=timezone.utc)


def dedupe_applications(records: list[Record]) -> tuple[list[Record], list[tuple[str, str]]]:
    groups: dict[tuple[str, str], list[Record]] = defaultdict(list)
    for item in records:
        groups[_identity(item[1])].append(item)
    current: list[Record] = []
    superseded: list[tuple[str, str]] = []
    current_lines = set()
    for group in groups.values():
        ordered = sorted(group, key=lambda item: (_submitted_at(item[1]), item[0]))
        latest_id = ordered[-1][1]["application_id"]
        current_lines.add(ordered[-1][0])
        superseded.extend((item[1]["application_id"], latest_id) for item in ordered[:-1])
    current = [item for item in records if item[0] in current_lines]
    return current, superseded


def write_csv(path: str | Path, header: list[str], rows: list[tuple[Any, ...]]) -> None:
    with Path(path).open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)


def write_rejected_csv(path: str | Path, rows: list[Reject]) -> None:
    write_csv(path, ["line_number", "application_id", "reason"], rows)


def write_superseded_csv(path: str | Path, rows: list[tuple[str, str]]) -> None:
    write_csv(path, ["application_id", "replaced_by"], rows)