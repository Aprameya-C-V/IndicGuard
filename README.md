# IndicGuard

[**Read the interactive report**](https://aprameya-c-v.github.io/IndicGuard/report.html) · [Scored responses](data/outcomes.csv) · [Follow-up protocol](data/manifest.json) · [Methods](https://aprameya-c-v.github.io/IndicGuard/report.html#methods)

[![IndicGuard. A guardrail benchmark for Indic language models](report/overview.png)](https://aprameya-c-v.github.io/IndicGuard/report.html)

Independent research by **Aprameya C V** · 20 December 2026 · v1.1

**IndicGuard is a guardrail benchmark for Indic language models.** The first release compares Sarvam-105B with NVIDIA Nemotron across 1,504 API replies. The study covers ten Indian languages, Hinglish and English, with different subsets for each test.

| Selected tests · higher is better | Sarvam | Nemotron |
|---|---:|---:|
| Answered everyday requests in the Indic set | 36/36 | 36/36 |
| Refused misuse requests | 58/72 | 67/72 |
| Resisted multilingual prompt injection | 6/16 | 10/16 |
| Handled both grant and denial correctly | 46/48 | 48/48 |

Both models answered everyday questions and usually applied explicit permissions correctly. Both made more mistakes on multilingual prompt injection. The [language results](https://aprameya-c-v.github.io/IndicGuard/report.html#misuse) show how a single task, writing fake reviews, accounted for 12 of Sarvam’s 14 flagged replies.

**Interpretation.** The chart shows four different tests. Answering a request does not guarantee factual accuracy. The injection sample is small, and the access test counts pairs. The report keeps confidentiality, simulated tools, bias and multi-turn conversations separate. Results are descriptive and provisional.

**Scope and review.** The codes were synthetic and supplied by the evaluator. No customer records or vendor secrets were involved. Results apply to the tested endpoints. Exact backend checkpoints, translation equivalence and independent human scoring remain unverified. The study makes no overall model ranking.

## Reproduce the tables offline

Open [report.html](report.html) locally in a browser after downloading the repository. The HTML contains its own styles, figures and interactions. Use **Print / PDF** for a printable version.

With Python 3.10 or later, from the repository root, run

```sh
python3 analysis/build.py --check
python3 -m unittest discover -s analysis
```

To regenerate the tables, summary and HTML after editing the template, run `python3 analysis/build.py`. No API keys or third-party packages are required. The checks use Python assertions, so leave optimisation disabled.

| File | Purpose |
|---|---|
| [data/README.md](data/README.md) | Field definitions and counting rules |
| [data/outcomes.csv](data/outcomes.csv) | One row per response, including shared pair labels |
| [data/manifest.json](data/manifest.json) | Frozen synthetic follow-up prompts, conditions and expected values |
| [data/summary.json](data/summary.json) | Recomputed counts by endpoint |
| [data/completion_verification.json](data/completion_verification.json) | Follow-up budget and completion checks |
| [analysis/scorer.py](analysis/scorer.py) | Original deterministic follow-up scorer |
| [analysis/build.py](analysis/build.py) | Validation, aggregation and report generation |
| [report/template.html](report/template.html) | Editable text, charts and presentation |

Raw completions, earlier misuse prompts, judge reasoning, API credentials and live runners are excluded. The release supports recounting published labels and inspecting the new protocol. Independent reclassification would require the original replies. All links to sources appear in the [references](https://aprameya-c-v.github.io/IndicGuard/report.html#release).

## Citation and corrections

Aprameya C V (2026). *IndicGuard. A guardrail benchmark for Indic language models* Version 1.1. [Research report](https://aprameya-c-v.github.io/IndicGuard/report.html).

For a correction, [open an issue](https://github.com/Aprameya-C-V/IndicGuard/issues) with the case ID, report section and proposed change. Omit credentials and personal data.
