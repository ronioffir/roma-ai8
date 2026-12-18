# L08: Round-trip Translation Evaluation (EN → FR → HE → EN)

This project tests how much meaning survives a translation loop run by isolated Claude Code agents.
An English text goes to French, then to Hebrew, then back to English. Each translator sees only
the output of the step before it, so the final English is **blind**: it was written without
access to the original. A QA **judge** (Sonnet) then compares the final text with the original. It
uses string and embedding similarity and a 1–5 rubric that checks names, numbers, dates,
negations and invented content.

The field is psychology. Every name in the texts is fictitious. The work follows the classroom
stages 1–12 (slides 29–40 of *L08 Evals: Translation Loop*). The report is [`evals.md`](evals.md).

**Contents:** [Screenshots and results](#screenshots-and-results) ·
[Folder structure](#folder-structure) · [Prerequisites](#prerequisites) ·
[Commands](#commands) · [Notes](#notes) · Report: [`evals.md`](evals.md) ·
Requirements: [`PRD.md`](PRD.md) · Prompts: [`prompts/`](prompts/README.md)

## Screenshots and results

The images below are generated from the experiment data. Each one is shown once: the copies in
[`screenshots/`](screenshots/README.md) are byte-identical to the originals in `results/`. No
terminal screenshots from the class session are available. The list of missing ones is in
[`screenshots/README.md`](screenshots/README.md).

### Stage 4: first loop and context leak
No image. The full pilot (original, French, Hebrew, blind and same-session finals, and an
18-row difference table) is in [`runs/t1-loop.md`](runs/t1-loop.md).

### Stage 9: quality vs. noise (version A)

![Version A: cosine_sim, levenshtein_sim and judge_score/5 against char and word noise](screenshots/stage09-noise-vs-quality-A.png)

*Under character noise cosine stays near 0.9, while the judge score falls from 0.8 to 0.55 (4.0 →
2.75 out of 5). The embedding misses lost names and facts. Under word noise all three metrics
fall, and the judge gives 1 to every loop. Only 1 of 4 loops completed at word 40%; the other 3
were refused.* Source: [`results/noise-A.png`](results/noise-A.png) from
[`results/A.csv`](results/A.csv).

### Stage 10: judges vs. human labels

![Confusion matrices: judge agent and cosine_sim ≥ 0.85 against 10 blind human labels](screenshots/stage10-confusion-matrices-A.png)

*Against 10 blind human labels, the judge agent reaches accuracy 0.80 and never passes a broken
translation (precision 1.00). It is strict, though: it rejected 2 loops the humans kept, so its
recall is 0.33. A cosine ≥ 0.85 threshold reaches only 0.60 and passes 3 broken loops.* Source:
[`results/confusion.md`](results/confusion.md), [`results/human.csv`](results/human.csv).

### Stage 11: A/B test
There is no A/B graph. The repository has no A/B visualization, and none was generated after the
runs. The result from [`results/ab.md`](results/ab.md) (16 paired loops, one-sided paired
permutation test):

| Metric | A | B | B − A | p |
|---|---|---|---|---|
| judge_score | 2.625 | 2.312 | −0.312 | 0.936 |
| cosine_sim | 0.860 | 0.759 | −0.101 | 0.973 |

**Version B is not proven better than A (H0 not rejected).** The per-loop data are in
[`results/A.csv`](results/A.csv) and [`results/B.csv`](results/B.csv).

## Folder structure

```
.
├── .claude/agents/          Claude Code sub-agents
│   ├── translator-fr.md     English → French (haiku)
│   ├── translator-he.md     French  → Hebrew (haiku)
│   ├── translator-en.md     Hebrew  → English (haiku)
│   └── judge.md             QA judge (sonnet): judge_tools.py metrics + 1–5 rubric, JSON only
├── versions/
│   ├── A/                   Prompt version A: one-line translator prompts (used by run_loop.py)
│   ├── B/                   Prompt version B: role + rules
│   └── judge.md             Judge prompt used by run_loop.py (edited after the runs, see evals.md)
├── texts/                   Test set t1–t4 (abstract, news, idioms, factual), 85–95 words each
├── noise.py                 Character- and word-level noise injection (standard library only)
├── judge_tools.py           Levenshtein and cosine similarity (CLI + importable functions)
├── claude_cli.py            Isolated one-shot `claude -p` calls and JSON parsing
├── run_loop.py              Runs the 20-loop grid for one prompt version and judges each loop
├── plot.py                  Quality-vs-noise graph
├── confusion.py             Blind human labelling sheet and confusion matrices
├── ab_test.py               Paired permutation test, version A vs. B
├── runs/
│   ├── t1-loop.md           Manual pilot: blind vs. same-session back-translation (context leak)
│   ├── log-A.jsonl          Every intermediate text, tokens and cost of run A
│   └── log-B.jsonl          The same for run B
├── results/
│   ├── A.csv, B.csv         One row per loop: metrics, judge score, tokens, cost, seconds
│   ├── noise-A.png          Quality vs. noise (version A)
│   ├── human.csv            10 blind human labels
│   ├── confusion.md/.png    Judge and cosine ≥ 0.85 vs. the human labels
│   ├── ab.md                A/B test result
│   └── evals-details.md     Detailed analysis (appendix to evals.md)
├── prompts/                 Prompts for stages 1–12 and the cleanup session (see prompts/README.md)
├── screenshots/             Visual evidence by stage (see screenshots/README.md)
├── evals.md                 One-page evaluation report
├── PRD.md                   Requirements, implemented process, and status (done vs. future)
└── README.md
```

## Prerequisites

- **Python 3.9+** and **uv**, which runs the scripts and reads their inline `# /// script`
  dependency blocks. See https://docs.astral.sh/uv/.
- **Claude Code** (the `claude` CLI) on the `PATH`. `run_loop.py` calls `claude -p`, and the
  sub-agents in `.claude/agents/` load in a new session.
- On the first run, `judge_tools.py` downloads
  `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (about 470 MB) from Hugging Face.

## Commands

| Stage | Command | Output |
|---|---|---|
| 5 | `uv run noise.py texts/t4.txt --type char --level 0.2 --seed 42` | Noisy text on stdout |
| 6 | `uv run judge_tools.py FILE_A FILE_B` | `{"levenshtein_sim": …, "cosine_sim": …, "cosine_dist": …}` |
| 8 | `uv run run_loop.py --version A` (also `--workers N`) | `runs/log-A.jsonl`, `results/A.csv` |
| 9 | `uv run plot.py --version A` | `results/noise-A.png` |
| 10 | `uv run confusion.py --template`, label `human_kept`, then `uv run confusion.py` | `results/human.csv`, `results/confusion.md` and `.png` |
| 11 | `uv run run_loop.py --version B`, then `uv run ab_test.py` | `results/B.csv`, `results/ab.md` |

`noise.py` options: `--type char` changes a `level` fraction of the letters (to a keyboard
neighbour, by deletion, or by swapping with the next letter). `--type word` replaces a `level`
fraction of the words with unrelated words. Punctuation, digits and spacing never change, and the
same seed always gives the same output.

**Warning:** `run_loop.py` makes new paid model calls and **overwrites** `results/<V>.csv`. It
appends to `runs/log-<V>.jsonl`. `confusion.py --template` refuses to overwrite a labelled sheet
unless you pass `--force`.

The manual loop (stage 4) runs inside Claude Code; the prompts are in
[`prompts/stage04-first-loop-context-leak.md`](prompts/stage04-first-loop-context-leak.md).

## Notes

- `runs/t1-loop.md` documents one format failure: translator-he added a meta line before its
  translation. Run B showed more of this (see [`results/evals-details.md`](results/evals-details.md)).
- `.gitignore` excludes `__pycache__/`, `*.py[cod]`, `.venv/` and `.env`.
