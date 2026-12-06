import csv
import json
from pathlib import Path

from src.pipeline import run_pipeline


def test_pipeline_completes_on_second_dataset_and_empty_applications(tmp_path):
    data = tmp_path / "second"
    data.mkdir()
    config = json.loads((Path(__file__).resolve().parents[1] / "data" / "areas.json").read_text())
    config["areas"].append({
        "area_id": "EXTRA", "name": "Extra bench", "min_age": 18,
        "guardian_below": 18, "induction": "IND-EXTRA",
        "status": "open", "open_slots": [["Wed", "10:00", "12:00"]],
    })
    (data / "areas.json").write_text(json.dumps(config), encoding="utf-8")
    valid = {
        "application_id": "SECOND-1", "submitted_at": "not-iso", "unknown_field": {"kept": True},
        "applicant": {"name": "Second Person", "email": "person@example.com", "date_of_birth": "1990-01-01"},
        "requested_areas": ["EXTRA"],
        "availability": {"timezone": "Asia/Kolkata", "windows": [{"day": "Wed", "from": "10:00", "to": "12:00"}]},
    }
    malformed = [
        "not-json",
        "null",
        json.dumps({**valid, "application_id": "SECOND-STRING-AREAS", "requested_areas": "EXTRA"}),
        json.dumps({**valid, "application_id": "SECOND-NULL-APPLICANT", "applicant": None}),
        json.dumps(valid),
    ]
    (data / "applications.jsonl").write_text("\n".join(malformed) + "\n", encoding="utf-8")
    output = tmp_path / "out"

    assert run_pipeline(data, output, offline=True) == 0
    rejects = list(csv.DictReader((output / "rejected.csv").open(newline="")))
    assert len(rejects) == 4
    assert len((output / "applications_current.jsonl").read_text().splitlines()) == 1
    draft = json.loads((output / "drafts.jsonl").read_text())
    assert any("submitted_at" in reason for reason in draft["review_reasons"])
    assert sum(row["area_id"] == "EXTRA" for row in csv.DictReader((output / "rule_checks.csv").open(newline=""))) == 4

    empty_data = tmp_path / "empty"
    empty_data.mkdir()
    (empty_data / "areas.json").write_text(json.dumps(config), encoding="utf-8")
    (empty_data / "applications.jsonl").write_bytes(b"")
    empty_output = tmp_path / "empty-out"
    assert run_pipeline(empty_data, empty_output, offline=True) == 0
    assert (empty_output / "drafts.jsonl").read_text() == ""
    assert (empty_output / "rejected.csv").read_text().startswith("line_number,")