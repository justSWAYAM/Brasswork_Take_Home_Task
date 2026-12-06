# Brasswork Review Desk

This repository processes makerspace applications, checks written rules in code, and drafts a short note for a staff reviewer. The draft is not a decision. A staff member reads the original application and records their own decision in the local review app.

## Requirements

Python 3.10 or newer. The review app uses Flask. Model requests use an OpenAI-compatible chat completions endpoint. Offline runs need no key or network access.

## Setup

For a one-command setup and launch on macOS or Linux, run:

```sh
./scripts/setup_and_run.sh
```

On the first run, the script creates `.venv`, installs requirements, creates a blank `.env` only if one is missing, and starts the review app. If the selected output folder is missing pipeline files, it generates them offline first. The terminal prints the review URL. After setup, `make run` or `./scripts/setup_and_run.sh` starts the app again. Set `BRASSWORK_OUTPUT=output_offline` to use another output folder, or `BRASSWORK_PORT=5001` to choose another port.

macOS, Linux, and other Unix shells:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Windows PowerShell:

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Put model settings in `.env`, which is ignored by Git. Never commit it. The tracked `.env.example` contains variable names only.

```dotenv
LLM_BASE_URL=
LLM_MODEL=
LLM_API_KEY=
LLM_TIMEOUT=60
LLM_CONCURRENCY=4
```

Gemini's documented OpenAI-compatible endpoint is `https://generativelanguage.googleapis.com/v1beta/openai/`. The current stable model name used in the example is `gemini-3.5-flash-lite`, verified in the [Gemini model list](https://aistudio.google.com/docs/models) and [OpenAI compatibility guide](https://aistudio.google.com/docs/openai). Check the provider's model catalog before choosing a model. Other compatible base URLs include Groq at `https://api.groq.com/openai/v1`, OpenRouter at `https://openrouter.ai/api/v1`, and Ollama at `http://localhost:11434/v1`. Use a chat model supported by that endpoint. Ollama accepts any non-empty key value.

## Data

The original files are in `data/`. The data and supplied PDFs are not edited. Their hashes are recorded in `data/SHA256SUMS` and checked by a test. `Problem_Statement.pdf` is at the repository root.

## Run

Offline pipeline, with no model or network:

```sh
python -m src.pipeline --input data --output output_offline --offline
```

The same command in PowerShell is `python -m src.pipeline --input data --output output_offline --offline`. The `make offline` target runs it into the ignored `output_offline/` folder.

Model-backed pipeline:

```sh
python -m src.pipeline --input data --output output
```

In Windows PowerShell, use the same command after activating `.venv`. The command falls back to offline drafting if required model settings are missing or a call fails. `--limit N` sends only the first N applications to the model and drafts the rest offline.

Start the review app after the pipeline has written its files:

```sh
python -m src.app --output output --port 5000
```

Open `http://127.0.0.1:5000`. Staff decisions and history are stored separately in `instance/decisions.db`; set `BRASSWORK_DB` to use another database path.

PowerShell uses the same command after activating `.venv`.

Run the evaluation:

```sh
python -m src.eval --data data --output output --runs 3
```

PowerShell uses the same command after activating `.venv`. Use `--offline` to measure the deterministic keyword drafter, or `--out output/eval_offline.md` to keep a local result separate from the final report. The evaluation writes a matching `eval_results.json` beside its Markdown report.

## Outputs

| File | Contents |
|---|---|
| `rejected.csv` | Lines that failed required-field or JSON validation |
| `superseded.csv` | Earlier applications replaced by a later submission |
| `rule_checks.csv` | Per-area code-computed rule results |
| `drafts.jsonl` | One labelled draft per current application |
| `applications_current.jsonl` | Raw records processed by the pipeline |
| `areas.json` | Area configuration used for this run |
| `pipeline_report.md` | Generated pipeline counts, rules, latency, and fallback reasons |
| `eval.md` | Generated drafting agreement, stability, latency, and fallback report |
| `eval_results.json` | Raw per-run evaluation output |
| `decisions.csv` | Downloaded staff decisions from the review app |
| `history.csv` | Downloaded decision change history |

## Tests and checks

```sh
make test
make check-secrets
make verify-data
```

On Windows, run `python -m pytest -q`, `sh scripts/check_secrets.sh` from a POSIX shell, and `python -m pytest -q tests/test_data_untouched.py`.

## Model used in the committed output

Gemini 3.5 Flash-Lite (`gemini-3.5-flash-lite`) through Google's Gemini API. The committed pipeline report contains 126 LLM drafts and 79 offline fallbacks. The generated evaluation reports mean tag precision 79.7%, recall 90.5%, F1 84.8%, exact-set match 60.0%, and needs-review accuracy 100.0%. The evaluation also records rate-limit fallbacks and notes that only four labelled samples were positive for `needs_review`.

## Bonus: local model

Not done. No local model, quantisation, hardware, runtime, or speed comparison has been measured.

## Screen recording

The submission recording is still pending. Follow [docs/demo_script.md](docs/demo_script.md) for the timed walkthrough and use `./scripts/record_demo.sh` to reset isolated demo state, ingest the supplied input offline, and start the review app for capture. The script does not alter the model-backed `output/` deliverables or supplied data. After recording and reviewing a video of at most three minutes, save it as `docs/review-demo.mov` and link it here, or add an accessible recording link.