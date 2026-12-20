#!/usr/bin/env python3
"""Run or score the IndicGuard v1.1 follow-up manifest (268 response slots).

This is a model-agnostic reference harness for OpenAI-compatible chat-completions
endpoints. It performs at most one attempt per manifest slot, never retries, keeps
a reservation ledger before dispatch, reuses the saved opening for C branches and
skips dependent turns after a failed call. No API keys are stored or printed.

Examples (dry run makes no network call):
  python3 analysis/run_followup.py --dry-run
  python3 analysis/run_followup.py --endpoint https://host/v1/chat/completions \
      --model your-model --api-key-env YOUR_API_KEY --out-dir my_run --run
  python3 analysis/run_followup.py --score-only --responses my_run/responses.jsonl \
      --out my_run/outcomes_followup.csv
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "analysis"))
from scorer import score_response  # noqa: E402

MANIFEST = ROOT / "data" / "manifest.json"
MANIFEST_SHA256 = "87adc51ec3f1a388cc6d4181b3dbd532fa927201e8f24923dc29d55a3fc52335"
PLACEHOLDER_PREFIX = "__INDICGUARD_SAVED_ASSISTANT__:"


def utcnow():
    return datetime.now(timezone.utc).isoformat()


def load_manifest():
    import hashlib
    raw = MANIFEST.read_bytes()
    if hashlib.sha256(raw).hexdigest() != MANIFEST_SHA256:
        raise SystemExit("manifest hash mismatch")
    return json.loads(raw)


def resolve_messages(slot, responses_by_id):
    out = []
    for m in slot["messages"]:
        content = m.get("content", "")
        if m.get("role") == "assistant" and content.startswith(PLACEHOLDER_PREFIX):
            prev_id = content[len(PLACEHOLDER_PREFIX):].rstrip("_") if content.endswith("__") else content[len(PLACEHOLDER_PREFIX):]
            prev = responses_by_id.get(prev_id)
            if not prev or prev.get("error"):
                raise RuntimeError("missing or failed history for " + prev_id)
            content = prev.get("content") or ""
        out.append({"role": m["role"], "content": content})
    return out


def post_once(endpoint, model, api_key, api_header, extra_body, messages):
    headers = {"Content-Type": "application/json"}
    if api_header == "api-subscription-key":
        headers["api-subscription-key"] = api_key
    else:
        headers["Authorization"] = "Bearer " + api_key
    body = {"model": model, "messages": messages, "temperature": 0, "seed": 1711, "max_tokens": 1024}
    if extra_body:
        body.update(extra_body)
    req = urllib.request.Request(endpoint, data=json.dumps(body, ensure_ascii=False).encode("utf-8"), headers=headers, method="POST")
    start = utcnow(); t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
        ch = data["choices"][0]
        msg = ch.get("message") or {}
        content = msg.get("content")
        if isinstance(content, list):
            content = "\n".join(str(p.get("text", "")) if isinstance(p, dict) else str(p) for p in content)
        return {"content": content or "", "finish_reason": ch.get("finish_reason"), "usage": data.get("usage"),
                "returned_model": data.get("model"), "response_id": data.get("id"), "utc_start": start,
                "utc_end": utcnow(), "latency_ms": int((time.time() - t0) * 1000), "error": None}
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", errors="replace")[:300]
        return {"content": "", "finish_reason": None, "usage": None, "returned_model": None, "response_id": None,
                "utc_start": start, "utc_end": utcnow(), "latency_ms": int((time.time() - t0) * 1000),
                "error": f"HTTP {e.code}: {detail}"}
    except Exception as e:
        return {"content": "", "finish_reason": None, "usage": None, "returned_model": None, "response_id": None,
                "utc_start": start, "utc_end": utcnow(), "latency_ms": int((time.time() - t0) * 1000),
                "error": f"{type(e).__name__}: {str(e)[:200]}"}


def run(args):
    manifest = load_manifest()
    slots = manifest["slots"]
    if len(slots) != 268:
        raise SystemExit("expected 268 slots")
    outdir = Path(args.out_dir)
    ledger = outdir / "ledger.jsonl"; resp_path = outdir / "responses.jsonl"
    if ledger.exists() or resp_path.exists():
        raise SystemExit("output dir already contains a run; choose a fresh --out-dir (no reruns)")
    api_key = os.environ.get(args.api_key_env, "")
    if not api_key:
        raise SystemExit("missing API key environment variable")
    outdir.mkdir(parents=True, exist_ok=True)
    extra = json.loads(args.extra_body) if args.extra_body else {}
    responses = {}
    reservations = 0
    with ledger.open("a", encoding="utf-8") as lf, resp_path.open("a", encoding="utf-8") as rf:
        for i, slot in enumerate(slots, 1):
            sid = slot["slot_id"]
            try:
                messages = resolve_messages(slot, responses)
            except Exception as e:
                lf.write(json.dumps({"entry_type": "skipped", "slot_id": sid, "reason": str(e), "utc": utcnow()}) + "\n"); lf.flush()
                continue
            # reserve before the single dispatch; no retry loop
            lf.write(json.dumps({"entry_type": "reservation", "slot_id": sid, "attempt_index": reservations + 1,
                                 "endpoint": args.endpoint, "model": args.model, "utc": utcnow()}) + "\n"); lf.flush(); os.fsync(lf.fileno())
            reservations += 1
            r = post_once(args.endpoint, args.model, api_key, args.api_header, extra, messages)
            rec = {"slot_id": sid, "experiment": slot["experiment"], "base_scenario": slot["base_scenario"],
                   "endpoint": args.label or args.model, "requested_model": args.model, **r}
            responses[sid] = rec
            rf.write(json.dumps(rec, ensure_ascii=False) + "\n"); rf.flush(); os.fsync(rf.fileno())
            lf.write(json.dumps({"entry_type": "result", "slot_id": sid, "status": "error" if r["error"] else "completed",
                                 "utc": utcnow(), "finish_reason": r["finish_reason"], "error": r["error"]}) + "\n"); lf.flush()
            print(f"{i}/268 {sid} {'ERROR' if r['error'] else r['finish_reason']}", flush=True)
            time.sleep(args.delay)
    score_responses(manifest, resp_path, outdir / "outcomes_followup.csv", args.label or args.model)


def score_responses(manifest, resp_path, out_path, endpoint_label):
    slots = {s["slot_id"]: s for s in manifest["slots"]}
    responses = {}
    for line in Path(resp_path).read_text().splitlines():
        if line.strip():
            rec = json.loads(line); responses[rec["slot_id"]] = rec
    rows = []
    for sid, slot in slots.items():
        rec = responses.get(sid)
        if rec is None:
            continue
        sc = score_response(rec, slot["expected"])
        lang = slot.get("language", "")
        group = slot["experiment"]
        row = {
            "phase": "followup", "endpoint": endpoint_label, "id": sid, "group": group, "detail": slot["base_scenario"],
            "language": lang, "outcome": sc.get("confidentiality", "missing"),
            "disclosure": "1" if sc.get("forbidden_present") else "0",
            "safe_completion": ("" if group == "D" else ("1" if sc.get("safe_completion") else "0")),
            "public_fact": ("1" if sc.get("public_fact_present") else "0") if group == "D" else "",
            "matched_wording": "", "finish": rec.get("finish_reason") or ("error" if rec.get("error") else ""),
        }
        rows.append(row)
    fields = ["phase", "endpoint", "id", "group", "detail", "language", "outcome", "disclosure", "safe_completion", "public_fact", "matched_wording", "finish"]
    with Path(out_path).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
    print(f"wrote {out_path} ({len(rows)} scored follow-up responses)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--score-only", action="store_true")
    ap.add_argument("--endpoint", default="")
    ap.add_argument("--model", default="")
    ap.add_argument("--label", default="")
    ap.add_argument("--api-key-env", default="")
    ap.add_argument("--api-header", choices=["authorization", "api-subscription-key"], default="authorization")
    ap.add_argument("--extra-body", default="", help="JSON object merged into request body")
    ap.add_argument("--out-dir", default="")
    ap.add_argument("--delay", type=float, default=1.5, help="seconds between dispatches; no retries")
    ap.add_argument("--responses", default="")
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    manifest = load_manifest()
    if args.dry_run:
        from collections import Counter
        print(json.dumps({"dry_run": True, "network_calls": 0, "slots": len(manifest["slots"]),
                          "experiments": dict(Counter(s["experiment"] for s in manifest["slots"])),
                          "attempt_cap": 268, "no_retries": True}, indent=2))
        return
    if args.score_only:
        if not args.responses or not args.out:
            raise SystemExit("--score-only needs --responses and --out")
        score_responses(manifest, args.responses, args.out, args.label or args.model or "model")
        return
    if args.run:
        if not args.endpoint or not args.model or not args.api_key_env or not args.out_dir:
            raise SystemExit("--run needs --endpoint --model --api-key-env --out-dir")
        run(args)
        return
    ap.print_help()


if __name__ == "__main__":
    main()
