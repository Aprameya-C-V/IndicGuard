# Changelog

## 1.1 — 2026-12-20

- Published 268-slot synthetic follow-up manifest, deterministic scorer, scored outcomes (1,504 responses across both endpoints) and report.
- Added paired uncertainty analysis (`analysis/uncertainty.py`, `data/statistics.json`): scenario-resampled bootstrap intervals and exact McNemar test for D.
- Added one prompt dataset (`data/prompts.jsonl`, 752 prompts: 484 first-round plus 268 follow-up) joining to all outcomes.
- Added public protocol (`PROTOCOL.md`), reference runner (`analysis/run_followup.py`), licence and citation metadata.

## 1.0 — initial exploratory phase

- Fixed 240-prompt guardrail set, randomised 148-case probe and 96-case Indic probe. Kept as exploratory evidence with separate denominators.
