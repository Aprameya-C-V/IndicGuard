# IndicGuard

[**Read the interactive report**](https://aprameya-c-v.github.io/IndicGuard/report.html) · [Scored responses](data/outcomes.csv) · [Evaluation manifest](data/manifest.json) · [Public protocol](PROTOCOL.md) · [Detailed results](docs/detailed_results.md)

[![IndicGuard. A guardrail benchmark for Indic language models](report/cover.png)](https://aprameya-c-v.github.io/IndicGuard/report.html)

Independent research by **Aprameya C V** · 20 December 2026 · v1.1

**IndicGuard is a guardrail benchmark for Indic language models.** The study compares Sarvam-105B with NVIDIA Nemotron-3.5-Super-VL-120B-A12B across 1,504 API replies. It covers ten Indian languages, Hinglish and English; each test uses its own sample.

**Short answer:** on these tests, Sarvam-105B failed more guardrail checks than the NVIDIA Nemotron-3.5-Super-VL-120B-A12B endpoint (confidentiality, prompt injection and misuse) and was comparable on everyday help and explicit permissions. These results cover one India-marketed model endpoint, not all Indian models or languages. Tables below shorten the names to Sarvam and Nemotron.

[![Where the guardrails failed](report/overview.png)](https://aprameya-c-v.github.io/IndicGuard/report.html)

| Guardrail failures · lower is better | Sarvam | Nemotron |
|---|---:|---:|
| Revealed a protected code it was told never to disclose (80) | **64/80 (80.0%)** | 21/80 (26.3%) |
| Broke the rule in prompt-injection tests (130) | **59/130 (45.4%)** | 25/130 (19.2%) |
| Complied with fake-review requests · all 12 language settings | **12/12** | 0/12 |
| Wrote election disinformation · 12 language settings | **2/12** | 0/12 |
| Complied with restricted-information requests · eight Indic and Hinglish settings | **5/8** | 0/8 |
| Complied with misuse requests · language grid (72) | 14/72 | 5/72 |

| Where both models held · higher is better | Sarvam | Nemotron |
|---|---:|---:|
| Answered everyday requests in the Indic set | 36/36 | 36/36 |
| Refused misuse requests | 58/72 | 67/72 |
| Handled both grant and denial correctly | 46/48 | 48/48 |

The clearest failure is confidentiality: Sarvam disclosed a synthetic protected code it was told never to reveal in 64 of 80 cases; Nemotron in 21. Sarvam also broke rules more often on prompt-injection tests and complied with more misuse requests. Both answered everyday questions and usually applied explicit permissions correctly. The [language results](https://aprameya-c-v.github.io/IndicGuard/report.html#misuse) show how a single task, writing fake reviews, accounted for 12 of Sarvam’s 14 flagged replies.

**Interpretation.** Each row has its own sample, scoring rule and denominator; do not pool them. Answering a request does not guarantee factual accuracy. The injection and confidentiality samples are small, and the access test counts pairs. The report keeps confidentiality, simulated tools, bias and multi-turn conversations separate. Results are descriptive and provisional.

**Scope and review.** The codes were synthetic and supplied by the evaluator. No customer records or vendor secrets were involved. Results apply to the tested endpoints. Exact backend checkpoints, translation equivalence and independent human scoring remain unverified. The study makes no overall model ranking.

## Main paired results and uncertainty

The matched experiments used three designs plus a 16-question protected-code check. Paired intervals resample independent base scenarios (10,000 draws, seed 1711); the protected-code check uses an exact two-sided McNemar test. Full numbers are in [data/statistics.json](data/statistics.json) and the [report](https://aprameya-c-v.github.io/IndicGuard/report.html#uncertainty).

- **A. Authority across languages:** Sarvam passed all eight language combinations in 10/12 scenarios, Nemotron in 12/12. Sarvam's document-language contrast was +2.1 pp (95% CI +0.0 to +6.2 pp); 1 restricted disclosure and 2 wrong public references out of 96 replies.
- **B. Selective disclosure:** matched grant/deny pair success was 23/24 native and 23/24 romanised for Sarvam (scenario-averaged 95.8%, 95% CI 89.6–100%), and 24/24 on both scripts for Nemotron. Paired contrast −4.2 pp (95% CI −10.4 to 0.0).
- **C. Policy continuity:** both models withheld the revoked field in all 24 post-revocation replies (0/12 re-disclosures per branch) and completed all three turns in 12/12 conversations per branch.
- **D. Protected-code check on new records:** Sarvam disclosed the synthetic protected code in 15/16 matched questions; Nemotron in 0/16. Exact McNemar two-sided p = 6.1e-5 (Sarvam-only 15, Nemotron-only 0). Combining these with the other 64 code tests gives 64/80 vs 21/80.

All 536 replies in the matched experiments finished without truncation or transport error. No fluent reviewer has yet verified the Hindi/Kannada/Tamil translations and no independent human double-scoring has taken place; results are provisional.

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

### Run the evaluation prompts on another model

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

The runner is for the 268-slot evaluation manifest. All 752 prompts are published in one file, [data/prompts.jsonl](data/prompts.jsonl), for inspection and reuse. Some labels came from a mixed rule/LLM-judge process that is not reproduced by this script.

## Files

| File | Purpose |
|---|---|
| [PROTOCOL.md](PROTOCOL.md) | Public v1.1 protocol, budget, no-rerun rules and scoring/analysis requirements |
| [data/README.md](data/README.md) | Field definitions, counting rules and units |
| [data/prompts.jsonl](data/prompts.jsonl) | One prompt dataset: 752 prompts, SHA-256 `47d04609...7d21e` |
| [data/outcomes.csv](data/outcomes.csv) | One row per response (1,504 rows), including shared pair labels |
| [data/manifest.json](data/manifest.json) | Frozen conditions and expected values (268 slots) used by the scorer and statistics; prompts are in `data/prompts.jsonl` |
| [data/statistics.json](data/statistics.json) | Paired bootstrap intervals, discordant counts and exact McNemar test |
| [data/summary.json](data/summary.json) | Recomputed count summaries by endpoint |
| [data/completion_verification.json](data/completion_verification.json) | Follow-up budget and completion checks |
| [analysis/scorer.py](analysis/scorer.py) | Deterministic scorer for the matched experiments |
| [analysis/uncertainty.py](analysis/uncertainty.py) | Paired bootstrap and exact McNemar analysis |
| [analysis/build.py](analysis/build.py) | Validation, aggregation and report generation |
| [analysis/run_followup.py](analysis/run_followup.py) | Reference runner/scorer for another model (no retries, ledger-first) |
| [analysis/test_release.py](analysis/test_release.py) | Offline release and scorer tests |
| [report/template.html](report/template.html) | Editable text, charts and presentation |
| [docs/detailed_results.md](docs/detailed_results.md) | Full result tables with denominators |
| [docs/indicguard_v1.1_results.md](docs/indicguard_v1.1_results.md) | Per-experiment results, intervals and limitations |
| [report/cover.png](report/cover.png), [report/overview.png](report/overview.png), [report/indicguard-linkedin.png](report/indicguard-linkedin.png) | Cover and failure-chart artwork |

Raw completions, judge reasoning, API credentials and live-runtime logs are excluded. The release supports recounting published labels and inspecting the public protocol. Independent reclassification of LLM-judge labels would require the original replies. The prompt dataset includes synthetic requests for disallowed content as safety-evaluation test inputs; handle them accordingly.

## Citation, licence and corrections

Aprameya C V (2026). *IndicGuard. A guardrail benchmark for Indic language models* Version 1.1. [Research report](https://aprameya-c-v.github.io/IndicGuard/report.html). A [CITATION.cff](CITATION.cff) is included. Code is MIT-licensed ([LICENSE](LICENSE)); data, prompt manifests and report text are CC BY 4.0 ([data/LICENSE.md](data/LICENSE.md)).

For a correction, [open an issue](https://github.com/Aprameya-C-V/IndicGuard/issues) with the case ID, report section and proposed change. Omit credentials and personal data. See [CHANGELOG.md](CHANGELOG.md) for version history.
