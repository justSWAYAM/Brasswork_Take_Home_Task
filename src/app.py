import argparse
import csv
import io
import json
import os
import sqlite3
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

from flask import Flask, abort, current_app, make_response, redirect, render_template, request, url_for
from markupsafe import Markup, escape

from src.loader import norm_text

DECISIONS = {"book_induction", "ask_more_info", "decline"}
OUTPUT_FILES = ("applications_current.jsonl", "drafts.jsonl", "rule_checks.csv")


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    values = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            try:
                value = json.loads(line)
                if isinstance(value, dict):
                    values.append(value)
            except json.JSONDecodeError:
                continue
    return values


def _highlight(text: Any, quotes: list[str]) -> Markup:
    if not isinstance(text, str):
        return Markup("")
    matches = []
    for quote in quotes:
        if isinstance(quote, str) and quote:
            position = text.find(quote)
            if position >= 0:
                matches.append((position, quote))
    matches.sort(key=lambda item: (item[0], -len(item[1])))
    parts = []
    cursor = 0
    for position, quote in matches:
        if position < cursor:
            continue
        parts.extend([escape(text[cursor:position]), Markup("<mark>"), escape(quote), Markup("</mark>")])
        cursor = position + len(quote)
    parts.append(escape(text[cursor:]))
    return Markup("").join(parts)


def _load_inputs(output_dir: Path) -> dict[str, Any]:
    missing = [name for name in OUTPUT_FILES if not (output_dir / name).is_file()]
    if missing:
        raise FileNotFoundError(
            f"Missing {', '.join(missing)} in {output_dir}. Run the pipeline first."
        )
    applications = _read_jsonl(output_dir / "applications_current.jsonl")
    drafts = _read_jsonl(output_dir / "drafts.jsonl")
    by_id = {
        item.get("application_id"): item for item in applications
        if isinstance(item.get("application_id"), str)
    }
    drafts_by_id = {
        item.get("application_id"): item for item in drafts
        if isinstance(item.get("application_id"), str)
    }
    rules: dict[str, list[dict[str, str]]] = {}
    with (output_dir / "rule_checks.csv").open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            rules.setdefault(row.get("application_id", ""), []).append(row)
    config_path = output_dir / "areas.json"
    if not config_path.exists():
        config_path = Path(__file__).resolve().parents[1] / "data" / "areas.json"
    try:
        config = json.loads(config_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        config = {"areas": [], "as_of": "2026-12-01"}
    area_list = config.get("areas", []) if isinstance(config, dict) else []
    area_names = {
        item.get("area_id"): item.get("name", item.get("area_id"))
        for item in area_list if isinstance(item, dict)
    } if isinstance(area_list, list) else {}
    return {
        "applications": applications,
        "by_id": by_id,
        "drafts": drafts_by_id,
        "rules": rules,
        "area_names": area_names,
        "as_of": config.get("as_of", "2026-12-01") if isinstance(config, dict) else "2026-12-01",
    }


def _connection(app: Flask) -> sqlite3.Connection:
    return sqlite3.connect(app.config["DB_PATH"])


def _init_db(app: Flask) -> None:
    path = app.config["DB_PATH"]
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(path) as connection:
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS decisions(
              application_id TEXT PRIMARY KEY,
              decision TEXT NOT NULL CHECK(decision IN ('book_induction','ask_more_info','decline')),
              reason TEXT NOT NULL DEFAULT '',
              decided_by TEXT NOT NULL,
              updated_at TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS decision_history(
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              application_id TEXT NOT NULL,
              action TEXT NOT NULL,
              decision TEXT NOT NULL,
              reason TEXT NOT NULL DEFAULT '',
              decided_by TEXT NOT NULL,
              changed_at TEXT NOT NULL);
        """)


def _decisions(connection: sqlite3.Connection) -> dict[str, dict[str, str]]:
    connection.row_factory = sqlite3.Row
    rows = connection.execute("SELECT * FROM decisions").fetchall()
    return {row["application_id"]: dict(row) for row in rows}


def _record_decision(app: Flask, application_id: str, decision: str, reason: str, decided_by: str) -> bool:
    connection = _connection(app)
    try:
        connection.execute("BEGIN IMMEDIATE")
        previous = connection.execute(
            "SELECT decision, reason FROM decisions WHERE application_id = ?", (application_id,)
        ).fetchone()
        if previous and previous[0] == decision and previous[1] == reason:
            connection.rollback()
            return False
        action = "changed" if previous else "created"
        changed_at = datetime.now(timezone.utc).isoformat()
        connection.execute(
            "INSERT INTO decisions(application_id, decision, reason, decided_by, updated_at) "
            "VALUES (?, ?, ?, ?, ?) ON CONFLICT(application_id) DO UPDATE SET "
            "decision=excluded.decision, reason=excluded.reason, decided_by=excluded.decided_by, updated_at=excluded.updated_at",
            (application_id, decision, reason, decided_by, changed_at),
        )
        connection.execute(
            "INSERT INTO decision_history(application_id, action, decision, reason, decided_by, changed_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (application_id, action, decision, reason, decided_by, changed_at),
        )
        connection.commit()
        return True
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def _history(connection: sqlite3.Connection, application_id: str | None = None) -> list[dict[str, Any]]:
    connection.row_factory = sqlite3.Row
    if application_id:
        rows = connection.execute(
            "SELECT * FROM decision_history WHERE application_id = ? ORDER BY id DESC", (application_id,)
        ).fetchall()
    else:
        rows = connection.execute("SELECT * FROM decision_history ORDER BY id DESC").fetchall()
    return [dict(row) for row in rows]


def _age(application: dict[str, Any], as_of: str) -> str:
    applicant = application.get("applicant")
    applicant = applicant if isinstance(applicant, dict) else {}
    try:
        born = date.fromisoformat(applicant.get("date_of_birth", ""))
        reference = date.fromisoformat(as_of)
        years = reference.year - born.year - ((reference.month, reference.day) < (born.month, born.day))
        return str(years)
    except (TypeError, ValueError):
        return "unclear"


def _clean_email(value: Any) -> str:
    return norm_text(value) if isinstance(value, str) else ""


def _availability_display(application: dict[str, Any]) -> dict[str, Any]:
    raw = application.get("availability")
    if not isinstance(raw, dict):
        return {"timezone": "Not provided", "windows": [], "notes": ""}
    timezone = raw.get("timezone")
    timezone = timezone.strip() if isinstance(timezone, str) and timezone.strip() else "Timezone unclear"
    raw_windows = raw.get("windows")
    windows = []
    if isinstance(raw_windows, list):
        for item in raw_windows:
            if not isinstance(item, dict):
                continue
            windows.append({
                "day": item.get("day") if isinstance(item.get("day"), str) else "Unclear day",
                "start": item.get("from") if isinstance(item.get("from"), str) else "Unclear time",
                "end": item.get("to") if isinstance(item.get("to"), str) else "Unclear time",
            })
    notes = raw.get("notes")
    return {"timezone": timezone, "windows": windows, "notes": notes if isinstance(notes, str) else ""}


def _submitted_sort(value: Any) -> str:
    if not isinstance(value, str):
        return ""
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            return ""
        return parsed.astimezone().isoformat()
    except ValueError:
        return ""


def _format_datetime(value: Any) -> str:
    if not isinstance(value, str) or not value.strip():
        return "Date not provided"
    raw_value = value.strip()
    try:
        parsed = datetime.fromisoformat(raw_value.replace("Z", "+00:00"))
    except ValueError:
        return "Date unclear"

    date_text = f"{parsed.strftime('%b')} {parsed.day}, {parsed.year}"
    if "T" not in raw_value and " " not in raw_value:
        return date_text

    time_text = parsed.strftime("%I:%M %p").lstrip("0")
    offset = parsed.utcoffset()
    if offset is None:
        timezone_text = ""
    else:
        seconds = int(offset.total_seconds())
        if seconds == 0:
            timezone_text = " UTC"
        else:
            sign = "+" if seconds > 0 else "-"
            hours, remainder = divmod(abs(seconds), 3600)
            minutes = remainder // 60
            timezone_text = f" UTC{sign}{hours:02}:{minutes:02}"
    return f"{date_text} · {time_text}{timezone_text}"


def _csv_response(filename: str, header: list[str], rows: list[list[Any]]):
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(header)
    writer.writerows(rows)
    response = make_response(output.getvalue())
    response.headers["Content-Type"] = "text/csv; charset=utf-8"
    response.headers["Content-Disposition"] = f"attachment; filename={filename}"
    return response


def _snapshot() -> dict[str, Any]:
    return _load_inputs(Path(current_app.config["OUTPUT_DIR"]))


def _detail_rules(data: dict[str, Any], application_id: str) -> dict[str, list[dict[str, str]]]:
    grouped: dict[str, list[dict[str, str]]] = {}
    for row in data["rules"].get(application_id, []):
        area_id = row.get("area_id", "")
        row["area_name"] = data["area_names"].get(area_id, area_id)
        row["display_result"] = "needs induction" if row.get("check") == "induction" and row.get("result") == "fail" else row.get("result", "unclear")
        grouped.setdefault(area_id, []).append(row)
    return grouped


def _evidence_quotes(draft: dict[str, Any]) -> dict[str, list[str]]:
    quotes = {field: [] for field in ("experience", "project_idea", "availability_notes")}
    for item in draft.get("evidence", []):
        if isinstance(item, dict) and item.get("field") in quotes and isinstance(item.get("quote"), str):
            quotes[item["field"]].append(item["quote"])
    return quotes


def _detail_context(data: dict[str, Any], application_id: str, error: str | None = None) -> dict[str, Any]:
    application = data["by_id"].get(application_id)
    if application is None:
        abort(404)
    draft = data["drafts"].get(application_id, {})
    connection = _connection(current_app._get_current_object())
    try:
        current = _decisions(connection).get(application_id)
        history = _history(connection, application_id)
    finally:
        connection.close()
    applicant = application.get("applicant")
    applicant = applicant if isinstance(applicant, dict) else {}
    requested = application.get("requested_areas", [])
    area_names = [data["area_names"].get(area, area) for area in requested if isinstance(area, str)] if isinstance(requested, list) else []
    return {
        "application": application, "applicant": applicant,
        "cleaned_email": _clean_email(applicant.get("email", "")),
        "age": _age(application, data["as_of"]), "area_names": area_names,
        "availability": _availability_display(application),
        "draft": draft, "grouped_rules": _detail_rules(data, application_id),
        "quotes": _evidence_quotes(draft), "current": current, "history": history,
        "error": error,
    }


def _navigation(data: dict[str, Any], application_id: str) -> tuple[str | None, str | None]:
    ids = [item.get("application_id", "") for item in data["applications"]]
    position = ids.index(application_id)
    return ids[position - 1] if position else None, ids[position + 1] if position + 1 < len(ids) else None


def _render_detail(application_id: str, error: str | None = None, status: int = 200):
    data = _snapshot()
    if application_id not in data["by_id"]:
        abort(404)
    previous, next_id = _navigation(data, application_id)
    page = render_template(
        "detail.html", **_detail_context(data, application_id, error),
        previous=previous, next=next_id,
    )
    return page, status


def _list_item(application: dict[str, Any], data: dict[str, Any], decisions: dict[str, dict[str, str]]) -> dict[str, Any]:
    application_id = application.get("application_id", "")
    draft, checks = data["drafts"].get(application_id, {}), data["rules"].get(application_id, [])
    applicant = application.get("applicant")
    applicant = applicant if isinstance(applicant, dict) else {}
    requested = application.get("requested_areas", [])
    requested = requested if isinstance(requested, list) else []
    return {
        "id": application_id, "name": applicant.get("name", ""),
        "email": _clean_email(applicant.get("email", "")), "areas": requested,
        "area_names": [data["area_names"].get(value, value) for value in requested if isinstance(value, str)],
        "tags": draft.get("tags", []), "needs_review": bool(draft.get("needs_review")),
        "fail_count": sum(row.get("result") == "fail" for row in checks),
        "unclear_count": sum(row.get("result") == "unclear" for row in checks),
        "decision": decisions.get(application_id), "submitted_at": application.get("submitted_at", ""),
    }


def _filter_items(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    decision = request.args.get("decision", "undecided")
    if decision == "undecided":
        items = [item for item in items if not item["decision"]]
    elif decision in DECISIONS:
        items = [item for item in items if item["decision"] and item["decision"]["decision"] == decision]
    needs = request.args.get("needs_review", "any")
    if needs in {"yes", "no"}:
        items = [item for item in items if item["needs_review"] == (needs == "yes")]
    area, tag = request.args.get("area", ""), request.args.get("tag", "")
    if area:
        items = [item for item in items if area in item["areas"]]
    if tag:
        items = [item for item in items if tag in item["tags"]]
    rules = request.args.get("rules", "")
    if rules == "all_pass":
        items = [item for item in items if not item["fail_count"] and not item["unclear_count"]]
    elif rules in {"failed", "unclear"}:
        key = "fail_count" if rules == "failed" else "unclear_count"
        items = [item for item in items if item[key]]
    query = request.args.get("q", "").casefold()
    if query:
        items = [item for item in items if query in " ".join(map(str, (item["id"], item["name"], item["email"]))).casefold()]
    sort = request.args.get("sort", "submitted")
    if sort == "needs_review":
        items.sort(key=lambda item: (not item["needs_review"], _submitted_sort(item["submitted_at"])))
    elif sort == "name":
        items.sort(key=lambda item: str(item["name"]).casefold())
    else:
        items.sort(key=lambda item: _submitted_sort(item["submitted_at"]), reverse=True)
    return items


def _index():
    data = _snapshot()
    connection = _connection(current_app._get_current_object())
    try:
        decisions = _decisions(connection)
    finally:
        connection.close()
    items = [_list_item(application, data, decisions) for application in data["applications"]]
    total, review_count = len(items), sum(item["needs_review"] for item in items)
    undecided = sum(not item["decision"] for item in items)
    return render_template(
        "list.html", items=_filter_items(items), total=total, undecided=undecided,
        review_count=review_count, filters=request.args, area_names=data["area_names"], decisions=DECISIONS,
    )


def _detail(application_id: str):
    return _render_detail(application_id)[0]


def _decision_error(chosen: str, reason: str, reviewer: str) -> str | None:
    if chosen not in DECISIONS:
        return "Choose one of the three available decisions."
    if not reviewer:
        return "Reviewer name is required."
    if chosen == "decline" and not reason:
        return "A reason is required to decline."
    if len(reason) > 1000:
        return "Reason must be 1,000 characters or fewer."
    return None


def _decision(application_id: str):
    if application_id not in _snapshot()["by_id"]:
        abort(404)
    chosen = request.form.get("decision", "")
    reason = request.form.get("reason", "").strip()
    reviewer = request.form.get("decided_by", "").strip()
    error = _decision_error(chosen, reason, reviewer)
    if error:
        return _render_detail(application_id, error, 400)
    app = current_app._get_current_object()
    _record_decision(app, application_id, chosen, reason, reviewer)
    response = make_response(redirect(url_for("detail", application_id=application_id)))
    response.set_cookie("reviewer_name", reviewer, max_age=31536000, httponly=True, samesite="Lax")
    return response


def _history_page():
    app = current_app._get_current_object()
    connection = _connection(app)
    try:
        rows = _history(connection)
    finally:
        connection.close()
    data = _snapshot()
    names = {}
    for application_id, application in data["by_id"].items():
        applicant = application.get("applicant")
        names[application_id] = applicant.get("name", "") if isinstance(applicant, dict) else ""
    return render_template("history.html", rows=rows, names=names)


def _decision_export_rows(data: dict[str, Any], decisions: dict[str, dict[str, str]], revisions: dict[str, int]) -> list[list[Any]]:
    rows = []
    for application_id, value in decisions.items():
        application = data["by_id"].get(application_id, {})
        applicant = application.get("applicant")
        name = applicant.get("name", "") if isinstance(applicant, dict) else ""
        rows.append([application_id, name, value["decision"], value["reason"], value["decided_by"], value["updated_at"], revisions.get(application_id, 0)])
    return rows


def _export_decisions():
    data = _snapshot()
    connection = _connection(current_app._get_current_object())
    try:
        decisions = _decisions(connection)
        revisions = dict(connection.execute("SELECT application_id, COUNT(*) FROM decision_history GROUP BY application_id").fetchall())
    finally:
        connection.close()
    header = ["application_id", "applicant_name", "decision", "reason", "decided_by", "updated_at", "revisions"]
    return _csv_response("decisions.csv", header, _decision_export_rows(data, decisions, revisions))


def _export_history():
    connection = _connection(current_app._get_current_object())
    try:
        rows = _history(connection)
    finally:
        connection.close()
    keys = ("application_id", "action", "decision", "reason", "decided_by", "changed_at")
    return _csv_response("history.csv", list(keys), [[row[key] for key in keys] for row in rows])


def _reviewer_context() -> dict[str, str]:
    return {"reviewer_name": request.cookies.get("reviewer_name", "")}


def _register_routes(app: Flask) -> None:
    app.add_url_rule("/", "index", _index, methods=["GET"])
    app.add_url_rule("/application/<application_id>", "detail", _detail, methods=["GET"])
    app.add_url_rule("/application/<application_id>/decision", "decision", _decision, methods=["POST"])
    app.add_url_rule("/history", "history", _history_page, methods=["GET"])
    app.add_url_rule("/export/decisions.csv", "export_decisions", _export_decisions, methods=["GET"])
    app.add_url_rule("/export/history.csv", "export_history", _export_history, methods=["GET"])


def create_app(output_dir: str | Path = "output", db_path: str | Path | None = None) -> Flask:
    output_path = Path(output_dir).resolve()
    default_db = Path(__file__).resolve().parents[1] / "instance" / "decisions.db"
    database = str(db_path or os.getenv("BRASSWORK_DB") or default_db)
    app = Flask(__name__, instance_path=str(Path(__file__).resolve().parents[1] / "instance"))
    app.config.update(OUTPUT_DIR=output_path, DB_PATH=database)
    app.add_template_filter(_highlight, "highlight")
    app.add_template_filter(_format_datetime, "datetime_display")
    app.context_processor(_reviewer_context)
    _init_db(app)
    _register_routes(app)
    return app


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Start the local application review app.")
    parser.add_argument("--output", default="output")
    parser.add_argument("--port", type=int, default=5000)
    args = parser.parse_args(argv)
    try:
        app = create_app(args.output)
        for filename in OUTPUT_FILES:
            if not (Path(args.output) / filename).is_file():
                raise FileNotFoundError(f"Missing {filename}; run the pipeline first.")
    except OSError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    app.run(host="127.0.0.1", port=args.port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())