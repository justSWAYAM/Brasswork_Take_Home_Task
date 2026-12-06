from src.rules import add_months, check_application


def config(open_slots=None, **area_overrides):
    area = {
        "area_id": "PRINT3D",
        "name": "3D printers",
        "min_age": 12,
        "guardian_below": 16,
        "induction": "IND-PRINT",
        "open_slots": open_slots or [["Sat", "10:00", "14:00"]],
        "status": "open",
    }
    area.update(area_overrides)
    return {"as_of": "2026-12-01", "slot_timezone": "Asia/Kolkata", "areas": [area]}


def app(**overrides):
    value = {
        "application_id": "APP-1",
        "applicant": {"name": "A Person", "date_of_birth": "2000-01-01"},
        "requested_areas": ["PRINT3D"],
        "availability": {
            "timezone": "Asia/Kolkata",
            "windows": [{"day": "Sat", "from": "10:00", "to": "11:00"}],
        },
        "inductions": [],
    }
    value.update(overrides)
    return value


def rows_for(application, areas=None):
    return check_application(application, areas or config())


def test_unknown_and_closed_area_stop_after_one_area_open_row():
    value = app(requested_areas=["MISSING", "PRINT3D"])
    rules = config(status="closed", closed_until="2027-02-15", note="renovation")

    rows = rows_for(value, rules)

    assert rows == [
        ("APP-1", "MISSING", "area_open", "fail", "unknown area MISSING"),
        ("APP-1", "PRINT3D", "area_open", "fail", "closed; closed until 2027-02-15; renovation"),
    ]


def test_area_order_and_repeated_area_ids_are_preserved_once():
    value = app(requested_areas=["PRINT3D", "PRINT3D"])
    rows = rows_for(value)
    assert [row[2] for row in rows] == ["area_open", "age", "induction", "availability"]


def test_age_guardian_and_stated_age_details():
    value = app(
        applicant={"name": "Young Person", "date_of_birth": "2012-12-02", "stated_age": 19},
        guardian={"name": "Named adult", "email": "adult@example.com"},
    )

    age = rows_for(value)[1]

    assert age[3] == "pass"
    assert "guardian named: Named adult" in age[4]
    assert "stated_age 19 differs from DOB-derived age 13" in age[4]


def test_age_failure_missing_dob_and_guardian_contact_cases():
    too_young = app(applicant={"name": "Child", "date_of_birth": "2020-01-01"})
    missing_dob = app(applicant={"name": "Unknown"})
    no_guardian = app(applicant={"name": "Teen", "date_of_birth": "2012-01-01"})
    no_guardian_contact = app(
        applicant={"name": "Teen", "date_of_birth": "2012-01-01"},
        guardian={"name": "Adult"},
    )

    assert rows_for(too_young)[1][3] == "fail"
    assert rows_for(missing_dob)[1][3] == "unclear"
    assert rows_for(no_guardian)[1][3] == "fail"
    assert rows_for(no_guardian_contact)[1][3] == "unclear"


def test_induction_expiry_is_inclusive_and_uses_latest_record():
    valid = app(inductions=[{"induction": "IND-PRINT", "completed_on": "2025-12-01"}])
    expired = app(inductions=[{"induction": "IND-PRINT", "completed_on": "2025-11-28"}])
    latest = app(inductions=[
        {"induction": "IND-PRINT", "completed_on": "2025-12-10"},
        {"induction": "IND-PRINT", "completed_on": "2025-11-28"},
    ])

    assert rows_for(valid)[2][3] == "pass"
    assert "valid until 2026-12-01" in rows_for(valid)[2][4]
    assert rows_for(expired)[2][3] == "fail"
    assert rows_for(latest)[2][3] == "pass"
    assert add_months(__import__("datetime").date(2024, 1, 31), 1).isoformat() == "2024-02-29"


def test_induction_unknown_cases_are_not_area_blockers():
    future = app(inductions=[{"induction": "IND-PRINT", "completed_on": "2027-01-01"}])
    malformed = app(inductions=[{"induction": "IND-PRINT", "completed_on": "bad"}])
    assert rows_for(app())[2][3] == "fail"
    assert rows_for(future)[2][3] == "unclear"
    assert rows_for(malformed)[2][3] == "unclear"


def test_london_window_converts_to_ist_and_meets_120_minutes():
    value = app(availability={
        "timezone": "Europe/London",
        "windows": [{"day": "Saturday", "from": "05:00", "to": "07:00"}],
    })

    row = rows_for(value)[3]

    assert row[3] == "pass"
    assert "overlap 120 min" in row[4]


def test_exactly_60_minutes_passes_and_59_fails():
    exact = app(availability={"timezone": "Asia/Kolkata", "windows": [{"day": "Sat", "from": "10:00", "to": "11:00"}]})
    short = app(availability={"timezone": "Asia/Kolkata", "windows": [{"day": "Sat", "from": "10:00", "to": "10:59"}]})
    assert rows_for(exact)[3][3] == "pass"
    assert rows_for(short)[3][3] == "fail"


def test_midnight_and_sunday_to_monday_week_wraparound():
    monday_slot = config(open_slots=[["Mon", "00:00", "01:00"]])
    sunday_window = app(availability={"timezone": "Asia/Kolkata", "windows": [{"day": "Sun", "from": "23:00", "to": "01:00"}]})
    midnight_slot = config(open_slots=[["Tue", "22:00", "23:00"]])
    late_window = app(availability={"timezone": "Asia/Kolkata", "windows": [{"day": "Tue", "from": "21:00", "to": "00:00"}]})

    assert rows_for(sunday_window, monday_slot)[3][3] == "pass"
    assert rows_for(late_window, midnight_slot)[3][3] == "pass"


def test_missing_timezone_windows_and_unusable_windows_are_unclear():
    missing_tz = app(availability={"windows": [{"day": "Sat", "from": "10:00", "to": "11:00"}]})
    no_windows = app(availability={"timezone": "Asia/Kolkata", "windows": [], "notes": "weekday evenings"})
    unusable = app(availability={"timezone": "Asia/Kolkata", "windows": [{"day": "Sat", "from": "10:00", "to": "10:00"}]})
    bad_timezone = app(availability={"timezone": "Not/AZone", "windows": []})

    assert rows_for(missing_tz)[3][3:] == ("unclear", "no timezone")
    assert "weekday evenings" in rows_for(no_windows)[3][4]
    assert rows_for(unusable)[3][3] == "unclear"
    assert rows_for(bad_timezone)[3][3] == "unclear"


def test_malformed_window_types_and_times_are_unusable_not_crashes():
    value = app(availability={
        "timezone": "Asia/Kolkata",
        "windows": [
            {"day": 5, "from": "10:00", "to": "11:00"},
            {"day": "Sat", "from": "10:99", "to": "11:00"},
        ],
    })

    assert rows_for(value)[3][3] == "unclear"