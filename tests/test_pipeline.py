import csv
import json
import socket
from pathlib import Path

from src.offline import ALLOWED_TAGS
from src.pipeline import run_pipeline


def test_offline_pipeline_writes_all_outputs_without_network(tmp_path, monkeypatch):
    data = Path(__file__).resolve().parents[1] / "data"
    output = tmp_path / "output"
    for key in ("LLM_BASE_URL", "LLM_MODEL", "LLM_API_KEY"):
        monkeypatch.delenv(key, raising=False)

    def blocked(*args, **kwargs):
        raise AssertionError("offline pipeline attempted network access")

    monkeypatch.setattr(socket, "socket", blocked)

    assert run_pipeline(data, output, offline=True) == 0

    expected = {
        "rejected.csv", "superseded.csv", "rule_checks.csv", "drafts.jsonl",
        "applications_current.jsonl", "pipeline_report.md", "areas.json",
    }
    assert expected <= {path.name for path in output.iterdir()}
    drafts = [json.loads(line) for line in (output / "drafts.jsonl").read_text().splitlines()]
    assert drafts and all(draft["drafted_by"] == "offline" for draft in drafts)
    assert len(drafts) == sum(1 for _ in (output / "applications_current.jsonl").open())
    assert all(set(draft) == {
        "application_id", "tags", "summary", "suggested_areas", "evidence",
        "questions_for_staff", "needs_review", "review_reasons", "drafted_by", "model",
    } for draft in drafts)
    current = {
        record["application_id"]: record
        for record in map(json.loads, (output / "applications_current.jsonl").read_text().splitlines())
    }
    for draft in drafts:
        assert set(draft["tags"]) <= ALLOWED_TAGS
        record = current[draft["application_id"]]
        availability = record.get("availability")
        availability = availability if isinstance(availability, dict) else {}
        fields = {
            "experience": record.get("experience", ""),
            "project_idea": record.get("project_idea", ""),
            "availability_notes": availability.get("notes", ""),
        }
        for item in draft["evidence"]:
            assert item["quote"] in fields[item["field"]]
    with (output / "rejected.csv").open(newline="") as handle:
        rejects = list(csv.DictReader(handle))
    assert {row["line_number"] for row in rejects} >= {"156"}
    assert "APP-99744" in {row["application_id"] for row in rejects}
    assert "APP-99745" in {row["application_id"] for row in rejects}
    assert len(rejects) == 3
    with (output / "superseded.csv").open(newline="") as handle:
        superseded = list(csv.DictReader(handle))
    assert {row["application_id"]: row["replaced_by"] for row in superseded} == {
        "APP-41327": "APP-41327", "APP-76366": "APP-24485",
    }
    current_ids = {
        json.loads(line)["application_id"]
        for line in (output / "applications_current.jsonl").read_text().splitlines()
    }
    assert {"APP-62677", "APP-92817"} <= current_ids
    age_mismatch = next(draft for draft in drafts if draft["application_id"] == "APP-45073")
    assert any("stated_age" in reason for reason in age_mismatch["review_reasons"])
    with (output / "rule_checks.csv").open(newline="") as handle:
        rule_rows = list(csv.DictReader(handle))
    unknown = [row for row in rule_rows if row["application_id"] == "APP-33641" and row["area_id"] == "ROBOTICS"]
    assert len(unknown) == 1 and unknown[0]["check"] == "area_open" and unknown[0]["result"] == "fail"
    laser_rows = [row for row in rule_rows if row["area_id"] == "LASER"]
    assert len(laser_rows) == 1 and laser_rows[0]["check"] == "area_open"
    assert "2027-02-15" in laser_rows[0]["detail"]