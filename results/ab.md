# A/B test: version A vs. version B

Source: `results/A.csv`, `results/B.csv`. Produced by `uv run ab_test.py`.

**H0:** version B is not better than version A (mean paired difference d = B − A ≤ 0).  
**H1:** version B is better (mean d > 0). One-sided test.

**Method:** pairs matched by (text, noise, level); n = 16 loops completed in both versions (refused and excluded: A = 3, B = 2). Paired permutation test with 10,000 random sign flips (numpy `default_rng(seed=0)`); p = (1 + #{flipped mean ≥ observed}) / (1 + 10,000). Effect size = mean(d) / sd(d) (sd with ddof = 1).

| Metric | mean A | mean B | mean diff (B − A) | sd diff | effect size | one-sided p | pairs better / same / worse |
|---|---|---|---|---|---|---|---|
| `judge_score` | 2.625 | 2.312 | -0.312 | 0.873 | -0.36 | 0.9362 | 1 / 12 / 3 |
| `cosine_sim` | 0.860 | 0.759 | -0.101 | 0.262 | -0.39 | 0.9731 | 5 / 0 / 11 |

**Conclusion:** Version B is not better than version A: on judge_score the mean paired difference is -0.312 with one-sided p = 0.9362 (≥ 0.05), so we cannot reject H0.

Caveat: n = 16 pairs, one seed and 4 texts, so the test has little power.
