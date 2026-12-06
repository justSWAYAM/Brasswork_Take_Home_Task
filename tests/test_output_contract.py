import json
from pathlib import Path

from src.offline import ALLOWED_TAGS


def test_model_backed_output_has_valid_drafts_and_evidence():
    root = Path(__file__).resolve().parents[1]
    output = root / "output"
    drafts = [json.loads(line) for line in (output / "drafts.jsonl").read_text(encoding="utf-8").splitlines()]
    applications = {
        record["application_id"]: record
        for record in map(json.loads, (output / "applications_current.jsonl").read_text(encoding="utf-8").splitlines())
    }
    expected_keys = {
        "application_id", "tags", "summary", "suggested_areas", "evidence",
        "questions_for_staff", "needs_review", "review_reasons", "drafted_by", "model",
    }

    assert len(drafts) == len(applications) == 205
    assert sum(draft["drafted_by"] == "llm" for draft in drafts) > len(drafts) / 2
    for draft in drafts:
        assert set(draft) == expected_keys
        assert set(draft["tags"]) <= ALLOWED_TAGS
        app = applications[draft["application_id"]]
        availability = app.get("availability")
        availability = availability if isinstance(availability, dict) else {}
        sources = {
            "experience": app.get("experience", ""),
            "project_idea": app.get("project_idea", ""),
            "availability_notes": availability.get("notes", ""),
        }
        for item in draft["evidence"]:
            assert item["field"] in sources
            assert item["quote"] in sources[item["field"]]