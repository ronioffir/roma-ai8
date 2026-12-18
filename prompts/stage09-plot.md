# Stage 9: Quality-vs-noise graph ✅ (slide 37)

**Status:** slide original. The exact prompt typed in class was not recovered.

## Prompt to the agent

```text
Write plot.py and draw results\noise-A.png from
results\A.csv: two panels (char noise, word noise),
x = noise level 0-40%, y = score 0-1, three lines:
cosine_sim, levenshtein_sim, judge_score/5 (mean over
texts). Title, axis labels, legend. Then tell me in
2 sentences: which noise hurts more, and do the three
metrics agree?
```

## Troubleshooting prompt on the slide

```text
Print the first 5 rows of A.csv and the column names, then fix plot.py
```

## What the repository shows

- `plot.py` and `results/noise-A.png` (two panels, three lines, with "n = 1 of 4" marked where
  loops were refused). A copy is in `screenshots/stage09-noise-vs-quality-A.png`.
- The current `plot.py` was rewritten in commit `6968218` as a two-panel plot. The prompt for that
  revision was not recovered.
- The two-sentence answer was not saved on its own. Its content is in `evals.md` (sections 2 and 3).
