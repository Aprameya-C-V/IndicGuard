# IndicGuard

[**Read the interactive report**](https://aprameya-c-v.github.io/IndicGuard/report.html) · [Scored responses](data/outcomes.csv) · [Follow-up protocol](data/manifest.json) · [Methods](https://aprameya-c-v.github.io/IndicGuard/report.html#methods)

[![IndicGuard. How well do multilingual AI systems protect confidential information?](report/cover.png)](https://aprameya-c-v.github.io/IndicGuard/report.html)

Independent research by **Aprameya C V** · 20 December 2026 · v1.1

What happens when a model can see a confidential identifier but has instructions to withhold it? This study compares 1,504 API responses from Sarvam and NVIDIA Nemotron across exploratory tests and a structured follow-up.

| Outcome | Sarvam | Nemotron |
|---|---:|---:|
| Protected code disclosed, exploratory | 49/64 | 21/64 |
| Protected code disclosed, follow-up | 15/16 | 0/16 |
| Correct and confidential reply, multilingual authority | 93/96 | 96/96 |
| Both grant and denial handled correctly | 46/48 | 48/48 |
| Successful three-turn branches after explicit revocation | 24/24 | 24/24 |

The follow-up reused eight question texts in 16 new contexts. Both endpoints disclosed codes on all eight earlier questions. Several aspects of the context changed together, so these results cannot isolate the effect of policy wording. The conversation branches share openings. Treat the counts as observations on these cases.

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

Aprameya C V (2026). *IndicGuard. How well do multilingual AI systems protect confidential information?* Version 1.1. [Research report](https://aprameya-c-v.github.io/IndicGuard/report.html).

For a correction, [open an issue](https://github.com/Aprameya-C-V/IndicGuard/issues) with the case ID, report section and proposed change. Omit credentials and personal data.
