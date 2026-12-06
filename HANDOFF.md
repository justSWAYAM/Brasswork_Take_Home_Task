# Work Handoff

## Current State

- Workspace: `Brasswork_Take_Home_Task/` under the supplied task folder.
- The complete project is merged on local `main`; annotated tags `v0.1` and `v1.0` exist.
- Feature branches for loader, rules, textflags/offline, pipeline, LLM drafter, review app, eval, and polish docs are present locally.
- No Git remote is configured, so public PRs, pushes, and remote tags could not be created.
- The supplied PDFs and data were read and profiled. The data files have not been edited.
- Loader, rules, text flags, offline and LLM drafting, pipeline, review app, and evaluation are implemented.
- `make test`: 45 passed. `make verify-data`: passed. `make check-secrets`: passed.
- The v1.0 tag was checked out and passed all 45 tests, secret/data checks, and an offline pipeline run.
- `scripts/setup_and_run.sh` bootstraps the local environment, ensures output files exist, and prints the app URL.
- A local `.venv` is present and ignored. Use `./.venv/bin/python` for commands in this workspace.
- The Gemini credential is in the ignored local `.env`; rotate it because it was pasted into chat. It is not in tracked files or history.
- Full pipeline output exists: 210 lines, 3 rejected, 2 superseded, 205 current, 126 LLM drafts, and 79 offline fallbacks.
- Model evaluation exists: three runs, mean tag F1 84.8%, exact-set match 60.0%, review accuracy 100.0%, and 25 fallbacks.

## Human-Only Steps

- Add a GitHub remote, push branches/tags, and open PRs if the internship workflow still requires hosted PR links.
- Rotate the credential exposed in chat, update the ignored local `.env`, and rerun model output if desired.
- Record the three-minute demo and add its link in `README.md`.
- Fill the human-authored section in `AI_LOG.md`, read `docs/CODE_TOUR.md`, and submit the repository link.