# L08 – Round-trip Translation Evaluation (EN → FR → HE → EN)

This project tests how much meaning survives a translation loop that is run by isolated Claude Code
sub-agents. An English text goes to French, then to Hebrew, then back to English. Each translator
sees only the output of the step before it, so the final English is **blind**: it was written
without access to the original. A QA **judge** then compares the final text with the original. It
uses string and embedding similarity and checks that names, numbers and negations survived.

The field is psychology. Every name in the texts is fictitious.

## Folder structure

```
L08/
├── .claude/agents/          Claude Code sub-agents (model: haiku)
│   ├── translator-fr.md     English → French
│   ├── translator-he.md     French  → Hebrew
│   ├── translator-en.md     Hebrew  → English
│   └── judge.md             QA judge: runs judge_tools.py and checks names, numbers and negations
├── versions/A/              Prompt version A: the agent bodies only (one line each), for scripts
├── texts/                   Test set, 60–100 words each
│   ├── t1.txt               academic abstract
│   ├── t2.txt               short news item
│   ├── t3.txt               idiom-rich, informal paragraph
│   └── t4.txt               factual text: 2 names, numbers, 1 date, 2 negations
├── runs/
│   └── t1-loop.md           t1 loop: original, French, Hebrew, blind EN, same-session EN, differences
├── noise.py                 Character- and word-level noise injection (standard library only)
├── judge_tools.py           Levenshtein and cosine similarity (CLI + importable functions)
├── README.md
└── PRD.md                   Product requirements
```

## Prerequisites

- **Python 3.9+**
- **uv**, which runs the scripts and reads their inline `# /// script` dependency blocks.
  Install it with `pip install uv` or see https://docs.astral.sh/uv/.
- **Claude Code**. It loads the sub-agents from `.claude/agents/`; start a new session after you
  add or edit an agent.
- On the first run, `judge_tools.py` downloads
  `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (about 470 MB) from Hugging Face.

## Commands

### noise.py: inject noise

```
uv run noise.py FILE --type char|word --level 0.2 --seed 42
```

| Option | Meaning |
|---|---|
| `--type char` | For a `level` fraction of the letters: swap in a keyboard neighbour, delete the letter, or swap it with the next letter |
| `--type word` | Replace a `level` fraction of the words with random unrelated words (banana, violin, …) |
| `--level` | Fraction from 0 to 1 (default 0.2) |
| `--seed` | The same seed always gives the same output (default 42) |

Punctuation, digits and spacing are never changed. Examples:

```
uv run noise.py texts\t4.txt --type char --level 0.2 --seed 42
uv run noise.py texts\t4.txt --type word --level 0.4 --seed 42 > noisy.txt
```

### judge_tools.py: similarity scores

```
uv run judge_tools.py FILE_A FILE_B
# → {"levenshtein_sim": 0.7595, "cosine_sim": 0.6845, "cosine_dist": 0.3155}
```

The functions can also be imported: `levenshtein_sim(a, b)`, `cosine_sim(a, b)`, `cosine_dist(a, b)`, `compare(a, b)`.

### Translation loop and judge (Claude Code)

Ask Claude Code, for example:

```
Run the translation loop on texts\t2.txt with sub-agents translator-fr → translator-he → translator-en,
passing ONLY the previous output to each step. Save runs\t2-loop.md.
Use the judge sub-agent to evaluate texts\t2.txt against the final English.
```

### Eval scripts (planned, not yet in this repo)

These names are proposed and will be finalized when the scripts are added:

```
uv run run_loop.py --texts texts --version A --noise char:0.2 --seed 42   # automated loop
uv run evaluate.py --runs runs --out evals.md                              # metrics, confusion matrix, plots
```

## Notes

- `runs/t1-loop.md` documents one observed failure: in version A, translator-he added a meta line
  before its translation. Pipelines should check that each step's output is only the translation.
- `.gitignore` excludes `__pycache__/`, `.venv/` and `.env`.
