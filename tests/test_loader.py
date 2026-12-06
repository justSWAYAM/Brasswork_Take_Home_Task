import json

from src.loader import dedupe_applications, load_applications, norm_text


def application(application_id="APP-1", name="A Person", **overrides):
    value = {
        "application_id": application_id,
        "submitted_at": "2026-11-01T10:00:00+05:30",
        "applicant": {
            "name": name,
            "email": "person@example.com",
            "phone": "",
            "date_of_birth": "2000-01-01",
        },
        "requested_areas": ["WOOD"],
    }
    value.update(overrides)
    return value


def write_lines(path, lines):
    path.write_bytes(b"\n".join(lines) + b"\n")


def test_loader_handles_bom_blank_invalid_utf8_and_bad_json(tmp_path):
    path = tmp_path / "applications.jsonl"
    write_lines(
        path,
        [
            b"\xef\xbb\xbf" + json.dumps(application()).encode(),
            b"   ",
            b"\xff",
            b"{truncated",
        ],
    )

    records, rejects = load_applications(path)

    assert [line for line, _ in records] == [1]
    assert [(line, reason) for line, _, reason in rejects] == [
        (2, "blank line"),
        (3, "invalid UTF-8"),
        (4, rejects[2][2]),
    ]
    assert rejects[2][2].startswith("invalid JSON: ")


def test_loader_rejects_required_field_boundaries(tmp_path):
    path = tmp_path / "applications.jsonl"
    values = [
        None,
        {"application_id": " ", "applicant": {}},
        {"application_id": "APP-2"},
        application(applicant={"name": "  ", "email": "a@b", "phone": ""}),
        application(applicant={"name": "A", "email": " \t", "phone": "\n"}),
        application(requested_areas=[]),
        application(requested_areas=[" ", 3]),
    ]
    write_lines(path, [json.dumps(value).encode() for value in values])

    _, rejects = load_applications(path)

    assert [reason for _, _, reason in rejects] == [
        "line is not a JSON object",
        "missing application_id",
        "missing applicant",
        "missing applicant name",
        "no contact (email or phone)",
        "no requested areas",
        "no requested areas",
    ]


def test_dedupe_uses_name_and_dob_and_keeps_latest(tmp_path):
    path = tmp_path / "applications.jsonl"
    records_data = [
        application("APP-OLD", "Zoya Menon", submitted_at="2026-11-05T10:00:00+05:30", applicant={"name": "Zoya Menon", "email": "zoya@example.com", "date_of_birth": "1990-04-04"}),
        application("KIRAN", "Kiran Kulkarni", applicant={"name": "Kiran Kulkarni", "email": "shared@example.com", "date_of_birth": "2011-01-01"}),
        application("DIVYA", "Divya Kulkarni", applicant={"name": "Divya Kulkarni", "email": "shared@example.com", "date_of_birth": "2013-01-01"}),
        application("APP-NEW", "Zoya Menon", submitted_at="2026-11-20T10:00:00+05:30", applicant={"name": "Zoya Menon", "email": "ZOYA.MENON66\u200b@EXAMPLE.COM", "date_of_birth": "1990-04-04"}),
    ]
    write_lines(path, [json.dumps(value).encode() for value in records_data])
    records, rejects = load_applications(path)

    current, superseded = dedupe_applications(records)

    assert not rejects
    assert [record[1]["application_id"] for record in current] == ["KIRAN", "DIVYA", "APP-NEW"]
    assert superseded == [("APP-OLD", "APP-NEW")]


def test_dedupe_same_id_tie_uses_later_line(tmp_path):
    path = tmp_path / "applications.jsonl"
    value = application("APP-DUP")
    write_lines(path, [json.dumps(value).encode(), json.dumps(value).encode()])
    records, _ = load_applications(path)

    current, superseded = dedupe_applications(records)

    assert [line for line, _ in current] == [2]
    assert superseded == [("APP-DUP", "APP-DUP")]


def test_bad_dates_sort_before_valid_dates(tmp_path):
    path = tmp_path / "applications.jsonl"
    records_data = [
        application("LATER", submitted_at="2026-11-20T10:00:00+05:30"),
        application("BAD", submitted_at="not-a-date"),
    ]
    write_lines(path, [json.dumps(value).encode() for value in records_data])
    records, _ = load_applications(path)

    current, superseded = dedupe_applications(records)

    assert current[0][1]["application_id"] == "LATER"
    assert superseded == [("BAD", "LATER")]


def test_norm_text_removes_invisible_format_chars():
    assert norm_text(" ZOYA.\u200bMENON66@EXAMPLE.COM ") == "zoya.menon66@example.com"


def test_non_string_email_with_valid_phone_dedupes_safely(tmp_path):
    path = tmp_path / "applications.jsonl"
    value = application(applicant={
        "name": "Phone Contact", "email": 123, "phone": "+91 70000 00000",
        "date_of_birth": "",
    })
    write_lines(path, [json.dumps(value).encode()])
    records, rejects = load_applications(path)

    current, superseded = dedupe_applications(records)

    assert not rejects
    assert len(current) == 1
    assert not superseded