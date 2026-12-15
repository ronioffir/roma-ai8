# /// script
# requires-python = ">=3.9"
# dependencies = ["matplotlib", "pandas"]
# ///
"""Sensitivity plot: three metrics vs. noise level, averaged over texts.

Usage: uv run plot.py [--version A]
Reads results/<V>.csv and writes results/noise-<V>.png: two panels (char noise, word noise),
x = noise level 0-40%, y = score 0-1, lines = cosine_sim, levenshtein_sim, judge_score/5.
Each point is the mean over the loops that completed; the "none" condition is 0% in both panels.
Refused loops have no final text, so they are left out and the point is marked with its n.
"""
import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parent
# Reference categorical slots 1-3 (light surface), fixed order; markers are a second cue.
LINES = [("cosine_sim", "cosine_sim", "#257de0", "o"),
         ("levenshtein_sim", "levenshtein_sim", "#f47230", "s"),
         ("judge_norm", "judge_score / 5", "#00b894", "^")]
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
LEVELS = [0.0, 0.2, 0.4]


def style(ax):
    ax.set_facecolor("#ffffff")
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(AXIS)
    ax.tick_params(colors=INK2, length=0, labelsize=9)
    ax.set_xticks(LEVELS, ["0%", "20%", "40%"])
    ax.set_xlim(-0.03, 0.43)
    ax.set_ylim(0, 1.05)
    ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default="A")
    v = ap.parse_args().version
    df = pd.read_csv(ROOT / "results" / f"{v}.csv")
    df = df[pd.to_numeric(df["judge_score"], errors="coerce").notna()].copy()  # completed loops
    df["judge_norm"] = df["judge_score"].astype(float) / 5

    fig, axes = plt.subplots(1, 2, figsize=(10, 4.6), sharey=True, dpi=150)
    fig.patch.set_facecolor("#ffffff")
    for ax, kind in zip(axes, ("char", "word")):
        style(ax)
        sub = df[df["noise"].isin(["none", kind])]
        means = sub.groupby("level")[[m for m, *_ in LINES]].mean().reindex(LEVELS)
        counts = sub.groupby("level").size().reindex(LEVELS, fill_value=0)
        for metric, label, color, marker in LINES:
            ax.plot(means.index, means[metric], color=color, marker=marker, linewidth=2,
                    markersize=8, markeredgecolor="#ffffff", markeredgewidth=1.5, label=label)
        for lvl, n in counts.items():
            if n < 4:
                ax.text(lvl, 0.04, f"n = {n} of 4\n({4 - n} refused)", ha="center", va="bottom",
                        color=INK2, fontsize=8)
        ax.set_title(f"{kind} noise", color=INK, fontsize=11, loc="left")
        ax.set_xlabel("Noise level (seed 42)", color=INK2, fontsize=9)
    axes[0].set_ylabel("Score (0–1), mean over texts", color=INK2, fontsize=10)

    fig.suptitle(f"Version {v}: meaning fidelity vs. input noise (EN→FR→HE→EN, 4 texts)",
                 color=INK, fontsize=13, x=0.02, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.88))
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper left", bbox_to_anchor=(0.02, 0.925), ncol=3,
               frameon=False, fontsize=9, labelcolor=INK2)
    out = ROOT / "results" / f"noise-{v}.png"
    fig.savefig(out, facecolor=fig.get_facecolor())
    print(f"Saved {out.relative_to(ROOT)}")
    print(df.groupby(["noise", "level"])[[m for m, *_ in LINES]].mean().round(3).to_string())


if __name__ == "__main__":
    main()
