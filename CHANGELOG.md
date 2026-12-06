# Changelog

All notable changes to this project are recorded here.

## [Unreleased]

### Added

- Defensive JSONL loading, normalized identity keys, and repeat-applicant handling.
- Code-only area, age, guardian, induction, and timezone-aware availability checks.
- Shared text-based review flags and offline keyword drafts with exact evidence quotes.
- Offline-first CLI pipeline with CSV/JSONL outputs and generated pipeline reports.
- Lazy OpenAI-compatible chat client, privacy-limited prompts, response sanitization, retries, and offline fallback.
- Local Flask review desk with distinct application/rule/draft panels and separate SQLite decisions/history.
- Filtered application list, evidence highlighting, keyboard navigation, and decision/history CSV exports.
- Repeatable draft evaluation with computed metrics, error cases, stability, latency, and raw per-run JSON.

## [1.0.0] - 2026-12-06

### Added

- Complete review workflow, operator documentation, CI, immutable-data checks, and second-dataset coverage.
- Gemini-backed drafts and generated evaluation results, with rate-limit and output-validation fallbacks recorded.

## [0.1.0] - 2026-12-06

### Added

- Defensive JSONL validation, normalized repeat-applicant handling, and code-only application rules.
- Shared text flags, deterministic offline drafting, exact evidence quotes, and the CLI pipeline outputs.
- Pipeline summary reporting and resilience coverage for malformed and empty datasets.