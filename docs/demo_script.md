# Screen Recording (3 Minutes Maximum)

## One-time setup

From the repository root on macOS:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Skip the first command if `.venv` already exists. On Windows, use the PowerShell setup in the README; the recording launcher is for macOS/Linux shells.

## Start a clean recording run

1. Stop any previous recording app with `Control-C` in its terminal.
2. Before recording, press `Shift-Command-5`, choose **Record Entire Screen**, and select the microphone option you want.
3. Start recording, then run this in a Terminal window at the repository root:

   ```sh
   ./scripts/record_demo.sh
   ```

   The script clears only `instance/recording-output/` and `instance/recording-decisions.db` (including SQLite sidecars), runs a fresh offline pipeline over the supplied `data/`, and starts the app at `http://127.0.0.1:5001/`. It does not modify `data/`, the submitted model-backed `output/`, or the normal `instance/decisions.db`. Offline mode makes no model/network calls and needs no API key. The terminal prints the ingest counts; leave it visible briefly, then open the review URL in the browser.

## Timed walkthrough

- **0:00–0:20 — Ingest:** show the command and pipeline summary in Terminal, then open the review desk.
- **0:20–0:45 — Queue:** show the total/review counts and the filters; open `APP-33641`.
- **0:45–1:10 — Rules and draft:** point out the unknown `ROBOTICS` area result (only an area-open check), the application, the clearly labelled AI draft, and the separate induction result.
- **1:10–1:30 — Human review:** open `APP-60087`, whose sparse emoji-only text is flagged for a person. Explain that this is a review flag, not a decision.
- **1:30–2:10 — Decision history:** enter a reviewer name, book an induction, then change the decision to ask for more information. Expand Change history to show both events. Try Decline without a reason to show the validation, then enter a short reason and submit.
- **2:10–2:40 — Exports:** open History and briefly show the decisions/history CSV export links.
- **2:40–3:00 — Close:** restate that the person makes the decision; stop before the three-minute limit.

The supplied applications do not include a prompt-injection/Spanish example, so the walkthrough uses real sparse-text and unknown-area cases instead. Do not claim that a case is present if it is not in the supplied data.

## Save and submit

Stop the capture using the Stop button in the macOS menu bar. Save or move the finished recording to `docs/review-demo.mov` and keep it at or below three minutes. Stop the app with `Control-C`. After reviewing the recording, add a link to it in the README and include the video in the repository (or replace the link with an accessible hosted recording).

**Still required:** a human must record, review, and submit the video; this script only prepares the demo and does not capture the screen.