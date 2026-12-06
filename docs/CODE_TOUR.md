# Code Tour

- `src/loader.py`: `load_applications` parses and validates each line; `norm_text` removes invisible format characters for identity and email comparisons; `dedupe_applications` keeps the latest submission. The key is normalized name plus DOB, falling back to name plus contact only when DOB is missing.
- `src/rules.py`: `check_application` emits the per-area checks; `add_months` defines the inclusive anniversary date; `_week_minutes` and `_overlap` convert and compare weekly time windows across Sunday/Monday.
- `src/textflags.py`: `text_flags` is shared by offline and model paths. These are review hints, not eligibility checks.
- `src/offline.py`: `offline_draft` tags only terms from experience and project text, then returns exact source excerpts and requested-area suggestions.
- `src/llm.py`: `chat` lazily imports `requests`, retries rate limits and server errors, and retries once without `response_format` when unsupported.
- `src/drafter.py`: `build_messages` limits model input; `_json_object` parses responses; `sanitize` enforces tags, area mapping, and exact evidence; `draft_one` falls back offline.
- `src/pipeline.py`: `run_pipeline` coordinates the loader, rules, and drafter, then writes generated outputs. App-level flags are added after drafting.
- `src/app.py`: `create_app` reads pipeline outputs and registers routes. `decisions` and `decision_history` live in SQLite, separate from drafts. `_highlight` escapes each text fragment before adding fixed mark tags.
- `src/eval.py`: `run_eval` calls the same drafter on the labelled sample and writes computed metrics and raw outputs.
- `tests/`: boundary tests cover malformed data, deduplication, timezones, sanitization, offline network isolation, web decisions, and source-file checksums.