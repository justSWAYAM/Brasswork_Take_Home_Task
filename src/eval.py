import argparse
import itertools
import json
import math
import os
import statistics
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
from typing import Any

from dotenv import load_dotenv

from src.drafter import draft_one
from src.offline import ALLOWED_TAGS


def _read_samples(path: Path) -> list[dict[str, Any]]:
    samples = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            sample = json.loads(line)
            if isinstance(sample, dict):
                samples.append(sample)
    return samples


def _ratio(numerator: float, denominator: float) -> float | None:
    return numerator / denominator if denominator else None


def _tag_scores(samples: list[dict[str, Any]], outputs: list[dict[str, Any]]) -> dict[str, Any]:
    tag_tp = tag_fp = tag_fn = exact = 0
    per_tag = {tag: {"tp": 0, "fp": 0, "fn": 0} for tag in ALLOWED_TAGS}
    for sample, output in zip(samples, outputs):
        expected = set(sample.get("expected_tags", []))
        actual = set(output["draft"].get("tags", []))
        tag_tp += len(expected & actual)
        tag_fp += len(actual - expected)
        tag_fn += len(expected - actual)
        exact += expected == actual
        for tag in ALLOWED_TAGS:
            per_tag[tag]["tp"] += tag in expected & actual
            per_tag[tag]["fp"] += tag in actual - expected
            per_tag[tag]["fn"] += tag in expected - actual
    precision = _ratio(tag_tp, tag_tp + tag_fp)
    recall = _ratio(tag_tp, tag_tp + tag_fn)
    f1 = _ratio(2 * precision * recall, precision + recall) if precision is not None and recall is not None else None
    return {
        "tag_precision": precision, "tag_recall": recall, "tag_f1": f1,
        "exact_match": _ratio(exact, len(samples)),
        "per_tag": {
            tag: {"precision": _ratio(counts["tp"], counts["tp"] + counts["fp"]),
                  "recall": _ratio(counts["tp"], counts["tp"] + counts["fn"])}
            for tag, counts in per_tag.items()
        },
    }


def _review_scores(samples: list[dict[str, Any]], outputs: list[dict[str, Any]]) -> dict[str, Any]:
    tp = fp = fn = tn = 0
    for sample, output in zip(samples, outputs):
        expected_review = bool(sample.get("expected_needs_review"))
        actual_review = bool(output["draft"].get("needs_review"))
        if expected_review and actual_review:
            tp += 1
        elif actual_review:
            fp += 1
        elif expected_review:
            fn += 1
        else:
            tn += 1
    review_precision = _ratio(tp, tp + fp)
    review_recall = _ratio(tp, tp + fn)
    return {
        "review_accuracy": _ratio(tp + tn, tp + fp + fn + tn),
        "review_precision": review_precision, "review_recall": review_recall,
        "confusion": {"TP": tp, "FP": fp, "FN": fn, "TN": tn},
    }


def _score_run(samples: list[dict[str, Any]], outputs: list[dict[str, Any]]) -> dict[str, Any]:
    return {**_tag_scores(samples, outputs), **_review_scores(samples, outputs)}


def _mean(values: list[float | None]) -> float | None:
    available = [value for value in values if value is not None]
    return statistics.mean(available) if available else None


def _fmt(value: float | None, percent: bool = True) -> str:
    if value is None:
        return "n/a"
    return f"{value * 100:.1f}%" if percent else f"{value:.3f}"


def _jaccard(first: set[str], second: set[str]) -> float:
    union = first | second
    return len(first & second) / len(union) if union else 1.0


def _tag_section(scores: list[dict[str, Any]]) -> list[str]:
    lines = ["## Tag agreement", "", "| Run | Micro precision | Micro recall | Micro F1 | Exact-set match |", "|---|---:|---:|---:|---:|"]
    for index, score in enumerate(scores, 1):
        lines.append(f"| {index} | {_fmt(score['tag_precision'])} | {_fmt(score['tag_recall'])} | {_fmt(score['tag_f1'])} | {_fmt(score['exact_match'])} |")
    lines.append(
        f"| Mean | {_fmt(_mean([s['tag_precision'] for s in scores]))} | "
        f"{_fmt(_mean([s['tag_recall'] for s in scores]))} | {_fmt(_mean([s['tag_f1'] for s in scores]))} | "
        f"{_fmt(_mean([s['exact_match'] for s in scores]))} |"
    )
    lines.extend(["", "### Per-tag agreement (mean across runs)", "", "| Tag | Precision | Recall |", "|---|---:|---:|"])
    for tag in sorted(ALLOWED_TAGS):
        lines.append(f"| {tag} | {_fmt(_mean([s['per_tag'][tag]['precision'] for s in scores]))} | {_fmt(_mean([s['per_tag'][tag]['recall'] for s in scores]))} |")
    return lines


def _review_section(samples: list[dict[str, Any]], scores: list[dict[str, Any]]) -> list[str]:
    lines = ["## Needs-review agreement", "", "| Run | Accuracy | Precision | Recall | TP | FP | FN | TN |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for index, score in enumerate(scores, 1):
        confusion = score["confusion"]
        lines.append(f"| {index} | {_fmt(score['review_accuracy'])} | {_fmt(score['review_precision'])} | {_fmt(score['review_recall'])} | {confusion['TP']} | {confusion['FP']} | {confusion['FN']} | {confusion['TN']} |")
    lines.append(
        f"| Mean | {_fmt(_mean([s['review_accuracy'] for s in scores]))} | "
        f"{_fmt(_mean([s['review_precision'] for s in scores]))} | {_fmt(_mean([s['review_recall'] for s in scores]))} | "
        f"{_mean([s['confusion']['TP'] for s in scores]):.1f} | {_mean([s['confusion']['FP'] for s in scores]):.1f} | "
        f"{_mean([s['confusion']['FN'] for s in scores]):.1f} | {_mean([s['confusion']['TN'] for s in scores]):.1f} |"
    )
    positives = sum(bool(sample.get("expected_needs_review")) for sample in samples)
    lines.extend(["", f"Only {positives} labelled samples are positive for needs_review, so these numbers are noisy."])
    return lines


def _wrong_case_section(samples: list[dict[str, Any]], runs: list[list[dict[str, Any]]]) -> list[str]:
    lines = ["## Cases that go wrong", "", "| Sample | Text | Expected tags | Got tags | Expected review | Got review | Wrong runs | Drafted by |", "|---|---|---|---|---|---|---:|---|"]
    for index, sample in enumerate(samples):
        outputs = [run[index] for run in runs]
        expected_tags = set(sample.get("expected_tags", []))
        wrong = [output for output in outputs if
                 set(output["draft"].get("tags", [])) != expected_tags or
                 bool(output["draft"].get("needs_review")) != bool(sample.get("expected_needs_review"))]
        if not wrong:
            continue
        text = f"{sample.get('experience', '')} {sample.get('project_idea', '')}".strip().replace("|", "\\|").replace("\n", " ").replace("\r", " ")[:100]
        expected = ", ".join(sorted(sample.get("expected_tags", []))) or "none"
        got = ", ".join(sorted(outputs[-1]["draft"].get("tags", []))) or "none"
        by = ", ".join(sorted({item["draft"].get("drafted_by", "") for item in outputs}))
        lines.append(f"| {sample.get('sample_id', '')} | {text} | {expected} | {got} | {bool(sample.get('expected_needs_review'))} | {bool(outputs[-1]['draft'].get('needs_review'))} | {len(wrong)} | {by} |")
    return lines


def _stability_section(samples: list[dict[str, Any]], runs: list[list[dict[str, Any]]]) -> list[str]:
    tag_stable = sum(len({tuple(sorted(item["draft"].get("tags", []))) for item in [run[i] for run in runs]}) == 1 for i in range(len(samples)))
    review_stable = sum(len({bool(run[i]["draft"].get("needs_review")) for run in runs}) == 1 for i in range(len(samples)))
    jaccards = [
        _jaccard(set(first[index]["draft"].get("tags", [])), set(second[index]["draft"].get("tags", [])))
        for first, second in itertools.combinations(runs, 2) for index in range(len(samples))
    ]
    return ["## Stability across runs", "",
        f"- Identical tag sets in all runs: {_fmt(_ratio(tag_stable, len(samples)))}",
        f"- Identical needs_review in all runs: {_fmt(_ratio(review_stable, len(samples)))}",
        f"- Mean pairwise Jaccard of tag sets: {_fmt(statistics.mean(jaccards) if jaccards else None)}",
    ]


def _runtime_section(runs: list[list[dict[str, Any]]], wall_time: float, sample_count: int) -> list[str]:
    latencies = [item["meta"]["latency_s"] for run in runs for item in run]
    ordered = sorted(latencies)
    p95 = ordered[max(0, math.ceil(0.95 * len(ordered)) - 1)] if ordered else None
    lines = ["## Latency per draft", ""]
    if ordered:
        lines.extend([
            f"- Mean: {statistics.mean(ordered):.3f}s", f"- Median: {statistics.median(ordered):.3f}s",
            f"- P95: {p95:.3f}s", f"- Minimum: {min(ordered):.3f}s", f"- Maximum: {max(ordered):.3f}s",
        ])
    else:
        lines.append("No drafts were produced.")
    lines.append(f"- Total wall time: {wall_time:.3f}s")
    fallback_items = [item for run in runs for item in run if item["draft"].get("drafted_by") == "offline-fallback"]
    lines.extend(["", "## Fallbacks", "", f"Fallback drafts: {len(fallback_items)}"])
    if fallback_items:
        for reason in sorted({item["meta"].get("fallback_reason") or "unspecified" for item in fallback_items}):
            count = sum((item["meta"].get("fallback_reason") or "unspecified") == reason for item in fallback_items)
            lines.append(f"- {count}: {reason}")
    lines.extend([
        "", "## Limitations", "",
        f"This evaluation uses {sample_count} labelled samples from one annotator. The code review flags overlap with the labelled traps. "
        "The few-shot examples were invented to avoid leakage from the labelled sample. A small sample cannot establish fairness or reliable performance.",
    ])
    return lines


def _render_report(timestamp: str, mode: str, model: str, host: str, samples: list[dict[str, Any]], runs: list[list[dict[str, Any]]], scores: list[dict[str, Any]], wall_time: float) -> str:
    header = ["# Draft evaluation", "", f"UTC timestamp: {timestamp}", f"Mode: {mode}", f"Model: {model or 'none'}", f"Provider host: {host or 'none'}", f"Samples: {len(samples)}", f"Runs: {len(runs)}", ""]
    sections = [
        _tag_section(scores), [""], _review_section(samples, scores), [""],
        _wrong_case_section(samples, runs), [""], _stability_section(samples, runs), [""],
        _runtime_section(runs, wall_time, len(samples)),
    ]
    return "\n".join(header + [line for section in sections for line in section]) + "\n"


def _run_drafts(samples: list[dict[str, Any]], run_count: int, use_llm: bool) -> tuple[list[list[dict[str, Any]]], list[dict[str, Any]]]:
    runs, scores = [], []
    for _ in range(run_count):
        outputs = []
        for sample in samples:
            fields = {
                "experience": sample.get("experience", ""),
                "project_idea": sample.get("project_idea", ""),
                "availability": {"notes": ""}, "requested_areas": [],
            }
            draft, meta = draft_one(fields, {"areas": [], "requested_areas": []}, use_llm)
            outputs.append({"sample_id": sample.get("sample_id", ""), "draft": draft, "meta": meta})
        runs.append(outputs)
        scores.append(_score_run(samples, outputs))
    return runs, scores


def run_eval(data_dir: str | Path, output_dir: str | Path, offline: bool = False, runs: int = 3, out_path: str | Path | None = None) -> int:
    if runs < 1:
        print("--runs must be at least one", file=sys.stderr)
        return 2
    data_path, output_path = Path(data_dir), Path(output_dir)
    target = Path(out_path) if out_path else output_path / "eval.md"
    try:
        samples = _read_samples(data_path / "labelled_sample.jsonl")
        target.parent.mkdir(parents=True, exist_ok=True)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Cannot load labelled samples or write report: {exc}", file=sys.stderr)
        return 1
    load_dotenv()
    env_ready = all(os.getenv(name) for name in ("LLM_BASE_URL", "LLM_MODEL", "LLM_API_KEY"))
    use_llm = not offline and env_ready
    mode = "llm" if use_llm else "offline"
    model = os.getenv("LLM_MODEL", "") if use_llm else ""
    base_url = os.getenv("LLM_BASE_URL", "") if use_llm else ""
    host = urlsplit(base_url).hostname or ""
    started = time.perf_counter()
    run_outputs, scores = _run_drafts(samples, runs, use_llm)
    wall_time = time.perf_counter() - started
    timestamp = datetime.now(timezone.utc).isoformat()
    report = _render_report(timestamp, mode, model, host, samples, run_outputs, scores, wall_time)
    results = {
        "timestamp_utc": timestamp, "mode": mode, "model": model, "provider_host": host,
        "samples": samples, "runs": runs, "scores": scores, "outputs": run_outputs,
        "total_wall_time_s": wall_time,
    }
    try:
        target.write_text(report, encoding="utf-8")
        target.with_name("eval_results.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except OSError as exc:
        print(f"Cannot write evaluation output: {exc}", file=sys.stderr)
        return 1
    print(f"Evaluated {len(samples)} samples over {runs} runs in {mode} mode; report: {target}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Measure reviewer-note drafting against labelled samples.")
    parser.add_argument("--data", default="data")
    parser.add_argument("--output", default="output")
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--out")
    args = parser.parse_args(argv)
    return run_eval(args.data, args.output, args.offline, args.runs, args.out)


if __name__ == "__main__":
    raise SystemExit(main())