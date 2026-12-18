# Evaluation details (appendix to evals.md)

This appendix holds the longer analysis that was in the first version of [`evals.md`](../evals.md).
All numbers come from [`A.csv`](A.csv), [`B.csv`](B.csv), [`ab.md`](ab.md),
[`confusion.md`](confusion.md), [`../runs/log-A.jsonl`](../runs/log-A.jsonl) (run `3575ad5f`) and
[`../runs/log-B.jsonl`](../runs/log-B.jsonl) (run `a41f35ee`).

## 1. Version A per loop

Judge score, with cosine_sim in brackets:

| | none | char 0.2 | char 0.4 | word 0.2 | word 0.4 |
|---|---|---|---|---|---|
| t1 | **5** (0.991) | 3 (0.989) | 3 (0.973) | 1 (0.694) | refused |
| t2 | 3 (0.940) | 3 (0.968) | 3 (0.942) | 1 (0.543) | refused |
| t3 | **4** (0.864) | 3 (0.847) | 3 (0.775) | 1 (0.696) | 1 (0.699) |
| t4 | **4** (0.989) | 2 (0.890) | 2 (0.901) | 1 (0.756) | refused |

- **Meaning preserved in 3 of 17 completed loops**, all with no noise (t1, t3, t4). Even with no
  noise, t2 changed a fact: "weekly" became "biweekly".
- **Character noise:** mean cosine barely moves (0.946 → 0.924 → 0.898), but the judge drops from
  4.0 to 2.75. t3 at 0.4 gained a false fact ("under medication") and reversed "not out of the
  woods yet". t4 lost both researchers' names, which the noise had already corrupted in the input.
  t1 dropped its rumination finding.
- **Word noise:** every completed loop scored 1, with cosine 0.54–0.76. The translators carried
  the nonsense words through.
- **Refusals:** in A, 3 of 20 loops (t1, t2 and t4 at word 0.4) were blocked at translator-fr with
  `API Error: … can't help with this`. This is most likely a false positive on scrambled text. In
  B, 2 loops were blocked: t3 word 0.4 at translator-fr, and t2 word 0.4 at **translator-he**.
  Refusals are recorded as results, not worked around.
- **Output format:** a meta line leaked into a translation in t4 char 0.2 ("According to a
  translation of the text:") and in the manual pilot (`runs/t1-loop.md`).
- **Judge parsing:** twice, the judge sent a broken JSON object and then a corrected one. The
  parser now takes the last valid object, and those two rows (t1 and t3, char 0.4) were rescored
  from the log with no new model calls.

## 2. Version B in detail

Version B ([`../versions/B/`](../versions/B/)) adds explicit rules: exact names, numbers and
dates; keep negations and hedges; translate idioms by sense; fix obvious typos; in Hebrew, keep
names in Latin letters; no commentary. It does not include the slides' "silently list, then check"
step.

| Metric | A | B | B − A |
|---|---|---|---|
| Loops completed / refused | 17 / 3 | 18 / 2 | +1 |
| cosine_sim (paired, n = 16) | 0.860 | 0.759 | −0.101 |
| levenshtein_sim (paired) | 0.710 | 0.638 | −0.072 |
| judge_score (paired) | 2.625 | 2.312 | −0.312 |
| meaning_preserved (paired) | 18.75% | 12.5% | −6.25 points |
| Total cost | $0.1406 | $0.1678 | +19% |
| Output tokens per loop | 2,007 | 4,168 | +108% |
| Seconds per loop | 24.0 | 30.6 | +6.6 |

Loop by loop, the judge score improved in 1 pair, stayed the same in 12, and got worse in 3. The
no-noise condition lost the most (judge 4.00 → 3.25, preserved 75% → 50%).

- **Where B helped:** in t2 none (3 → 4) "weekly" survived. The Latin-letters rule fixed
  "Reinholt → Reinhold". B completed 2 of the 3 loops that A had refused (t1 and t4 at word 0.4).
- **Why B scored lower:** the longer rule list made Haiku explain itself, mostly in the Hebrew
  step. A simple check found 6 of 55 B translator outputs with commentary or the wrong script,
  against 3 of 51 in A. This check was done by hand and is not scripted.

| Loop | Judge A → B | What happened in B (from `log-B.jsonl`) |
|---|---|---|
| t1 none | 5 → 3 | The Hebrew step began in Persian, then wrote "Wait — I need to stop and correct that…". The English step translated that commentary too. |
| t1 char 0.4 | 3 → 1 | The Hebrew step invented a `<system-reminder>` block and mixed Arabic and English. The English step replied "I don't see any Hebrew text" (cosine −0.05). |
| t4 none | 4 → 2 | A translation error, not commentary: Hebrew "יומיים" (daily, or "two days") came back as "twice a week". |

**Statistics:** one-sided paired permutation test, H1: B > A ([`ab.md`](ab.md)). judge_score
p = 0.936 and cosine_sim p = 0.973, so H0 is not rejected. An exact sign-flip test **in the other
direction** (A > B) gives p = 0.125 for judge_score (only 4 of 16 pairs differ) and p = 0.027 for
cosine_sim. Most of the cosine difference comes from one loop, t1 char 0.4 (Δ = −1.02). Without
it, the mean cosine difference is −0.040. So the data show only that B is not better. They do not
show reliably that A is better.

## 3. Cost, tokens and runtime

| | A | B | Total |
|---|---|---|---|
| Loops (completed) | 20 (17) | 20 (18) | 40 (35) |
| `claude -p` calls | 71 | 75 | 146 |
| Input tokens* | 83,129 | 110,945 | 194,074 |
| Output tokens | 40,138 | 83,365 | 123,503 |
| Cost (USD) | $0.1406 | $0.1678 | $0.3084 |
| Summed loop time | 479 s | 612 s | 1,091 s |
| Wall-clock time (4 parallel) | 128 s | 169 s | 297 s |

\*Input tokens include prompt-cache writes and reads.

| Step (model) | Share of calls (A / B) | Share of cost (A / B) |
|---|---|---|
| Translators (Haiku) | 76% / 76% | 20% / 33% |
| Judge (Sonnet) | 24% / 24% | 80% / 67% |

- The 10% most expensive loops (2 of 20) account for only 15% (A) and 13% (B) of each run's cost.
- Refused loops cost almost nothing (about $0.00002 in A), because they stop at the first step.
- Almost all of B's extra $0.027 comes from the translators ($0.028 → $0.055), which matches the
  doubled output tokens.
- **Not included:** interactive Claude Code sessions, the manual sub-agent pilot, the one-off
  judge test, and model downloads.

## 4. History of the human labels

The first comparison (commit `61196a6`) used a non-blind sheet that labelled all 17 completed A
loops (agreement 0.94, recall 0.75). Commit `6968218` replaced it with the blind 10-row sheet that
slide 38 asks for. That sheet is the one in [`human.csv`](human.csv) and
[`confusion.md`](confusion.md). The two sheets differ on one loop: t3 char 0.2 was "not
preserved" in the old sheet and "kept" in the blind one. The old sheet is still in Git history.
