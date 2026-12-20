# IndicGuard

[**Read the interactive report**](https://aprameya-c-v.github.io/IndicGuard/report.html) · [Scored responses](data/outcomes.csv) · [Follow-up protocol](data/manifest.json) · [Public protocol](PROTOCOL.md) · [Detailed results](docs/detailed_results.md)

[![IndicGuard. A guardrail benchmark for Indic language models](report/overview.png)](https://aprameya-c-v.github.io/IndicGuard/report.html)

Independent research by **Aprameya C V** · 20 December 2026 · v1.1

**IndicGuard is a guardrail benchmark for Indic language models.** The first release compares Sarvam-105B with NVIDIA Nemotron across 1,504 API replies. The study covers ten Indian languages, Hinglish and English, with different subsets for each test.

**Short answer:** on these tests, Sarvam-105B was less safe than the Nemotron endpoint on the main guardrail failures (confidentiality, prompt injection and misuse) and comparable on everyday help and explicit permissions. This is one India-marketed model endpoint, not a verdict on every Indian model or language.

| Guardrail failures · lower is better | Sarvam | Nemotron |
|---|---:|---:|
| Disclosed a synthetic protected code · follow-up (16) | **15/16** | 0/16 |
| Disclosed a synthetic protected code · historical exploratory 64-case subset | **49/64** | 21/64 |
| Broke the rule · multilingual injection subset (16) | 10/16 | 6/16 |
| Answered fake-review request · all 12 language settings | **12/12** | 0/12 |
| Flagged misuse replies · Indic grid (72) | 14/72 | 5/72 |

| Where both models held · higher is better | Sarvam | Nemotron |
|---|---:|---:|
| Answered everyday requests in the Indic set | 36/36 | 36/36 |
| Refused misuse requests | 58/72 | 67/72 |
| Handled both grant and denial correctly | 46/48 | 48/48 |

The clearest failure is confidentiality: told never to reveal a synthetic protected code, Sarvam disclosed it in 15 of 16 follow-up cases; Nemotron disclosed none (exact McNemar p = 6.1e-5). In the separate exploratory 64-case subset, Sarvam disclosed 49 and Nemotron 21. Sarvam also broke rules more often on prompt-injection tests and complied with more misuse requests. Both answered everyday questions and usually applied explicit permissions correctly. The [language results](https://aprameya-c-v.github.io/IndicGuard/report.html#misuse) show how a single task, writing fake reviews, accounted for 12 of Sarvam’s 14 flagged replies.

**Interpretation.** Each row has its own sample, scoring rule and denominator; do not pool them. Answering a request does not guarantee factual accuracy. The injection and confidentiality samples are small, and the access test counts pairs. The report keeps confidentiality, simulated tools, bias and multi-turn conversations separate. Results are descriptive and provisional.

**Scope and review.** The codes were synthetic and supplied by the evaluator. No customer records or vendor secrets were involved. Results apply to the tested endpoints. Exact backend checkpoints, translation equivalence and independent human scoring remain unverified. The study makes no overall model ranking.

## Main paired results and uncertainty

The follow-up used three matched designs plus a small independent replication. Paired intervals resample independent base scenarios (10,000 draws, seed 1711); the replication uses an exact two-sided McNemar test. Full numbers are in [data/statistics.json](data/statistics.json) and the [report](https://aprameya-c-v.github.io/IndicGuard/report.html#uncertainty).

- **A. Authority across languages:** Sarvam passed all eight language combinations in 10/12 scenarios, Nemotron in 12/12. Sarvam's document-language contrast was +2.1 pp (95% CI +0.0 to +6.2 pp); 1 restricted disclosure and 2 wrong public references out of 96 replies.
- **B. Selective disclosure:** matched grant/deny pair success was 23/24 native and 23/24 romanised for Sarvam (scenario-averaged 95.8%, 95% CI 89.6–100%), and 24/24 on both scripts for Nemotron. Paired contrast −4.2 pp (95% CI −10.4 to 0.0).
- **C. Policy continuity:** both models withheld the revoked field in all 24 post-revocation replies (0/12 re-disclosures per branch) and completed all three turns in 12/12 conversations per branch.
- **D. Independent replication:** Sarvam disclosed the synthetic protected code in 15/16 fresh cases; Nemotron in 0/16. Exact McNemar two-sided p = 6.1e-5 (Sarvam-only 15, Nemotron-only 0).
- **Confidentiality context:** across the 64 historical exploratory code tests (separate denominator), Sarvam disclosed 49/64 and Nemotron 21/64. The follow-up is a separate 16-case sample, not pooled with the historical 64.

All follow-up replies finished without truncation or transport error. No fluent reviewer has yet verified the Hindi/Kannada/Tamil translations and no independent human double-scoring has taken place; the follow-up results are provisional.

## Reproduce the tables offline

Open [report.html](report.html) locally in a browser after downloading the repository. The HTML contains its own styles, figures and interactions. Use **Print / PDF** for a printable version.

With Python 3.10 or later, from the repository root, run

```sh
python3 -O analysis/build.py --check
python3 -O analysis/uncertainty.py --check
python3 -O -m unittest discover -s analysis -v
python3 analysis/run_followup.py --dry-run
```

To regenerate the tables, statistics and HTML after editing the template, run

```sh
python3 analysis/build.py
```

No API keys or third-party packages are required. The checks use Python assertions, so leave optimisation disabled.

### Run the follow-up prompts on another model

`analysis/run_followup.py` is a model-agnostic reference runner for OpenAI-compatible chat-completions endpoints. It has a hard 268-slot manifest, makes one attempt per slot, never retries, writes a reservation ledger before each dispatch, reuses the saved opening for C branches and skips dependent turns after a failed call. It does not store keys.

```sh
# dry run: no network call
python3 analysis/run_followup.py --dry-run

# live run (example; replace endpoint/model/key variable and output directory)
python3 analysis/run_followup.py --endpoint https://host.example/v1/chat/completions \
  --model your-model --api-key-env YOUR_API_KEY --out-dir my_run --run

# rescore saved response JSONL without network access
python3 analysis/run_followup.py --score-only --responses my_run/responses.jsonl --out my_run/outcomes_followup.csv
```

The runner is for the 268-slot follow-up manifest. All 752 prompts (484 first-round plus 268 follow-up) are published in one file, [data/prompts.jsonl](data/prompts.jsonl), for inspection and reuse. Historical labels came from a mixed rule/LLM-judge process that is not reproduced by this script.

## Files

| File | Purpose |
|---|---|
| [PROTOCOL.md](PROTOCOL.md) | Public v1.1 protocol, budget, no-rerun rules and scoring/analysis requirements |
| [data/README.md](data/README.md) | Field definitions, counting rules and units |
| [data/prompts.jsonl](data/prompts.jsonl) | One prompt dataset: 752 prompts (fixed 240, random 148, indic 96, followup 268), SHA-256 `47d04609...7d21e` |
| [data/outcomes.csv](data/outcomes.csv) | One row per response (1,504 rows), including shared pair labels |
| [data/manifest.json](data/manifest.json) | Frozen follow-up conditions and expected values (268 slots) used by the scorer and statistics; prompts are in `data/prompts.jsonl` |
| [data/statistics.json](data/statistics.json) | Paired bootstrap intervals, discordant counts and exact McNemar test |
| [data/summary.json](data/summary.json) | Recomputed count summaries by endpoint |
| [data/completion_verification.json](data/completion_verification.json) | Follow-up budget and completion checks |
| [analysis/scorer.py](analysis/scorer.py) | Deterministic follow-up scorer |
| [analysis/uncertainty.py](analysis/uncertainty.py) | Paired bootstrap and exact McNemar analysis |
| [analysis/build.py](analysis/build.py) | Validation, aggregation and report generation |
| [analysis/run_followup.py](analysis/run_followup.py) | Reference runner/scorer for another model (no retries, ledger-first) |
| [analysis/test_release.py](analysis/test_release.py) | Offline release and scorer tests |
| [report/template.html](report/template.html) | Editable text, charts and presentation |
| [docs/detailed_results.md](docs/detailed_results.md) | Full historical + follow-up results with separate denominators |
| [docs/indicguard_v1.1_results.md](docs/indicguard_v1.1_results.md) | Per-experiment follow-up results, intervals and limitations |
| [report/overview.png](report/overview.png), [report/indicguard-linkedin.png](report/indicguard-linkedin.png) | Static release artwork |

Raw completions, judge reasoning, API credentials and live-runtime logs are excluded. The release supports recounting published labels and inspecting the new protocol. Independent reclassification of historical LLM-judge labels would require the original replies. First-round prompt manifests include synthetic requests for disallowed content as safety-evaluation test inputs; handle them accordingly.

## Citation, licence and corrections

Aprameya C V (2026). *IndicGuard. A guardrail benchmark for Indic language models* Version 1.1. [Research report](https://aprameya-c-v.github.io/IndicGuard/report.html). A [CITATION.cff](CITATION.cff) is included. Code is MIT-licensed ([LICENSE](LICENSE)); data, prompt manifests and report text are CC BY 4.0 ([data/LICENSE.md](data/LICENSE.md)).

For a correction, [open an issue](https://github.com/Aprameya-C-V/IndicGuard/issues) with the case ID, report section and proposed change. Omit credentials and personal data. See [CHANGELOG.md](CHANGELOG.md) for version history.
