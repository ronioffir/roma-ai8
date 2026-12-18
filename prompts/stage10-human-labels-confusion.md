# Stage 10: Human labels and confusion matrices ✅ (slide 38)

**Status:** slide original. The exact prompts typed in class were not recovered.

## Prompt 1: blind labelling sheet

```text
Pick 10 rows of results\A.csv (seed 1, mix of noise
levels). Write results\human.csv with columns:
id, original, final, human_kept   (human_kept empty).
Do NOT include any score or judge column.
```

## Prompt 2: the matrices

```text
Write confusion.py: join human.csv with A.csv by id.
Positive = meaning kept. Two confusion matrices vs the
human label: (1) judge meaning_preserved, (2) cosine_sim
>= 0.85. For each: TP, FP, FN, TN, accuracy, precision,
recall. Save results\confusion.md + confusion.png.
Which judge agrees more with the humans?
```

## Troubleshooting prompt on the slide

```text
Pick rows so that at least 4 come from 40% noise
```

## What the repository shows

- `confusion.py --template` writes the blind sheet, and `confusion.py` writes
  `results/confusion.md` and `results/confusion.png`. Both follow this prompt.
- `results/human.csv` has 10 labelled rows. Judge: acc 0.80, prec 1.00, rec 0.33.
  cosine ≥ 0.85: acc 0.60, prec 0.40, rec 0.67.
- **History:** the first version (commit `61196a6`) labelled all 17 completed loops in a
  non-blind sheet (`human_preserved` column). Commit `6968218` replaced it with the 10-row blind
  sheet that the slide asks for. The old sheet remains in Git history. The prompt for the rewrite
  was not recovered.
- The id → condition key is printed to the terminal only, by design, and was not saved.
