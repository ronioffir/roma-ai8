# L08: Round-trip Translation Evaluation (EN → FR → HE → EN)

This project tests how much meaning survives a translation loop run by isolated Claude Code agents.
An English text goes to French, then to Hebrew, then back to English. Each translator sees only
the output of the step before it, so the final English is **blind**: it was written without
access to the original. A QA **judge** (Sonnet) then compares the final text with the original. It
uses string and embedding similarity and a 1–5 rubric that checks names, numbers, dates,
negations and invented content.

The field is psychology. Every name in the texts is fictitious. The work follows the classroom
stages 1–12 (slides 29–40 of *L08 Evals: Translation Loop*). The report is [`evals.md`](evals.md).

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
├── PRD.md                   Product requirements (written before the runs)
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
