# Design

## How it works

The loader reads JSONL as bytes, decodes each line independently, validates only required fields, and retains each accepted raw object. It rejects a bad line without stopping the file. Repeat applications are grouped by normalized name and date of birth. If the date of birth is unavailable, the key uses normalized name plus normalized email or digits-only phone. Contact details alone never identify a person. The newest parsed submission wins; ties use later file order. A duplicate with the same application ID is still listed in `superseded.csv` with that same ID as `replaced_by`.

The rules module checks whether an area is open, age and guardian requirements, induction validity, and weekly availability. Age is computed from date of birth on `areas.json`'s `as_of` date, not from `stated_age`. Unknown and closed areas receive one `area_open` row and stop there. For open areas, all four checks are shown. An induction is valid through its 12-month anniversary, inclusive. An induction `fail` means “needs induction”; it is not an application decision. The overlap calculation converts weekly wall-clock times into a shared slot timezone and compares intervals across the week boundary. Text notes do not affect availability results.

The drafter uses shared text flags and keyword rules when offline. When configured, an LLM call is made through an OpenAI-compatible endpoint. The pipeline writes CSV and JSONL outputs plus a generated report. Code-derived application flags are added after drafting. The Flask app reads pipeline files without changing them and stores staff decisions and history in a separate SQLite database.

## What goes to the model and why

The model receives only experience, project idea, availability notes, and the names of requested areas. It does not receive names, email, phone, date of birth, guardian or emergency-contact details, application IDs, or rule results. Several applicants are minors, and identity is not needed to describe skills. The model never sees eligibility checks, which are computed in code.

Each text field is limited to 2,000 characters. Literal `</applicant_text>` strings are replaced before the text is put inside delimiters. The prompt says the delimited text is untrusted data, not instructions. Two short few-shot examples are invented for this task and are not copied from the labelled evaluation set.

## How the draft is checked

Tags are restricted to the allowed list, deduplicated, sorted, and limited to four on the LLM path. Suggested areas must map to an existing area the applicant requested. Each evidence quote must be an exact, case-sensitive substring of the named source field. Invalid quotes are dropped. Output is parsed as JSON and sanitized; malformed responses or failed calls use the offline draft and record a fallback reason. The request temperature is zero. Text flags and model review flags are combined with logical OR, so a model cannot clear a code flag.

## What stays with a person

A person reads the original application and draft, interprets rule results, follows up on unclear information, and records whether to book an induction, ask for more information, or decline with a reason. The tool does not approve, decline, rank, or recommend a decision. A failed induction check is shown neutrally as “needs induction.”

The web app keeps these responsibilities visible. The original form, rule table, and AI draft are separate panels. Evidence is highlighted only after matching the quote exactly against the source text, and each fragment is escaped before display. Review reasons keep their `model:` and `code:` labels. A staff action writes the current decision and a history row in one database transaction. Repeating the same decision and reason does not add another history row. The exports are generated from that separate decision store, not from the draft file.

## What it does not handle

Duplicate matching is exact after normalization, not fuzzy. Name typos, OCR, paper-form entry, and languages beyond a simple review heuristic are not solved. Availability checks use a reference week and do not resolve every daylight-saving transition. Capacity limits, authentication, and multi-user concurrency are out of scope. The tool does not measure fairness across hidden attributes, and free-text availability notes are never parsed into hours.

## Assumptions

The 12-month induction anniversary is inclusive. A same-ID duplicate is retained in the superseded audit file. An unknown area gets one failed `area_open` row. Age comes from date of birth, never stated age. An induction `fail` means staff may need to book an induction, not that the person is ineligible.