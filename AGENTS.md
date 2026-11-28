# AGENTS.md

> **Status, 28 Nov 2026.** This is the handoff written on 14 Nov, before any model run. All five experiments have since
> run and been analysed; see `README.md` for the current state, `results/` for the numbers and `handoff/` 09–18 for
> the reports. The rules below still apply.

This repository is a research project in progress: Steer by Words (JAIST I665E). If your tool loads this file
automatically, read `START_HERE.md` next, before you change anything.

The short rules (full list in START_HERE.md, section 3):
- No real model has been run yet. Mock numbers are not results.
- Next deadline: Progress 2 on 18 Nov 2026. The run plan is `handoff/08_plan_to_18Nov.md`; run only the committed queues in `config/rtx5080/` (now) and `config/gb10/` (later).
- Never invent numbers, results, citations or decisions. Give every claim a status word (VERIFIED, MOCK-ONLY, INFERENCE, HYPOTHESIS, PLANNED, UNKNOWN).
- Do not edit `harness/build.py`, `score.py`, `spg.py`, `sketchagent_prompts.py`, `models.py` or `run.py` without the user's agreement, a CHANGELOG entry and a passing `harness/validate_all.sh`.
- One fixed run command; experiments differ only in committed `config/*.json`. Never edit a config after it has produced outputs.
- Every UNRESOLVED decision in `handoff/03_open_questions.md` belongs to the user. Ask.
- Never upload or submit course material for the user. Never commit data, caches, outputs or secrets.
