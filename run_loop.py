# /// script
# requires-python = ">=3.9"
# dependencies = [
#     "sentence-transformers",
#     "rapidfuzz",
# ]
# ///
"""Run the EN -> FR -> HE -> EN translation loop over the full test grid, then judge each result.

Usage: uv run run_loop.py --version A
Grid: every texts/t*.txt x 5 noise conditions (seed 42), with 4 loops in parallel.
Writes: runs/log-<V>.jsonl (every intermediate text) and results/<V>.csv (one row per loop).
"""
import argparse
import csv
import json
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

import judge_tools
from claude_cli import call_claude, parse_json
from noise import char_noise, word_noise

ROOT = Path(__file__).resolve().parent
CONDITIONS = [("none", 0.0), ("char", 0.2), ("char", 0.4), ("word", 0.2), ("word", 0.4)]
SEED = 42
TRANSLATORS = ["translator-fr", "translator-he", "translator-en"]
TRANSLATOR_MODEL, JUDGE_MODEL = "haiku", "sonnet"
FIELDS = ["text", "noise", "level", "cosine_sim", "levenshtein_sim", "judge_score",
          "meaning_preserved", "input_tokens", "output_tokens", "cost_usd", "seconds"]

_log_lock = threading.Lock()
_embed_lock = threading.Lock()  # one shared embedding model; encode one pair at a time


def log_event(path: Path, record: dict) -> None:
    record["ts"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with _log_lock, path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def add_noise(text: str, kind: str, level: float) -> str:
    if kind == "char":
        return char_noise(text, level, SEED)
    if kind == "word":
        return word_noise(text, level, SEED)
    return text


def run_one(txt: Path, kind: str, level: float, prompts: dict, base: dict, log_path: Path) -> dict:
    """One loop: noise -> fr -> he -> en (blind) -> metrics -> judge. Returns a CSV row."""
    t0 = time.time()
    original = txt.read_text(encoding="utf-8").strip()
    ctx = {**base, "text": txt.stem, "noise": kind, "level": level}
    row = {"text": txt.stem, "noise": kind, "level": level,
           "input_tokens": 0, "output_tokens": 0, "cost_usd": 0.0}

    def account(step: str, model: str, inp: str, r: dict) -> None:
        for k in ("input_tokens", "output_tokens", "cost_usd"):
            row[k] += r[k]
        log_event(log_path, {**ctx, "step": step, "model": model, "input": inp,
                             "output": r["text"], "input_tokens": r["input_tokens"],
                             "output_tokens": r["output_tokens"], "cost_usd": r["cost_usd"],
                             "seconds": r["seconds"], "error": r["error"]})

    current = add_noise(original, kind, level)
    log_event(log_path, {**ctx, "step": "original", "output": original})
    log_event(log_path, {**ctx, "step": "noisy_input", "output": current})

    # Each translator gets ONLY the previous step's output: never the original.
    for agent in TRANSLATORS:
        r = call_claude(prompts[agent], current, TRANSLATOR_MODEL)
        account(agent, TRANSLATOR_MODEL, current, r)
        if r["error"]:
            row["seconds"] = round(time.time() - t0, 2)
            return {**row, "judge_score": "", "meaning_preserved": f"ERROR at {agent}"}
        current = r["text"]

    # The judge compares the CLEAN original with the blind final English.
    with _embed_lock:
        metrics = judge_tools.compare(original, current)
    log_event(log_path, {**ctx, "step": "metrics", "output": metrics})
    judge_in = (f"ORIGINAL:\n{original}\n\nFINAL:\n{current}\n\n"
                f"METRICS (judge_tools.py):\n{json.dumps(metrics)}")
    r = call_claude(prompts["judge"], judge_in, JUDGE_MODEL)
    account("judge", JUDGE_MODEL, judge_in, r)
    verdict = parse_json(r["text"]) or {}
    score = verdict.get("judge_score", "")
    # The rubric defines meaning_preserved as score >= 4; that overrides the judge's own flag.
    preserved = score >= 4 if isinstance(score, int) else verdict.get("meaning_preserved")
    row.update(cosine_sim=metrics["cosine_sim"], levenshtein_sim=metrics["levenshtein_sim"],
               judge_score=score, meaning_preserved="" if preserved is None else preserved,
               cost_usd=round(row["cost_usd"], 6), seconds=round(time.time() - t0, 2))
    return row


def load_prompts(version: str) -> dict:
    vdir = ROOT / "versions" / version
    prompts = {a: (vdir / f"{a}.md").read_text(encoding="utf-8").strip() for a in TRANSLATORS}
    prompts["judge"] = (ROOT / "versions" / "judge.md").read_text(encoding="utf-8").strip()
    return prompts


def main() -> None:
    ap = argparse.ArgumentParser(description="Run the translation eval loop.")
    ap.add_argument("--version", required=True, help="prompt version folder, e.g. A or B")
    ap.add_argument("--workers", type=int, default=4, help="loops run in parallel (default 4)")
    args = ap.parse_args()

    prompts = load_prompts(args.version)
    texts = sorted((ROOT / "texts").glob("t*.txt"))
    jobs = [(t, k, lv) for t in texts for k, lv in CONDITIONS]
    log_path = ROOT / "runs" / f"log-{args.version}.jsonl"
    csv_path = ROOT / "results" / f"{args.version}.csv"
    for p in (log_path, csv_path):
        p.parent.mkdir(exist_ok=True)
    base = {"run_id": uuid.uuid4().hex[:8], "version": args.version}
    log_event(log_path, {**base, "step": "run_start", "prompts": prompts, "seed": SEED,
                         "translator_model": TRANSLATOR_MODEL, "judge_model": JUDGE_MODEL})
    print(f"Run {base['run_id']}: version {args.version}, {len(jobs)} loops, {args.workers} in parallel")
    rows, t0 = [], time.time()
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(run_one, t, k, lv, prompts, base, log_path): (t.stem, k, lv)
                   for t, k, lv in jobs}
        for n, fut in enumerate(as_completed(futures), 1):
            row = fut.result()
            rows.append(row)
            print(f"[{n:2}/{len(jobs)}] {row['text']} {row['noise']:<4} {row['level']:.1f}  "
                  f"cos={row.get('cosine_sim', '-')}  judge={row['judge_score']}  "
                  f"preserved={row['meaning_preserved']}  ${row['cost_usd']:.4f}  {row['seconds']}s")

    order = {(t.stem, k, lv): i for i, (t, k, lv) in enumerate(jobs)}
    rows.sort(key=lambda r: order[(r["text"], r["noise"], r["level"])])
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

    total = sum(r["cost_usd"] for r in rows)
    log_event(log_path, {**base, "step": "run_end", "loops": len(rows), "cost_usd": round(total, 6)})
    print(f"Done in {time.time() - t0:.0f}s, total ${total:.4f} -> {csv_path.relative_to(ROOT)}, "
          f"{log_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
