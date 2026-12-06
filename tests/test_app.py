import csv
import hashlib
import io
import json
import sqlite3

from src.app import _format_datetime, create_app


def test_datetime_display_formats_iso_values_for_people():
    assert _format_datetime("2026-11-06T10:00:00+05:30") == "Nov 6, 2026 · 10:00 AM UTC+05:30"
    assert _format_datetime("2026-11-06T00:00:00Z") == "Nov 6, 2026 · 12:00 AM UTC"
    assert _format_datetime("2026-11-06") == "Nov 6, 2026"
    assert _format_datetime("not-a-date") == "Date unclear"
    assert _format_datetime(None) == "Date not provided"


def make_output(folder):
    folder.mkdir()
    app = {
        "application_id": "APP-X",
        "submitted_at": "2026-11-01T10:00:00+05:30",
        "channel": "web",
        "applicant": {"name": "Test Person", "email": "TEST@example.com", "phone": "", "date_of_birth": "2000-01-01"},
        "guardian": None,
        "requested_areas": ["WOOD"],
        "availability": {"timezone": "Asia/Kolkata", "windows": [{"day": "Sat", "from": "10:00", "to": "12:00"}], "notes": ""},
        "experience": "I build a <script>alert('x')</script> shelf.",
        "project_idea": "A small shelf.",
        "inductions": [],
        "emergency_contact": {"name": "Contact", "phone": "123", "relationship": "friend"},
    }
    draft = {
        "application_id": "APP-X", "tags": ["woodworking"], "summary": "Draft summary",
        "suggested_areas": [], "evidence": [{"field": "experience", "quote": "small shelf"}],
        "questions_for_staff": [], "needs_review": True, "review_reasons": ["code: missing detail"],
        "drafted_by": "offline", "model": "",
    }
    (folder / "applications_current.jsonl").write_text(json.dumps(app) + "\n", encoding="utf-8")
    (folder / "drafts.jsonl").write_text(json.dumps(draft) + "\n", encoding="utf-8")
    (folder / "rule_checks.csv").write_text(
        "application_id,area_id,check,result,detail\nAPP-X,WOOD,induction,fail,no induction on record\n",
        encoding="utf-8",
    )
    (folder / "areas.json").write_text(json.dumps({"as_of": "2026-12-01", "areas": [{"area_id": "WOOD", "name": "Woodshop"}]}), encoding="utf-8")


def client_for(tmp_path):
    output = tmp_path / "output"
    make_output(output)
    application = create_app(output, tmp_path / "decisions.db")
    application.config.update(TESTING=True)
    return application.test_client(), output


def test_decline_requires_reason_and_does_not_store_invalid_decision(tmp_path):
    client, _ = client_for(tmp_path)

    response = client.post("/application/APP-X/decision", data={"decision": "decline", "decided_by": "Reviewer"})

    assert response.status_code == 400
    assert b"reason is required" in response.data.lower()
    assert client.get("/history").data.count(b"APP-X") == 0


def test_decision_change_history_and_identical_submission(tmp_path):
    client, output = client_for(tmp_path)
    client.post("/application/APP-X/decision", data={"decision": "book_induction", "decided_by": "Reviewer"})
    client.post("/application/APP-X/decision", data={"decision": "decline", "reason": "No response", "decided_by": "Reviewer"})
    client.post("/application/APP-X/decision", data={"decision": "decline", "reason": "No response", "decided_by": "Reviewer"})

    history = client.get("/history").data
    assert history.count(b"Created") == 1
    assert history.count(b"Changed") == 1
    assert client.get("/application/APP-X").status_code == 200
    with sqlite3.connect(tmp_path / "decisions.db") as connection:
        changed_at = connection.execute("SELECT changed_at FROM decision_history LIMIT 1").fetchone()[0]
    assert changed_at.endswith("+00:00")


def test_exports_have_expected_rows_and_revision_count(tmp_path):
    client, _ = client_for(tmp_path)
    client.post("/application/APP-X/decision", data={"decision": "ask_more_info", "reason": "Clarify project", "decided_by": "Reviewer"})

    response = client.get("/export/decisions.csv")
    rows = list(csv.DictReader(io.StringIO(response.get_data(as_text=True))))

    assert response.headers["Content-Disposition"].startswith("attachment;")
    assert rows[0]["application_id"] == "APP-X"
    assert rows[0]["applicant_name"] == "Test Person"
    assert rows[0]["revisions"] == "1"


def test_detail_escapes_applicant_html_and_never_mutates_pipeline_outputs(tmp_path):
    client, output = client_for(tmp_path)
    before = {
        path.name: hashlib.sha256(path.read_bytes()).hexdigest()
        for path in output.iterdir()
    }

    response = client.get("/application/APP-X")

    after = {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in output.iterdir()}
    assert b"<script>alert('x')</script>" not in response.data
    assert b"&lt;script&gt;" in response.data
    assert b"Contact" in response.data
    assert b"relationship: friend" in response.data
    assert b"{'name': 'Contact'" not in response.data
    assert before == after


def test_unknown_application_is_404_and_filters_work(tmp_path):
    client, _ = client_for(tmp_path)
    assert client.get("/application/MISSING").status_code == 404
    assert b"APP-X" in client.get("/?needs_review=yes&area=WOOD&tag=woodworking").data


def test_non_string_email_is_rendered_as_missing(tmp_path):
    client, output = client_for(tmp_path)
    applications_path = output / "applications_current.jsonl"
    application = json.loads(applications_path.read_text())
    application["applicant"]["email"] = 123
    applications_path.write_text(json.dumps(application) + "\n", encoding="utf-8")

    response = client.get("/application/APP-X")

    assert response.status_code == 200
    assert b"Not provided" in response.data


def test_detail_formats_guardian_and_handles_bad_availability_shape(tmp_path):
    client, output = client_for(tmp_path)
    applications_path = output / "applications_current.jsonl"
    application = json.loads(applications_path.read_text())
    application["guardian"] = {"name": "Named Guardian", "email": "adult@example.com", "phone": "555"}
    application["availability"] = {"timezone": 42, "windows": "not-a-list", "notes": 7}
    applications_path.write_text(json.dumps(application) + "\n", encoding="utf-8")

    response = client.get("/application/APP-X")

    assert response.status_code == 200
    assert b"Named Guardian" in response.data
    assert b"Email: adult@example.com" in response.data
    assert b"Phone: 555" in response.data
    assert b"Timezone unclear" in response.data