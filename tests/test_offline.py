import socket

from src.offline import ALLOWED_TAGS, offline_draft


def areas():
    return {"areas": [
        {"area_id": "ELEC", "name": "Electronics bench"},
        {"area_id": "WOOD", "name": "Woodshop"},
        {"area_id": "PRINT3D", "name": "3D printers"},
    ]}


def test_offline_draft_schema_tags_evidence_and_suggestions():
    draft = offline_draft(
        "I solder small Arduino kits.",
        "A 3D printed case for my sensor.",
        "Weekday evenings",
        {**areas(), "requested_areas": ["ELEC", "PRINT3D"]},
    )

    assert set(draft) == {
        "tags", "summary", "suggested_areas", "evidence", "questions_for_staff",
        "needs_review", "review_reasons", "drafted_by", "model",
    }
    assert draft["tags"] == ["3d_printing", "electronics"]
    assert set(draft["tags"]) <= ALLOWED_TAGS
    assert {item["area_id"] for item in draft["suggested_areas"]} == {"ELEC", "PRINT3D"}
    assert all(item["quote"] in ("I solder small Arduino kits.", "A 3D printed case for my sensor.") for item in draft["evidence"])
    assert draft["drafted_by"] == "offline"


def test_requested_areas_do_not_create_tags_or_suggestions():
    draft = offline_draft("", "", "", {**areas(), "requested_areas": ["WOOD"]})
    assert draft["tags"] == []
    assert draft["suggested_areas"] == []
    assert draft["needs_review"] is True


def test_offline_path_does_not_use_network(monkeypatch):
    def blocked(*args, **kwargs):
        raise AssertionError("network was used")

    monkeypatch.setattr(socket, "socket", blocked)
    draft = offline_draft("I write Python scripts", "", "", areas())
    assert draft["tags"] == ["software"]