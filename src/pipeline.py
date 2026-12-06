import argparse
import csv
import json
import math
import os
import statistics
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

from src.drafter import draft_one
from src.loader import dedupe_applications, load_applications, write_csv, write_rejected_csv, write_superseded_csv
from src.rules import check_application


def _valid_submitted_at(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed.tzinfo is not None and parsed.utcoffset() is not None
    except ValueError:
        return False


def _application_flags(app: dict[str, Any], config: dict[str, Any], rules: list[tuple]) -> list[str]:
    flags = []
    if not _valid_submitted_at(app.get("submitted_at")):
        flags.append("code: submitted_at is missing or invalid")
    applicant = app.get("applicant")
    applicant = applicant if isinstance(applicant, dict) else {}
    try:
        born = date.fromisoformat(applicant.get("date_of_birth", ""))
        as_of = date.fromisoformat(config.get("as_of", "2026-12-01"))
        age = as_of.year - born.year - ((as_of.month, as_of.day) < (born.month, born.day))
        stated = applicant.get("stated_age")
        if stated is not None and str(stated) != str(age):
            flags.append(f"code: stated_age {stated} differs from DOB-derived age {age}")
    except (TypeError, ValueError):
        pass
    for _, area_id, check, result, detail in rules:
        if check == "age" and result == "fail":
            flags.append(f"code: {area_id} age check failed: {detail}")
        elif result == "unclear" and check != "induction":
            flags.append(f"code: {area_id} {check} is unclear: {detail}")
    return list(dict.fromkeys(flags))


def _apply_flags(draft: dict[str, Any], flags: list[str]) -> None:
    reasons = list(dict.fromkeys(draft.get("review_reasons", []) + flags))
    draft["review_reasons"] = reasons
    draft["needs_review"] = bool(reasons) or bool(draft.get("needs_review"))


def _draft_all(applications: list[dict[str, Any]], config: dict[str, Any], use_llm: bool, limit: int | None, rules_by_app: dict[str, list[tuple]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    llm_count = (len(applications) if limit is None else min(max(limit, 0), len(applications))) if use_llm else 0
    results: list[tuple[dict[str, Any], dict[str, Any]] | None] = [None] * len(applications)
    llm_indices = list(range(llm_count)) if use_llm else []
    def run(index: int, llm_enabled: bool) -> tuple[dict[str, Any], dict[str, Any]]:
        app = applications[index]
        return draft_one(app, {**config, "requested_areas": app.get("requested_areas", [])}, llm_enabled)
    if llm_indices:
        try:
            workers = max(1, int(os.getenv("LLM_CONCURRENCY", "4")))
        except ValueError:
            workers = 4
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = {index: pool.submit(run, index, True) for index in llm_indices}
            for index in llm_indices:
                results[index] = futures[index].result()
    for index in range(llm_count, len(applications)):
        results[index] = run(index, False)
    drafts, metadata = [], []
    for app, result in zip(applications, results):
        draft, meta = result
        flags = _application_flags(app, config, rules_by_app.get(app.get("application_id", ""), []))
        _apply_flags(draft, flags)
        draft = {"application_id": app.get("application_id", ""), **draft}
        drafts.append(draft)
        metadata.append(meta)
    return drafts, metadata


def _report(lines_read: int, rejects: list, superseded: list, drafts: list[dict[str, Any]], rules: list[tuple], metadata: list[dict[str, Any]], mode: str, limit: int | None) -> str:
    by_kind = Counter(draft["drafted_by"] for draft in drafts)
    rule_counts = Counter((row[2], row[3]) for row in rules)
    latencies = [meta["latency_s"] for meta, draft in zip(metadata, drafts) if draft["drafted_by"] in {"llm", "offline-fallback"}]
    lines = [
        "# Pipeline report", "", f"Mode: {mode}", f"Input lines read: {lines_read}",
        f"Rejected: {len(rejects)}", f"Superseded: {len(superseded)}",
        f"Current applications: {len(drafts)}", f"Needs review: {sum(bool(item['needs_review']) for item in drafts)}",
        "", "## Draft counts", "",
    ]
    for name in ("llm", "offline", "offline-fallback"):
        lines.append(f"- {name}: {by_kind[name]}")
    if mode == "llm" and limit is not None and limit < len(drafts):
        lines.extend(["", f"LLM limit: {min(max(limit, 0), len(drafts))}; remaining drafts used offline."])
    lines.extend(["", "## Rule results", "", "| Check | Result | Count |", "|---|---|---:|"])
    for (check, result), count in sorted(rule_counts.items()):
        lines.append(f"| {check} | {result} | {count} |")
    if latencies:
        ordered = sorted(latencies)
        p95 = ordered[max(0, math.ceil(0.95 * len(ordered)) - 1)]
        lines.extend([
            "", "## LLM draft latency", "", f"- Mean: {statistics.mean(ordered):.3f}s",
            f"- Median: {statistics.median(ordered):.3f}s", f"- P95: {p95:.3f}s",
        ])
    else:
        lines.extend(["", "## LLM draft latency", "", "No LLM attempts were made."])
    lines.extend(["", "## Fallbacks", ""])
    fallbacks = [
        (draft["application_id"], meta.get("fallback_reason"))
        for draft, meta in zip(drafts, metadata) if draft["drafted_by"] == "offline-fallback"
    ]
    if fallbacks:
        lines.extend(f"- {app_id}: {reason or 'unspecified error'}" for app_id, reason in fallbacks)
    else:
        lines.append("No LLM fallbacks.")
    return "\n".join(lines) + "\n"


def _load_areas(input_path: Path) -> dict[str, Any]:
    with (input_path / "areas.json").open(encoding="utf-8") as handle:
        config = json.load(handle)
    if not isinstance(config, dict) or not isinstance(config.get("areas"), list):
        raise ValueError("areas.json must contain an areas list")
    return config


def _load_records(input_path: Path) -> tuple[int, list, list]:
    applications_path = input_path / "applications.jsonl"
    if not applications_path.exists():
        print("applications.jsonl is missing; continuing with no applications.", file=sys.stderr)
        return 0, [], []
    line_count = len(applications_path.read_bytes().splitlines())
    records, rejects = load_applications(applications_path)
    return line_count, records, rejects


def _write_jsonl(path: Path, records: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")


def _write_outputs(output_path: Path, config: dict[str, Any], raw_apps: list[dict[str, Any]], drafts: list[dict[str, Any]], rejects: list, superseded: list, rules: list[tuple], metadata: list[dict[str, Any]], lines_read: int, mode: str, limit: int | None) -> None:
    write_rejected_csv(output_path / "rejected.csv", rejects)
    write_superseded_csv(output_path / "superseded.csv", superseded)
    flat_rules = [(*row[:4], " ".join(str(row[4]).splitlines())) for row in rules]
    write_csv(output_path / "rule_checks.csv", ["application_id", "area_id", "check", "result", "detail"], flat_rules)
    (output_path / "areas.json").write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    _write_jsonl(output_path / "drafts.jsonl", drafts)
    _write_jsonl(output_path / "applications_current.jsonl", raw_apps)
    report = _report(lines_read, rejects, superseded, drafts, flat_rules, metadata, mode, limit)
    (output_path / "pipeline_report.md").write_text(report, encoding="utf-8")


def run_pipeline(input_dir: str | Path, output_dir: str | Path, offline: bool = False, limit: int | None = None) -> int:
    input_path, output_path = Path(input_dir), Path(output_dir)
    try:
        output_path.mkdir(parents=True, exist_ok=True)
        config = _load_areas(input_path)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"Cannot load areas.json or create output directory: {exc}", file=sys.stderr)
        return 1
    load_dotenv()
    env_ready = all(os.getenv(name) for name in ("LLM_BASE_URL", "LLM_MODEL", "LLM_API_KEY"))
    use_llm = not offline and env_ready
    if not offline and not env_ready:
        print("LLM settings are incomplete; drafting all applications offline.", file=sys.stderr)
    lines_read, records, rejects = _load_records(input_path)
    current, superseded = dedupe_applications(records)
    raw_apps = [record for _, record in current]
    rule_rows = [row for app in raw_apps for row in check_application(app, config)]
    rules_by_app: dict[str, list[tuple]] = {}
    for row in rule_rows:
        rules_by_app.setdefault(row[0], []).append(row)
    drafts, metadata = _draft_all(raw_apps, config, use_llm, limit, rules_by_app)
    try:
        mode = "offline" if offline or not use_llm else "llm"
        _write_outputs(output_path, config, raw_apps, drafts, rejects, superseded, rule_rows, metadata, lines_read, mode, limit)
    except OSError as exc:
        print(f"Cannot write output files: {exc}", file=sys.stderr)
        return 1
    counts = Counter(draft["drafted_by"] for draft in drafts)
    print(f"Read {lines_read} lines; rejected {len(rejects)}, superseded {len(superseded)}, current {len(current)}; drafts {dict(counts)}.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Process makerspace applications and draft reviewer notes.")
    parser.add_argument("--input", default="data")
    parser.add_argument("--output", default="output")
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--limit", type=int)
    args = parser.parse_args(argv)
    return run_pipeline(args.input, args.output, args.offline, args.limit)


if __name__ == "__main__":
    raise SystemExit(main())