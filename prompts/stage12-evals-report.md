# Stage 12: Reflection: evals.md (slide 40)

**Status:** slide original. The exact prompt typed in class was not recovered.

## Prompt to the agent

```text
Write evals.md (Markdown) from our files:
1. Setup: agents, models, test set, noise grid
2. Results: table from A.csv/B.csv, noise-A.png,
   confusion.md, ab.md (link the files)
3. One sentence per metric: when does it lie?
4. 10/90 audit: tokens and cost of the product calls
   (translators) vs the testing calls (judge, reruns,
   B version), from the CSV files
5. Limits: only 4 texts, 10 human labels, 1 repeat
6. Next steps for the homework
Keep it under one page.
```

## What the repository shows

- The first `evals.md` (commit `6e82136`) ran to about 1,800 words and kept the old 17-label
  human comparison. In the cleanup session (see `cleanup-session.md`), it was rewritten into the
  six sections above, on one page. The longer analysis moved to `results/evals-details.md`.
- The slide also asks to upload the folder to a private GitHub repository shared by both partners.
  The remote is `github.com/ronioffir/roma-ai8`.
