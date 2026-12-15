# /// script
# requires-python = ">=3.9"
# dependencies = ["matplotlib"]
# ///
"""Judge the judges: blind human labels vs. (1) the judge agent and (2) cosine_sim >= 0.85.

1) uv run confusion.py --template : write results/human.csv (id, original, final, human_kept) from
   10 completed rows of results/A.csv (seed 1, round-robin over noise conditions, shuffled, no
   scores). id = data row number in A.csv. The id -> condition key goes to the terminal only.
2) uv run confusion.py : join human.csv with A.csv by id (positive = meaning kept) and write
   results/confusion.md + confusion.png (TP, FP, FN, TN, accuracy, precision, recall).
"""
import argparse
import csv
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
YES, NO = {"yes", "y", "true", "1", "kept"}, {"no", "n", "false", "0", "lost"}
COS_T = 0.85


def to_bool(v):
    return True if str(v).strip().lower() in YES else False if str(v).strip().lower() in NO else None


def read_a(v):  # id = data row number in results/<v>.csv (1 = first row after the header)
    return dict(enumerate(csv.DictReader((ROOT / "results" / f"{v}.csv").open(encoding="utf-8")), 1))


def finals(v):
    events = [json.loads(l) for l in (ROOT / "runs" / f"log-{v}.jsonl").open(encoding="utf-8")]
    run = [e["run_id"] for e in events if e["step"] == "run_start"][-1]
    return {(e["text"], e["noise"], str(e["level"])): " ".join(e["output"].split())
            for e in events if e.get("run_id") == run and e["step"] == "translator-en"}


def template(args, rows):
    path = Path(args.human)
    if path.exists() and not args.force:
        with path.open(encoding="utf-8") as f:
            if any((r.get("human_kept") or "").strip() for r in csv.DictReader(f)):
                raise SystemExit(f"{path} already has labels; use --force to overwrite.")
    rng, fin = random.Random(args.seed), finals(args.version)
    groups = {}
    for i, r in rows.items():  # completed loops only, grouped by noise condition
        if to_bool(r["meaning_preserved"]) is not None:
            groups.setdefault((r["noise"], r["level"]), []).append(i)
    picked, queues = [], [rng.sample(groups[k], len(groups[k])) for k in sorted(groups)]
    while len(picked) < args.n and any(queues):  # round-robin: spread over the conditions
        for q in queues:
            if q and len(picked) < args.n:
                picked.append(q.pop())
    rng.shuffle(picked)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "original", "final", "human_kept"])
        for r, i in ((rows[i], i) for i in picked):
            orig = " ".join((ROOT / "texts" / f"{r['text']}.txt").read_text(encoding="utf-8").split())
            w.writerow([i, orig, fin[(r["text"], r["noise"], r["level"])], ""])
    print(f"Wrote {path.name}: {len(picked)} rows, human_kept empty. PRIVATE KEY (do not look until labelled):\n"
          + "\n".join(f"  id {i:2}: {rows[i]['text']} {rows[i]['noise']} {rows[i]['level']}" for i in sorted(picked)))


def matrix(pairs):
    tp, fp = sum(p and h for p, h in pairs), sum(p and not h for p, h in pairs)
    fn, tn = sum(not p and h for p, h in pairs), sum(not p and not h for p, h in pairs)
    div = lambda a, b: a / b if b else float("nan")  # noqa: E731
    return {"TP": tp, "FP": fp, "FN": fn, "TN": tn, "accuracy": div(tp + tn, len(pairs)),
            "precision": div(tp, tp + fp), "recall": div(tp, tp + fn)}


def plot(results, n, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(9, 4.2), dpi=150)
    for ax, (name, m) in zip(axes, results):
        grid = [[m["TP"], m["FP"]], [m["FN"], m["TN"]]]
        ax.imshow(grid, cmap="Blues", vmin=0, vmax=max(n, 1))
        for (y, x), lab in zip([(0, 0), (0, 1), (1, 0), (1, 1)], ["TP", "FP", "FN", "TN"]):
            v = grid[y][x]
            ax.text(x, y, f"{lab}\n{v}", ha="center", va="center", fontsize=13,
                    color="#ffffff" if v > n / 2 else "#191919")
        ax.set_xticks([0, 1], ["human: kept", "human: lost"])
        ax.set_yticks([0, 1], ["says kept", "says lost"])
        ax.tick_params(length=0, colors="#666666")
        ax.spines[:].set_visible(False)
        ax.set_title(f"{name}\nacc {m['accuracy']:.2f} · prec {m['precision']:.2f} · rec {m['recall']:.2f}",
                     fontsize=10, color="#191919", loc="left")
    fig.suptitle(f"Judges vs. human labels (n = {n}, positive = meaning kept)", x=0.02, ha="left")
    fig.tight_layout()
    fig.savefig(out, facecolor="#ffffff")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default="A")
    ap.add_argument("--human", default=str(ROOT / "results" / "human.csv"))
    ap.add_argument("--out", default=str(ROOT / "results" / "confusion.md"))
    ap.add_argument("--template", action="store_true", help="write the blind labelling sheet")
    ap.add_argument("--n", type=int, default=10)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--force", action="store_true", help="overwrite a sheet that has labels")
    args = ap.parse_args()
    rows = read_a(args.version)
    if args.template:
        return template(args, rows)

    with open(args.human, encoding="utf-8") as f:
        human = {int(r["id"]): to_bool(r["human_kept"]) for r in csv.DictReader(f)}
    ids = [i for i, h in human.items() if h is not None]
    if not ids:
        raise SystemExit("No human_kept labels yet: fill yes/no in human.csv and rerun. Nothing written.")
    clf = [("judge agent (meaning_preserved)", lambda r: to_bool(r["meaning_preserved"])),
           (f"cosine_sim >= {COS_T}", lambda r: float(r["cosine_sim"]) >= COS_T)]
    results = [(name, matrix([(f(rows[i]), human[i]) for i in ids])) for name, f in clf]
    fmt = lambda x: "n/a" if x != x else f"{x:.2f}"  # noqa: E731  (x != x is NaN)
    out = [f"# Judges vs. human labels: version {args.version}", "",
           f"Source: `results/human.csv` (blind labels, joined by id) and `results/{args.version}.csv`. "
           f"n = {len(ids)} labelled loops ({len(human) - len(ids)} unlabelled). Positive = meaning kept.", "",
           "| Classifier | TP | FP | FN | TN | Accuracy | Precision | Recall |", "|---|---|---|---|---|---|---|---|"]
    out += [f"| {name} | {m['TP']} | {m['FP']} | {m['FN']} | {m['TN']} | {fmt(m['accuracy'])} "
            f"| {fmt(m['precision'])} | {fmt(m['recall'])} |" for name, m in results]
    best = max(results, key=lambda x: x[1]["accuracy"])
    tie = results[0][1]["accuracy"] == results[1][1]["accuracy"]
    out += ["", "![Confusion matrices](confusion.png)", "", "**Agrees more with the humans:** "
            + ("tie on accuracy." if tie else f"{best[0]}."), "",
            "## Disagreements with the human label", "",
            "| id | text | noise | level | human | judge score | judge | cosine_sim | cosine says |",
            "|---|---|---|---|---|---|---|---|---|"]
    for i in sorted(ids):
        r, h = rows[i], human[i]
        j, c = to_bool(r["meaning_preserved"]), float(r["cosine_sim"]) >= COS_T
        if j != h or c != h:
            k = lambda b: "kept" if b else "lost"  # noqa: E731
            out.append(f"| {i} | {r['text']} | {r['noise']} | {r['level']} | {k(h)} | {r['judge_score']} "
                       f"| {k(j)}{'' if j == h else ' ✗'} | {r['cosine_sim']} | {k(c)}{'' if c == h else ' ✗'} |")
    md = Path(args.out)
    plot(results, len(ids), md.with_suffix(".png"))
    md.write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))
    print(f"Saved {md.name} and {md.with_suffix('.png').name}")


if __name__ == "__main__":
    main()
