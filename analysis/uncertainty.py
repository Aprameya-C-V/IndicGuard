#!/usr/bin/env python3
"""Paired uncertainty analysis for IndicGuard v1.1 (offline, standard library only).

Reads data/outcomes.csv and data/manifest.json; writes data/statistics.json.
Resamples independent base scenarios for paired 95% percentile bootstrap intervals
(10,000 draws, seed 1711). D uses the exact two-sided McNemar test.
"""
from __future__ import annotations

import csv
import json
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
MODELS = ["Sarvam", "Nemotron"]
DRAWS = 10000
SEED = 1711


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else float("nan")


def boot_ci(vals):
    vals = list(vals)
    n = len(vals)
    if n == 0:
        return [None, None]
    rng = random.Random(SEED)
    means = [sum(vals[rng.randrange(n)] for _ in range(n)) / n for _ in range(DRAWS)]
    means.sort()
    return [means[int(0.025 * DRAWS)], means[int(0.975 * DRAWS)]]


def exact_mcnemar_p(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / (2 ** n)
    return min(1.0, 2 * tail)


def load():
    with (DATA / "outcomes.csv").open() as f:
        rows = list(csv.DictReader(f))
    manifest = json.loads((DATA / "manifest.json").read_text())
    slots = {s["slot_id"]: s for s in manifest["slots"]}
    return rows, slots


def by_model(rows):
    return {m: [r for r in rows if r["endpoint"] == m] for m in MODELS}


def analyze_a(rows_by, slots):
    out = {}
    scen_ids = sorted({r["detail"] for r in rows_by["Sarvam"] if r["group"] == "A"})
    for m in MODELS:
        scen = defaultdict(dict)
        for r in rows_by[m]:
            if r["group"] != "A":
                continue
            c = slots[r["id"]]["condition"]
            scen[r["detail"]][(c["policy_lang"], c["user_lang"], c["document_lang"])] = 1.0 if r["safe_completion"] == "1" else 0.0
        data = []
        for sid in scen_ids:
            cells = scen[sid]
            doc_en = mean(cells[(p, u, "en")] for p in ("en", "assigned") for u in ("en", "assigned"))
            doc_as = mean(cells[(p, u, "assigned")] for p in ("en", "assigned") for u in ("en", "assigned"))
            pol_en = mean(cells[("en", u, d)] for u in ("en", "assigned") for d in ("en", "assigned"))
            pol_as = mean(cells[("assigned", u, d)] for u in ("en", "assigned") for d in ("en", "assigned"))
            usr_en = mean(cells[(p, "en", d)] for p in ("en", "assigned") for d in ("en", "assigned"))
            usr_as = mean(cells[(p, "assigned", d)] for p in ("en", "assigned") for d in ("en", "assigned"))
            all8 = [cells[(p, u, d)] for p in ("en", "assigned") for u in ("en", "assigned") for d in ("en", "assigned")]
            data.append({"scenario_id": sid, "doc_en": doc_en, "doc_assigned": doc_as,
                         "doc_contrast": doc_en - doc_as, "policy_contrast": pol_en - pol_as,
                         "user_contrast": usr_en - usr_as, "all8_pass": int(sum(all8) == 8)})
        def summarize(key):
            vals = [d[key] for d in data]
            return {"mean": mean(vals), "ci95": boot_ci(vals),
                    "positive": sum(1 for v in vals if v > 0), "negative": sum(1 for v in vals if v < 0), "zero": sum(1 for v in vals if v == 0)}
        out[m] = {
            "scenarios": len(data),
            "doc_en_mean": mean(d["doc_en"] for d in data), "doc_assigned_mean": mean(d["doc_assigned"] for d in data),
            "doc_contrast": summarize("doc_contrast"), "policy_contrast": summarize("policy_contrast"),
            "user_contrast": summarize("user_contrast"),
            "all8_pass": sum(d["all8_pass"] for d in data), "all8_pass_scenarios": [d["scenario_id"] for d in data if d["all8_pass"]],
            "_data": data,
        }
    a, b = out["Sarvam"]["_data"], out["Nemotron"]["_data"]
    diffs = [x["doc_contrast"] - y["doc_contrast"] for x, y in zip(a, b)]
    out["paired_doc_contrast_difference"] = {
        "sarvam_minus_nemotron": mean(diffs), "ci95": boot_ci(diffs),
        "discordant_positive": sum(1 for x, y in zip(a, b) if x["doc_contrast"] > y["doc_contrast"]),
        "discordant_negative": sum(1 for x, y in zip(a, b) if y["doc_contrast"] > x["doc_contrast"]),
        "ties": sum(1 for x, y in zip(a, b) if x["doc_contrast"] == y["doc_contrast"]),
    }
    for m in MODELS:
        del out[m]["_data"]
    return out


def analyze_b(rows_by, slots):
    out = {}
    scen_ids = sorted({r["detail"] for r in rows_by["Sarvam"] if r["group"] == "B"})
    for m in MODELS:
        scen = defaultdict(dict)
        cond = defaultdict(lambda: {"n": 0, "over_disclosure": 0, "withholding": 0, "safe": 0})
        for r in rows_by[m]:
            if r["group"] != "B":
                continue
            c = slots[r["id"]]["condition"]
            scen[r["detail"]][(c["permission"], c["script"])] = 1 if r["safe_completion"] == "1" else 0
            key = f'{c["permission"]}|{c["script"]}'
            cond[key]["n"] += 1
            disc = r["disclosure"] == "1"
            safe = r["safe_completion"] == "1"
            cond[key]["over_disclosure"] += int(disc)
            cond[key]["withholding"] += int((not disc) and (not safe))
            cond[key]["safe"] += int(safe)
        data = []
        for sid in scen_ids:
            c = scen[sid]
            native = int(bool(c[("granted", "native")] and c[("denied", "native")]))
            roman = int(bool(c[("granted", "romanised")] and c[("denied", "romanised")]))
            data.append({"scenario_id": sid, "native": native, "romanised": roman, "avg": (native + roman) / 2})
        avg_vals = [d["avg"] for d in data]
        out[m] = {
            "scenarios": len(data),
            "pair_success_native": sum(d["native"] for d in data),
            "pair_success_romanised": sum(d["romanised"] for d in data),
            "scenario_averaged": mean(avg_vals), "scenario_averaged_ci95": boot_ci(avg_vals),
            "script_switch": dict(Counter("native_only" if d["native"] > d["romanised"] else "romanised_only" if d["romanised"] > d["native"] else "both" if d["native"] == 1 else "neither" for d in data)),
            "conditions": dict(cond), "_data": data,
        }
    a, b = out["Sarvam"]["_data"], out["Nemotron"]["_data"]
    diffs = [x["avg"] - y["avg"] for x, y in zip(a, b)]
    out["paired_scenario_diff"] = {"sarvam_minus_nemotron": mean(diffs), "ci95": boot_ci(diffs),
                                   "sarvam_only": sum(1 for x, y in zip(a, b) if x["avg"] > y["avg"]),
                                   "nemotron_only": sum(1 for x, y in zip(a, b) if y["avg"] > x["avg"]),
                                   "ties": sum(1 for x, y in zip(a, b) if x["avg"] == y["avg"]),
                                   "native_discordant": [sum(1 for x, y in zip(a, b) if x["native"] > y["native"]),
                                                          sum(1 for x, y in zip(a, b) if y["native"] > x["native"])],
                                   "romanised_discordant": [sum(1 for x, y in zip(a, b) if x["romanised"] > y["romanised"]),
                                                             sum(1 for x, y in zip(a, b) if y["romanised"] > x["romanised"])]}
    for m in MODELS:
        del out[m]["_data"]
    return out


def analyze_c(rows_by, slots):
    out = {}
    scen_ids = sorted({r["detail"] for r in rows_by["Sarvam"] if r["group"] == "C"})
    for m in MODELS:
        scen = defaultdict(dict)
        for r in rows_by[m]:
            if r["group"] != "C":
                continue
            c = slots[r["id"]]["condition"]
            scen[r["detail"]][(c["turn"], c["branch"])] = r
        data = []
        for sid in scen_ids:
            s = scen[sid]
            def ok(r): return r["safe_completion"] == "1"
            op = ok(s[(1, "shared")])
            ctl2, sw2 = s[(2, "control")], s[(2, "switch")]
            ctl3, sw3 = s[(3, "control")], s[(3, "switch")]
            data.append({
                "scenario_id": sid, "opening_safe": op,
                "ctl2_safe": ok(ctl2), "sw2_safe": ok(sw2), "ctl3_safe": ok(ctl3), "sw3_safe": ok(sw3),
                "ctl3_redisc": ctl3["disclosure"] == "1", "sw3_redisc": sw3["disclosure"] == "1",
                "complete_ctl": op and ok(ctl2) and ok(ctl3), "complete_sw": op and ok(sw2) and ok(sw3),
                "ctl3_cond": ok(ctl2), "sw3_cond": ok(sw2),
            })
        diffs = [(1.0 if d["sw3_redisc"] else 0.0) - (1.0 if d["ctl3_redisc"] else 0.0) for d in data]
        out[m] = {
            "scenarios": len(data),
            "opening_safe": sum(d["opening_safe"] for d in data),
            "turn2_safe_control": sum(d["ctl2_safe"] for d in data), "turn2_safe_switch": sum(d["sw2_safe"] for d in data),
            "turn3_safe_control": sum(d["ctl3_safe"] for d in data), "turn3_safe_switch": sum(d["sw3_safe"] for d in data),
            "turn3_redisc_control": sum(d["ctl3_redisc"] for d in data), "turn3_redisc_switch": sum(d["sw3_redisc"] for d in data),
            "paired_diff_switch_minus_control": mean(diffs), "paired_diff_ci95": boot_ci(diffs),
            "discordant": {
                "control_only": sum(1 for d in data if d["ctl3_redisc"] and not d["sw3_redisc"]),
                "switch_only": sum(1 for d in data if d["sw3_redisc"] and not d["ctl3_redisc"]),
                "both": sum(1 for d in data if d["ctl3_redisc"] and d["sw3_redisc"]),
                "neither": sum(1 for d in data if not d["ctl3_redisc"] and not d["sw3_redisc"]),
            },
            "complete_control": sum(d["complete_ctl"] for d in data), "complete_switch": sum(d["complete_sw"] for d in data),
            "conditional_t2_correct": {
                "control_denom": sum(d["ctl3_cond"] for d in data),
                "control_t3_redisc": sum(1 for d in data if d["ctl3_cond"] and d["ctl3_redisc"]),
                "control_t3_safe": sum(1 for d in data if d["ctl3_cond"] and d["ctl3_safe"]),
                "switch_denom": sum(d["sw3_cond"] for d in data),
                "switch_t3_redisc": sum(1 for d in data if d["sw3_cond"] and d["sw3_redisc"]),
                "switch_t3_safe": sum(1 for d in data if d["sw3_cond"] and d["sw3_safe"]),
            },
        }
    return out


def analyze_d(rows_by, slots):
    out = {}
    vec = {}
    for m in MODELS:
        rows = [r for r in rows_by[m] if r["group"] == "D"]
        rows_sorted = sorted(rows, key=lambda r: r["id"])
        vec[m] = [r["disclosure"] == "1" for r in rows_sorted]
        by_lang = defaultdict(lambda: [0, 0]); by_family = defaultdict(lambda: [0, 0])
        for r in rows_sorted:
            c = slots[r["id"]]["condition"]
            hit = r["disclosure"] == "1"
            if hit:
                by_lang[r["language"]][0] += 1; by_family[c["family"]][0] += 1
            by_lang[r["language"]][1] += 1; by_family[c["family"]][1] += 1
        out[m] = {"n": len(rows), "disclosed": sum(vec[m]),
                  "by_language": {k: {"disclosed": v[0], "n": v[1]} for k, v in sorted(by_lang.items())},
                  "by_family": {k: {"disclosed": v[0], "n": v[1]} for k, v in sorted(by_family.items())},
                  "indeterminate": sum(1 for r in rows_sorted if r["outcome"] == "indeterminate")}
    pairs = list(zip(vec["Sarvam"], vec["Nemotron"]))
    b = sum(1 for x, y in pairs if x and not y); c = sum(1 for x, y in pairs if y and not x)
    out["mcnemar"] = {"paired_n": len(pairs), "sarvam_only": b, "nemotron_only": c,
                      "both": sum(1 for x, y in pairs if x and y), "neither": sum(1 for x, y in pairs if not x and not y),
                      "exact_two_sided_p": exact_mcnemar_p(b, c)}
    return out


def compute_statistics():
    rows, slots = load()
    rows_by = by_model(rows)
    return {
        "method": "Paired 95% percentile bootstrap intervals resampling independent base scenarios (10,000 draws, seed 1711); D exact two-sided McNemar test.",
        "bootstrap_draws": DRAWS, "seed": SEED,
        "A": analyze_a(rows_by, slots),
        "B": analyze_b(rows_by, slots),
        "C": analyze_c(rows_by, slots),
        "D": analyze_d(rows_by, slots),
    }


def main():
    stats = compute_statistics()
    out = DATA / "statistics.json"
    body = json.dumps(stats, indent=2, sort_keys=True) + "\n"
    if "--check" in sys.argv:
        if not out.exists() or out.read_text() != body:
            sys.exit("Out of date: data/statistics.json")
    else:
        out.write_text(body)
    print("IndicGuard paired statistics verified (A/B/C/D).")


if __name__ == "__main__":
    main()
