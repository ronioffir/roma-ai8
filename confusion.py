# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Compare human labels with the judge: confusion matrix, agreement, precision, recall.

Usage: uv run confusion.py [--version A]
Reads results/human.csv (human_preserved), results/<V>.csv (meaning_preserved) and
runs/log-<V>.jsonl (latest run, for examples). Writes results/confusion.md.
Positive class = "meaning preserved". Refused loops and unlabelled rows are excluded.
"""
import argparse
import csv
import json
from pathlib import Path

from claude_cli import parse_json

ROOT = Path(__file__).resolve().parent
TRUE, FALSE = {"true", "yes", "y", "1", "t"}, {"false", "no", "n", "0", "f"}


def to_bool(value):
    v = str(value).strip().lower()
    return True if v in TRUE else False if v in FALSE else None


def load_log(version):
    events = [json.loads(l) for l in (ROOT / "runs" / f"log-{version}.jsonl").open(encoding="utf-8")]
    run = [e["run_id"] for e in events if e["step"] == "run_start"][-1]
    steps = {}
    for e in events:
        if e.get("run_id") == run and "text" in e:
            steps.setdefault((e["text"], e["noise"], str(e["level"])), {})[e["step"]] = e
    return run, steps


def ratio(a, b):
    return f"{a / b:.2f}" if b else "n/a"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default="A")
    ap.add_argument("--human", default=str(ROOT / "results" / "human.csv"))
    ap.add_argument("--out", default=str(ROOT / "results" / "confusion.md"))
    args = ap.parse_args()
    v = args.version
    key = lambda r: (r["text"], r["noise"], r["level"])  # noqa: E731
    judge = {key(r): r for r in csv.DictReader((ROOT / "results" / f"{v}.csv").open(encoding="utf-8"))}
    human = {key(r): r for r in csv.DictReader(open(args.human, encoding="utf-8"))}
    run, log = load_log(v)

    pairs, skipped = [], {"refused": 0, "unlabelled": 0}
    for k, j in judge.items():
        jb, hb = to_bool(j["meaning_preserved"]), to_bool(human.get(k, {}).get("human_preserved", ""))
        if jb is None:
            skipped["refused"] += 1
        elif hb is None:
            skipped["unlabelled"] += 1
        else:
            pairs.append((k, jb, hb))
    if not pairs:
        raise SystemExit(f"No labelled rows to compare ({skipped}). Fill human_preserved in "
                         "results/human.csv with true/false, then rerun. No report written.")

    tp = sum(j and h for _, j, h in pairs)
    fp = sum(j and not h for _, j, h in pairs)
    tn = sum(not j and not h for _, j, h in pairs)
    fn = sum(not j and h for _, j, h in pairs)
    n = len(pairs)
    out = [f"# Judge vs. human: version {v}", "",
           f"Source: `results/{v}.csv`, `results/human.csv`, `runs/log-{v}.jsonl` (run `{run}`).",
           f"Positive = meaning preserved. Compared {n} loops; excluded {skipped['refused']} refused "
           f"and {skipped['unlabelled']} unlabelled.", "",
           "| | human: preserved | human: not preserved |", "|---|---|---|",
           f"| **judge: preserved** | TP = {tp} | FP = {fp} |",
           f"| **judge: not preserved** | FN = {fn} | TN = {tn} |", "",
           "| Metric | Value |", "|---|---|",
           f"| Agreement (TP+TN)/n | {ratio(tp + tn, n)} ({tp + tn}/{n}) |",
           f"| Precision TP/(TP+FP) | {ratio(tp, tp + fp)} |",
           f"| Recall TP/(TP+FN) | {ratio(tp, tp + fn)} |", "",
           "## Disagreements", ""]
    dis = [(k, j, h) for k, j, h in pairs if j != h]
    if not dis:
        out.append("None: the judge and the human agree on every compared loop.")
    for (t, noise, lvl), j, h in dis:
        s = log.get((t, noise, lvl), {})
        verdict = parse_json(s.get("judge", {}).get("output", "")) or {}
        final = " ".join(str(s.get("translator-en", {}).get("output", "")).split())
        out += [f"### {t} · {noise} {lvl} — {'FP' if j else 'FN'}",
                f"- Judge: score {judge[(t, noise, lvl)]['judge_score']}, preserved = {j}. "
                f"Human: preserved = {h}.",
                f"- Human notes: {human[(t, noise, lvl)].get('notes') or '—'}",
                f"- Judge reason: {verdict.get('reason', '—')}",
                f"- Final English (start): {final[:200]}{'…' if len(final) > 200 else ''}", ""]
    path = Path(args.out)
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out[4:15]))
    print(f"{len(dis)} disagreement(s). Report: {path}")


if __name__ == "__main__":
    main()
