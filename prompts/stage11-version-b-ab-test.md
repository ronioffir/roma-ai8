# Stage 11: Version B and the null-hypothesis test ✅ (slide 39)

**Status:** slide original. Version B's agent prompts are repo originals. The prompt typed in class
to create them was not recovered.

## Prompt 1: version B and the run

```text
Create versions\B\translator-fr|he|en.md (same
directions). Each: ROLE: professional translator X->Y.
TASK: first, silently list every name, number, date
and negation in the text; translate; check that each
listed item survived. FORMAT: output only the final
translation, nothing else.
Then run: uv run run_loop.py --version B
```

## Prompt 2: the test

```text
Write ab_test.py: pair A.csv and B.csv by (text, noise,
level). H0: B is not better than A. Paired permutation
test on judge_score (and on cosine_sim): 10,000 random
sign flips, seed 0, one-sided p. Report mean A, mean B,
mean difference, p, effect size (mean diff / sd diff).
Write results\ab.md with H0 and ONE conclusion sentence.
```

## Troubleshooting prompt on the slide

```text
Add: Never print the list, only the translation
```

## What the repository shows

- **Deviation:** `versions/B/translator-*.md` is a role plus a list of rules (meaning, names,
  numbers and dates, negations, idioms, terms, imperfect input, output). It does **not** have the
  slide's "silently list every name, number, date and negation … check that each listed item
  survived" step. The files are the exact prompts used in run `a41f35ee`, which `run_start` in
  `runs/log-B.jsonl` confirms.
- `ab_test.py` and `results/ab.md` follow prompt 2: n = 16 pairs, judge_score p = 0.9362,
  cosine_sim p = 0.9731, so H0 is not rejected.
- `ab_test.py` was rewritten as a permutation test in commit `6968218`. The prompt for that
  revision was not recovered.
