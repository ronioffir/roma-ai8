# Judges vs. human labels: version A

Source: `results/human.csv` (blind labels, joined by id) and `results/A.csv`. n = 10 labelled loops (0 unlabelled). Positive = meaning kept.

| Classifier | TP | FP | FN | TN | Accuracy | Precision | Recall |
|---|---|---|---|---|---|---|---|
| judge agent (meaning_preserved) | 1 | 0 | 2 | 7 | 0.80 | 1.00 | 0.33 |
| cosine_sim >= 0.85 | 2 | 3 | 1 | 4 | 0.60 | 0.40 | 0.67 |

![Confusion matrices](confusion.png)

**Agrees more with the humans:** judge agent (meaning_preserved).

## Disagreements with the human label

| id | text | noise | level | human | judge score | judge | cosine_sim | cosine says |
|---|---|---|---|---|---|---|---|---|
| 2 | t1 | char | 0.2 | kept | 3 | lost ✗ | 0.9889 | kept |
| 6 | t2 | none | 0.0 | lost | 3 | lost | 0.9396 | kept ✗ |
| 12 | t3 | char | 0.2 | kept | 3 | lost ✗ | 0.8472 | lost ✗ |
| 17 | t4 | char | 0.2 | lost | 2 | lost | 0.8901 | kept ✗ |
| 18 | t4 | char | 0.4 | lost | 2 | lost | 0.9005 | kept ✗ |
