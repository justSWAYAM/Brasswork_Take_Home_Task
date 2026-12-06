# Work Handoff

## Current State

- Workspace: `Brasswork_Take_Home_Task/` under the supplied task folder.
- Git is initialized on local `main`; no GitHub remote URL is available in this workspace.
- The supplied PDFs and data were read and profiled. The data files have not been edited.
- Loader, rules, text flags, offline and LLM drafting, pipeline, review app, and evaluation are implemented.
- The complete suite passed 40 tests before the second-dataset test was added; focused app/eval tests now pass after refactoring.
- A local `.venv` is present and ignored. Use `./.venv/bin/python` for commands in this workspace.
- The provided Gemini credential is in the ignored local `.env`; rotate it because it was pasted into chat. It is not in tracked files.
- Full pipeline output exists: 210 lines, 3 rejected, 2 superseded, 205 current, 139 LLM drafts, and 66 offline fallbacks.
- Model evaluation exists: three runs, mean tag F1 84.8%, exact-set match 60.0%, review accuracy 100.0%, and 25 fallbacks.

## Resume Steps

1. Read this file and `plan.md` at the workspace parent before editing.
2. Check `git status --short --branch` before making changes; retain any user work.
3. Finish the remaining modules and focused tests, then run `make test`, `make check-secrets`, and `make verify-data`.
4. Update this file after each completed phase with tests, branch/PR status, and blockers.
5. Do not write a real credential into tracked files or commit offline output as `output/`.
6. Git branches/PRs/tags need a remote and GitHub authentication; preserve local progress if unavailable and state what remains.

## Next Work

- Run all tests, secret/data checks, and the CI command locally.
- Verify ignored `.env`, check all generated output schemas/evidence, and keep `output/` only if those checks pass.
- Make local phase branches/commits/merges/tags after `make test` and `make check-secrets`. A remote and GitHub authentication are not available here, so pushes and PRs remain blocked.
- Start the review app for a final smoke check; update the human-only recording and AI_LOG placeholders only when the human supplies those details.