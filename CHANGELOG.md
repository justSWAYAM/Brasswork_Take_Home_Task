# Changelog

All notable changes to this project are recorded here.

## [Unreleased]

### Added

- Workspace skills for interface craft and WebGL craft with bundled reference libraries.

## [1.0.0] - 2026-12-06

### Added

- Complete review workflow, operator documentation, CI, immutable-data checks, and second-dataset coverage.
- Gemini-backed drafts and generated evaluation results, with rate-limit and output-validation fallbacks recorded.
- Defensive JSONL loading, repeat-applicant handling, and code-only area, age, induction, and availability rules.
- Shared text flags, offline drafts, privacy-limited LLM requests, exact evidence, and automatic offline fallback.
- Local Flask review app with isolated decision history, filters, evidence highlighting, and CSV exports.
- Draft evaluation with generated agreement, stability, latency, fallback, and raw per-run results.
- One-command setup and launch script that prints the review URL and prepares offline output when needed.

### Fixed

- Formatted guardian and emergency-contact details for scanning and made malformed availability display safely.

## [0.1.0] - 2026-12-06

### Added

- Defensive JSONL validation, normalized repeat-applicant handling, and code-only application rules.
- Shared text flags, deterministic offline drafting, exact evidence quotes, and the CLI pipeline outputs.
- Pipeline summary reporting and resilience coverage for malformed and empty datasets.