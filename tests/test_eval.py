import json

from src.eval import run_eval


def test_offline_eval_writes_markdown_and_raw_results(tmp_path, monkeypatch):
    data = tmp_path / "data"
    data.mkdir()
    samples = [
        {"sample_id": "S1", "experience": "I write Python scripts.", "project_idea": "", "expected_tags": ["software"], "expected_needs_review": False},
        {"sample_id": "S2", "experience": "", "project_idea": "", "expected_tags": [], "expected_needs_review": True},
    ]
    (data / "labelled_sample.jsonl").write_text("\n".join(json.dumps(row) for row in samples) + "\n", encoding="utf-8")
    output = tmp_path / "out"
    output.mkdir()
    target = output / "eval.md"
    monkeypatch.delenv("LLM_BASE_URL", raising=False)
    monkeypatch.delenv("LLM_MODEL", raising=False)
    monkeypatch.delenv("LLM_API_KEY", raising=False)

    assert run_eval(data, output, offline=True, runs=2, out_path=target) == 0

    report = target.read_text(encoding="utf-8")
    results = json.loads((output / "eval_results.json").read_text(encoding="utf-8"))
    assert "Mode: offline" in report
    assert "Samples: 2" in report
    assert "Exact-set match" in report
    assert "Stability across runs" in report
    assert results["runs"] == 2
    assert len(results["outputs"]) == 2
    assert all(item["draft"]["drafted_by"] == "offline" for item in results["outputs"][0])