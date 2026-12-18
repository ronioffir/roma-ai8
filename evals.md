# L08 Evals: Round-trip Translation Loop (EN → FR → HE → EN)

## 1. Setup
- **Agents:** three translator sub-agents (Haiku). Version A has a one-line prompt
  ([`versions/A/`](versions/A/)). A Sonnet judge gives a 1–5 score, and meaning counts as kept
  when the score is ≥ 4. Each step in [`run_loop.py`](run_loop.py) is an isolated `claude -p` call
  that sees only the previous output, so the final English is blind.
- **Test set:** 4 psychology texts with fictitious names, 85–95 words each
  ([`texts/`](texts/)): abstract, news item, idioms, and a factual text with names, numbers, a date
  and negations.
- **Noise grid:** none, char 0.2/0.4 and word 0.2/0.4, seed 42, applied to translator-fr's input
  only. That gives 20 loops per version. Every step is logged in
  [`runs/log-A.jsonl`](runs/log-A.jsonl) and [`runs/log-B.jsonl`](runs/log-B.jsonl).
- **Notes:** the scores come from the judge prompt saved in each log's `run_start`.
  [`versions/judge.md`](versions/judge.md) was edited after the runs. Version B
  ([`versions/B/`](versions/B/)) is a list of rules, not the slides' "silently list, then check"
  prompt.

## 2. Results
Mean over completed loops, from [`A.csv`](results/A.csv) and [`B.csv`](results/B.csv). The graph
is [`noise-A.png`](results/noise-A.png).

| Noise | A judge | A cosine | B judge | B cosine |
|---|---|---|---|---|
| none | 4.00 | 0.946 | 3.25 | 0.830 |
| char 0.2 | 2.75 | 0.924 | 2.75 | 0.910 |
| char 0.4 | 2.75 | 0.898 | 2.25 | 0.627 |
| word 0.2 | 1.00 | 0.672 | 1.00 | 0.668 |
| word 0.4 | 1.00 (n=1) | 0.699 | 1.00 (n=2) | 0.464 |

- Meaning was kept in A 3/17 and B 2/18 loops. At word 0.4 the model refused 3 loops in A and 2 in B.
- **Judge vs. humans** ([`confusion.md`](results/confusion.md), 10 blind labels): the judge
  scored acc 0.80, prec 1.00, rec 0.33; cosine ≥ 0.85 scored acc 0.60, prec 0.40, rec 0.67. The
  judge agrees more with the humans.
- **A/B** ([`ab.md`](results/ab.md), 16 pairs): judge 2.625 → 2.312 (effect −0.36, one-sided
  p = 0.936); cosine 0.860 → 0.759 (p = 0.973). **We cannot reject H0: version B is not proven
  better than A.** B's longer prompt made Haiku add commentary in the Hebrew step.

## 3. When does each metric lie?
- **Levenshtein:** when the wording changes but the meaning doesn't. It scored a reversed sentence
  (0.76) above a correct paraphrase (0.73).
- **cosine:** when one small item breaks the meaning. t2 kept 0.940 although "weekly" became
  "biweekly", and t4 lost both names at 0.89–0.90.
- **Judge:** at its 3/4 threshold. It rejected 2 loops that the humans kept (t1 and t3, char 0.2,
  both scored 3), and twice it returned broken JSON.

## 4. 10/90 audit (from the run logs)
| Calls | n | Tokens (in + out) | Cost |
|---|---|---|---|
| Product: A translators | 54 | 92,209 (29%) | $0.028 (**9%**) |
| Testing: A judge + all of B | 92 | 225,368 (71%) | $0.280 (**91%**) |

There were no paid reruns: two judge rows were rescored from the log.

## 5. Limits
4 texts and one repeat (seed 42), so n ≤ 4 per cell. Only 10 human labels (3 positive). The
word 0.4 cell is mostly refusals. Noise hits names before translation. One judge call per loop.

## 6. Next steps (homework)
More texts and repeats; ≥ 40 human labels; version C with a short Hebrew prompt and a retry on
commentary or wrong script; per-item (names, numbers, negations) columns in the CSV.

More detail: [`results/evals-details.md`](results/evals-details.md).
