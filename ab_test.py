# /// script
# requires-python = ">=3.9"
# dependencies = ["pandas"]
# ///
"""A/B comparison of two prompt versions: results/A.csv vs. results/B.csv.

Usage: uv run ab_test.py [--a A] [--b B]
Means are over completed loops (refused loops are counted separately). The "paired"
rows use only the loops completed in BOTH versions, so they are a like-for-like comparison.
"""
import argparse
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
KEY = ["text", "noise", "level"]
METRICS = ["cosine_sim", "levenshtein_sim", "judge_score", "preserved"]


def load(version):
    df = pd.read_csv(ROOT / "results" / f"{version}.csv")
    mp = df["meaning_preserved"].astype(str).str.lower()
    df["refused"] = mp.str.startswith("error")
    df["preserved"] = mp.map({"true": 1.0, "false": 0.0})
    return df


def fmt(x, pct=False, money=False):
    if pd.isna(x):
        return "—"
    return f"{x:+.1%}" if pct == "d" else f"{x:.0%}" if pct else f"${x:.4f}" if money else f"{x:.3f}"


def table(rows, header):
    widths = [max(len(str(r[i])) for r in [header] + rows) for i in range(len(header))]
    line = lambda r: "  ".join(str(c).ljust(w) if i == 0 else str(c).rjust(w)  # noqa: E731
                               for i, (c, w) in enumerate(zip(r, widths)))
    print(line(header))
    print("  ".join("-" * w for w in widths))
    for r in rows:
        print(line(r))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", default="A")
    ap.add_argument("--b", default="B")
    args = ap.parse_args()
    a, b = load(args.a), load(args.b)
    ok_a, ok_b = a[~a["refused"]], b[~b["refused"]]
    both = ok_a.merge(ok_b, on=KEY, suffixes=("_a", "_b"))

    print(f"\n=== Summary: {args.a} vs. {args.b} ===\n")
    rows = [["loops completed / refused", f"{len(ok_a)} / {int(a['refused'].sum())}",
             f"{len(ok_b)} / {int(b['refused'].sum())}", f"{len(ok_b) - len(ok_a):+d}"]]
    for m in METRICS:
        pct = m == "preserved"
        ma, mb = ok_a[m].mean(), ok_b[m].mean()
        rows.append([f"mean {m if not pct else 'meaning_preserved rate'}", fmt(ma, pct), fmt(mb, pct),
                     fmt(mb - ma, "d") if pct else f"{mb - ma:+.3f}"])
    for m in METRICS:  # like-for-like: loops completed in both versions
        pct = m == "preserved"
        ma, mb = both[f"{m}_a"].mean(), both[f"{m}_b"].mean()
        rows.append([f"paired (n={len(both)}) {m if not pct else 'preserved rate'}", fmt(ma, pct),
                     fmt(mb, pct), fmt(mb - ma, "d") if pct else f"{mb - ma:+.3f}"])
    ca, cb = a["cost_usd"].sum(), b["cost_usd"].sum()
    rows += [["total cost (all loops)", fmt(ca, money=True), fmt(cb, money=True), f"{cb - ca:+.4f}"],
             ["mean output tokens / loop", f"{a['output_tokens'].mean():.0f}",
              f"{b['output_tokens'].mean():.0f}", f"{b['output_tokens'].mean() - a['output_tokens'].mean():+.0f}"],
             ["mean seconds / loop", f"{a['seconds'].mean():.1f}", f"{b['seconds'].mean():.1f}",
              f"{b['seconds'].mean() - a['seconds'].mean():+.1f}"]]
    table(rows, ["metric", args.a, args.b, "Δ (B−A)"])

    print("\n=== Per condition (means over completed loops; n = completed of 4) ===\n")
    rows = []
    for (noise, level), _ in a.groupby(["noise", "level"], sort=False):
        ga = ok_a[(ok_a["noise"] == noise) & (ok_a["level"] == level)]
        gb = ok_b[(ok_b["noise"] == noise) & (ok_b["level"] == level)]
        rows.append([f"{noise} {level:.1f}", f"{len(ga)}/{len(gb)}",
                     fmt(ga["cosine_sim"].mean()), fmt(gb["cosine_sim"].mean()),
                     f"{gb['cosine_sim'].mean() - ga['cosine_sim'].mean():+.3f}" if len(ga) and len(gb) else "—",
                     fmt(ga["judge_score"].mean()), fmt(gb["judge_score"].mean()),
                     f"{gb['judge_score'].mean() - ga['judge_score'].mean():+.2f}" if len(ga) and len(gb) else "—",
                     fmt(ga["preserved"].mean(), True), fmt(gb["preserved"].mean(), True)])
    table(rows, ["condition", "n A/B", "cos A", "cos B", "Δcos", "judge A", "judge B", "Δjudge",
                 "pres A", "pres B"])

    print("\n=== Per loop: judge score A → B (completed in both) ===\n")
    both = both.assign(d=both["judge_score_b"] - both["judge_score_a"])
    for _, r in both.iterrows():
        mark = "▲" if r["d"] > 0 else "▼" if r["d"] < 0 else "="
        print(f"  {r['text']} {r['noise']} {r['level']:.1f}: {r['judge_score_a']:.0f} → "
              f"{r['judge_score_b']:.0f} {mark}")
    print(f"\n  improved {int((both['d'] > 0).sum())}, same {int((both['d'] == 0).sum())}, "
          f"worse {int((both['d'] < 0).sum())}")


if __name__ == "__main__":
    main()
