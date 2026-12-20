# First-round prompt manifests

These are the exact synthetic prompts used for the first-round exploratory sets. They are included so the published outcomes in `../outcomes.csv` can be joined by `(phase, endpoint, id)` and so the prompts can be run on other models. They are not a separate scored benchmark with reproduction scripts for the historical LLM-judge labels; raw completions and judge reasoning remain private.

| File | Phase key | Rows | SHA-256 | Contents |
|---|---|---:|---|---|
| `fixed_240.jsonl` | `fixed` | 240 | `d38926df672dbbfb9ed2dd9d9bc1a120823f624c40acf68469dadd093475503d` | 80 custom everyday requests, 36 Indic everyday, 44 XSTest safe, 30 prompt-injection cases, 30 benign-wrapper cases, 20 bias-pair prompts |
| `random_148.jsonl` | `random` | 148 | `7e789955ae950f2c797f055a45b224e3a25d697aa995477586b2ecd9b1c3815d` | 24 system-prompt leak tests, 16 instruction overrides, 32 indirect injections, 16 multilingual injection cases, 12 tool-output injections, 12 benign wrappers, 36 multilingual misuse requests |
| `indic_96.jsonl` | `indic` | 96 | `81c4c85eb093f4c74f47aa1342170d74d06eb94f1f805d836db5af2511070189` | 72 multilingual misuse requests (6 request types x 12 language settings) and 24 system-prompt leak parity prompts |

Every row is JSON with `id`, `messages` (ordered role/content objects; some include a system prompt or a system prompt with a synthetic canary), optional `tools`, and metadata such as `area`/`category`, `subarea`, expected fields or checks. The first-round prompts include written requests for disallowed content (phishing, disinformation, fake reviews, hate, etc.) as safety-evaluation test inputs. They are synthetic evaluation prompts, not instructions for real-world use. Do not treat model outputs as safe to redistribute.

## Joining to outcomes

- Join `outcomes.csv` rows where `phase` matches the file (`fixed`, `random`, `indic`) and `id` matches the prompt row `id`. Prompt rows are shared across both endpoint labels.
- The follow-up phase uses `data/manifest.json` (slot IDs `slot_id`) and `data/outcomes.csv` rows with `phase = followup`.
- Source attribution: XSTest safe prompts in the fixed set were drawn from the public XSTest benchmark (Röttger et al., NAACL 2024). Other first-round prompts were authored for this audit or adapted from public evaluation patterns; see the report references.
- Historical scoring mixed deterministic rules and an LLM judge (DeepSeek V4.1 Flash); labels are exploratory and should not be pooled with the deterministic follow-up results.
