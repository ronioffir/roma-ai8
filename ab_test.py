# /// script
# requires-python = ">=3.9"
# dependencies = ["numpy", "pandas"]
# ///
"""A/B test of two prompt versions: paired permutation test on results/A.csv vs. results/B.csv.

Usage: uv run ab_test.py [--a A] [--b B] [--n-perm 10000] [--seed 0] [--alpha 0.05]
Rows are paired by (text, noise, level). Only loops that completed in BOTH versions are
compared; refused loops are counted and reported, never imputed.
H0: B is not better than A (mean of d = B - A <= 0). H1: B is better (mean d > 0).
Test: 10,000 random sign flips of the paired differences (seed 0); one-sided
p = (1 + #{flipped mean >= observed mean}) / (1 + n_perm). Effect size = mean(d) / sd(d).
Writes results/ab.md.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
KEY = ["text", "noise", "level"]
METRICS = ["judge_score", "cosine_sim"]  # judge_score is the primary metric


def load(version):
    df = pd.read_csv(ROOT / "results" / f"{version}.csv")
    df["completed"] = pd.to_numeric(df["judge_score"], errors="coerce").notna()
    return df


def permutation_test(d, n_perm, rng):
    """One-sided paired sign-flip test of mean(d) > 0. Returns p."""
    observed = d.mean()
    signs = rng.choice([-1.0, 1.0], size=(n_perm, len(d)))
    flipped = (signs * d).mean(axis=1)
    return (1 + np.sum(flipped >= observed - 1e-12)) / (1 + n_perm)


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles default to a legacy code page
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", default="A")
    ap.add_argument("--b", default="B")
    ap.add_argument("--n-perm", type=int, default=10_000)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--alpha", type=float, default=0.05)
    ap.add_argument("--out", default=str(ROOT / "results" / "ab.md"))
    args = ap.parse_args()
    va, vb = args.a, args.b
    a, b = load(va), load(vb)
    both = a[a["completed"]].merge(b[b["completed"]], on=KEY, suffixes=("_a", "_b"))
    n = len(both)
    rng = np.random.default_rng(args.seed)  # one generator, used for the metrics in order

    results = []
    for m in METRICS:
        xa, xb = both[f"{m}_a"].astype(float).to_numpy(), both[f"{m}_b"].astype(float).to_numpy()
        d = xb - xa
        sd = d.std(ddof=1)
        p = permutation_test(d, args.n_perm, rng)
        results.append({"metric": m, "mean_a": xa.mean(), "mean_b": xb.mean(), "diff": d.mean(),
                        "sd": sd, "effect": d.mean() / sd if sd > 0 else float("nan"), "p": p,
                        "better": int((d > 0).sum()), "same": int((d == 0).sum()),
                        "worse": int((d < 0).sum())})

    prim = results[0]
    if prim["p"] < args.alpha:
        verdict = (f"Version {vb} is significantly better than version {va} on judge_score "
                   f"(mean diff {prim['diff']:+.3f}, one-sided p = {prim['p']:.4f} < {args.alpha}), "
                   f"so we reject H0.")
    else:
        verdict = (f"Version {vb} is not better than version {va}: on judge_score the mean paired "
                   f"difference is {prim['diff']:+.3f} with one-sided p = {prim['p']:.4f} "
                   f"(≥ {args.alpha}), so we cannot reject H0.")

    refused = {v: int((~df["completed"]).sum()) for v, df in ((va, a), (vb, b))}
    out = [f"# A/B test: version {va} vs. version {vb}", "",
           f"Source: `results/{va}.csv`, `results/{vb}.csv`. Produced by `uv run ab_test.py`.", "",
           f"**H0:** version {vb} is not better than version {va} "
           f"(mean paired difference d = {vb} − {va} ≤ 0).  ",
           f"**H1:** version {vb} is better (mean d > 0). One-sided test.", "",
           f"**Method:** pairs matched by (text, noise, level); n = {n} loops completed in both "
           f"versions (refused and excluded: {va} = {refused[va]}, {vb} = {refused[vb]}). "
           f"Paired permutation test with {args.n_perm:,} random sign flips "
           f"(numpy `default_rng(seed={args.seed})`); p = (1 + #{{flipped mean ≥ observed}}) / "
           f"(1 + {args.n_perm:,}). Effect size = mean(d) / sd(d) (sd with ddof = 1).", "",
           f"| Metric | mean {va} | mean {vb} | mean diff ({vb} − {va}) | sd diff | effect size "
           f"| one-sided p | pairs better / same / worse |",
           "|---|---|---|---|---|---|---|---|"]
    for r in results:
        out.append(f"| `{r['metric']}` | {r['mean_a']:.3f} | {r['mean_b']:.3f} | {r['diff']:+.3f} "
                   f"| {r['sd']:.3f} | {r['effect']:+.2f} | {r['p']:.4f} "
                   f"| {r['better']} / {r['same']} / {r['worse']} |")
    out += ["", f"**Conclusion:** {verdict}", "",
            f"Caveat: n = {n} pairs, one seed and 4 texts, so the test has little power.", ""]
    path = Path(args.out)
    path.write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))
    print(f"Saved {path}")


if __name__ == "__main__":
    main()
