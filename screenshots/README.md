# Screenshots and visual evidence

Only real, generated images are kept here. Nothing in this folder was recreated or mocked up.

## Available

| File | Stage (slide) | What it shows | Source |
|---|---|---|---|
| [stage09-noise-vs-quality-A.png](stage09-noise-vs-quality-A.png) | 9 (37) | Version A: cosine_sim, levenshtein_sim and judge_score/5 vs. char and word noise | Byte-identical copy of `results/noise-A.png` (`uv run plot.py --version A`) |
| [stage10-confusion-matrices-A.png](stage10-confusion-matrices-A.png) | 10 (38) | Judge agent and cosine_sim ≥ 0.85 vs. 10 blind human labels | Byte-identical copy of `results/confusion.png` (`uv run confusion.py`) |

Both files were checked: valid PNGs (1500×690 and 1350×630) with intact chunk checksums. Their
content matches `results/A.csv` and `results/confusion.md`.

![Stage 9: quality vs. noise, version A](stage09-noise-vs-quality-A.png)

![Stage 10: judges vs. human labels](stage10-confusion-matrices-A.png)

## Not available

The class work ran on a classroom computer. No screenshots of it were found on this machine or in
the repository. The slides list these checkpoints, which have **no** screenshot:

- Stage 1: model download finished (`MODEL READY`).
- Stage 3: `/agents` listing the three translators.
- Stage 4 ✅: the three separate sub-agent calls of the first loop.
- Stage 5: the noise demo on t4.
- Stage 6 ✅: the ORIG/R1/R3 metrics table (0.73/0.76, 0.98/0.68). The values are recorded as text only.
- Stage 7: the judge's test on ORIG vs. R3.
- Stage 8: the terminal output of `run_loop.py --version A` and `--version B`.
- Stage 11 ✅: the terminal output of `ab_test.py`. Its full output is saved as `results/ab.md`.

The run outputs (every intermediate text, tokens, cost and timing) are in `runs/log-A.jsonl` and
`runs/log-B.jsonl`. No plot was made for version B (`noise-B.png`); the classroom stages do not
require one.
