# PRD – Round-trip Translation Evaluation Loop

**Scope:** classroom stages 1–12 of *L08 Evals: Translation Loop* (slides 29–41). The homework
(slide 42 onward) is not part of this document.
**Status:** implemented and evaluated, 18 December 2026. The results are in [`evals.md`](evals.md).
Each section below separates what was **done** from **future improvements**.

## 1. Goal

Measure how faithfully meaning is preserved when a text is translated EN → FR → HE → EN by
isolated LLM sub-agents. Then find out:

- which kinds of content break first (names, numbers, negations, idioms, hedging);
- how input noise affects the result;
- whether a better prompt (version B) beats the baseline (version A).

The field is psychology. The test set has 4 texts (`texts/t1–t4`) in different genres.

## 2. System architecture

```
original EN ─► [noise] ─► translator-fr ─► FR ─► translator-he ─► HE ─► translator-en ─► final EN (blind)
     │                                                                                       │
     └────────────────────────────────────► judge ◄──────────────────────────────────────────┘
                                 (judge_tools.py metrics + 1–5 rubric)
```

- **Isolated agents (required).** Each translator sees **only** the previous step's output and
  never sees the original, so the final English is blind. In the manual pilot the translators are
  Claude Code sub-agents (`.claude/agents/`, model `haiku`). In the automated grid each step is a
  separate `claude -p` process (`claude_cli.py`) with no tools, settings or saved session.
- **Context leak (control condition).** The main session, which *has* seen the original, translates
  the Hebrew back to English itself ("same session"). Any similarity it gains over the blind run
  comes from the leak. In `runs/t1-loop.md`, the blind final differs from the original in 17
  places and the same-session final in 16.
- **Prompt versions.** The prompt bodies are stored in `versions/<V>/translator-*.md` and
  `versions/judge.md`, so scripts can swap them without editing the agents. Every run saves the
  exact prompts it used in the `run_start` record of `runs/log-<V>.jsonl`.
- **Output hygiene.** Each step's output must contain only the translation. Meta lines are a
  format violation. *Done:* violations were found in the pilot (removed by hand) and in the logs
  (counted by hand, see `results/evals-details.md`). *Future:* detect them in code and retry once.

## 3. Evaluation metrics

| Metric | Source | Definition | Detects |
|---|---|---|---|
| `levenshtein_sim` | `judge_tools.py` | 1 − edit_distance / max(len) | surface or wording change |
| `cosine_sim` | `judge_tools.py` | dot product of normalized MiniLM-L12 multilingual embeddings | semantic similarity |
| `cosine_dist` | `judge_tools.py` | 1 − cosine_sim | semantic drift |
| Item checks | judge | `names_ok`, `numbers_ok`, `negations_ok` per loop | critical factual errors |
| Judge score | judge (Sonnet) | 5-point rubric (below) | overall meaning fidelity |
| `meaning_preserved` | `run_loop.py` | `judge_score ≥ 4`, enforced in code | binary verdict |

Levenshtein similarity alone is misleading. On the control pair, a meaning-reversed sentence
scored *higher* (0.76) than a correct paraphrase (0.73), while cosine scored them 0.68 and 0.98.

**5-point judge rubric**

| Score | Label | Description |
|---|---|---|
| 5 | Faithful | Same meaning; only stylistic rewording |
| 4 | Minor drift | Small shifts (tense, hedging, register); all names, numbers and negations kept |
| 3 | Partial loss | A secondary fact or nuance is lost or changed (e.g. "disorders" → "conditions") |
| 2 | Major error | A key item is wrong: name, number, date or connective |
| 1 | Meaning changed | Core claim reversed or missing (e.g. a dropped negation) |

**Judge implementation (done).** The judge returns the 1–5 score and the item checks as one JSON
object. The judge prompt went through three versions (see `prompts/stage07-judge-agent.md`):

1. A first sub-agent with a 3-level verdict.
2. The 1–5 rubric prompt that scored **both runs A and B**.
3. The current `versions/judge.md` and `.claude/agents/judge.md`, which add the "nothing
   invented" criterion and follow slide 35 more closely. It was written after the runs and has not
   scored them.

The item checks are saved only in the logs, not in the CSV.

## 4. Noise injection conditions

The noise is applied to the **original English** before translator-fr, with `noise.py` and seed 42:

| Condition | Command |
|---|---|
| clean | — |
| char 20% / 40% | `--type char --level 0.2` / `0.4` |
| word 20% / 40% | `--type word --level 0.2` / `0.4` |

That gives 5 conditions × 4 texts = 20 loops per prompt version. The judge always compares
against the **clean** original. Noise never touches digits or punctuation, so a lost number means
the translators dropped it. *Done:* both versions ran the full grid. The model refused some loops
at word 40% (3 in A, 2 in B), and these are recorded as results.

## 5. Implemented evaluation process

1. **Automated grid** (`run_loop.py`, stage 8). 4 loops run in parallel. Every intermediate text,
   token count and cost goes to `runs/log-<V>.jsonl`, and one row per loop goes to
   `results/<V>.csv`.
2. **Sensitivity plot** (`plot.py`, stage 9). `results/noise-A.png` shows cosine_sim,
   levenshtein_sim and judge_score/5 against char and word noise.
3. **Human labelling** (`confusion.py --template`, stage 10). 10 completed A loops (seed 1, spread
   over the noise levels) were labelled blind in `results/human.csv` (`human_kept`), without seeing
   any score. A first, non-blind sheet with 17 labels was replaced by this one and remains in Git
   history.
4. **Confusion matrices** (`confusion.py`, stage 10). Two classifiers are compared with the human
   labels (positive = meaning kept), in `results/confusion.md` and `.png`. The judge's
   `meaning_preserved` scores acc 0.80, precision 1.00, recall 0.33. `cosine_sim ≥ 0.85` scores acc
   0.60, precision 0.40, recall 0.67.
5. **A/B test** (`ab_test.py`, stage 11). Loops are paired by (text, noise, level), and only loops
   completed in both versions count (n = 16). The test is a one-sided paired permutation test with
   10,000 sign flips (seed 0). H0: B is not better than A. The result is in `results/ab.md`.
6. **Report and cost audit** (stage 12). `evals.md` gives the results on one page and includes the
   10/90 audit: product calls (A translators) are 9% of the cost, and testing calls (judge and
   version B) are 91%.

## 6. A/B test

- **A (baseline):** a one-line prompt, "Translate the text you receive from X to Y. Output only
  the translation."
- **B (as run):** a role plus explicit rules: keep names, numbers, dates and negations exactly;
  keep hedging; translate idioms by meaning; fix obvious typos; never add commentary. It does not
  include slide 39's "silently list every item, then check" step.
- **Controls:** same texts, noise conditions, seed, models and judge for A and B. Every step is
  isolated.
- **B wins if,** over the 20 loops:
  1. the mean judge score is higher by ≥ 0.3, and
  2. item preservation is ≥ A's in every category, and
  3. the mean `cosine_sim` is not lower, and
  4. B has no more format violations than A.

  If the results are mixed, report them per genre and per noise condition; there is no overall winner.
- **Statistical test (added in slide 39):** the paired permutation test must reject H0 (one-sided
  p < 0.05) before B can be called better.

**Outcome (done):**
- Criterion 1 is not met: the judge score is −0.31 (2.625 → 2.312).
- Criterion 3 is not met: cosine is −0.10 (0.860 → 0.759).
- The statistical test does not reject H0: p = 0.936 for judge_score and 0.973 for cosine_sim.
- Criterion 4 by hand count: B had 6 of 55 translator outputs with commentary or the wrong script,
  against 3 of 51 in A, so it is not met either.
- Criterion 2 was not measured systematically (see section 8).

**Conclusion:** version B is not proven better than A. The data do not show reliably that A is
better either.

## 7. Deliverables

| Deliverable | Status |
|---|---|
| Translator and judge agents (`.claude/agents/`, `versions/`) | ✅ Done |
| `noise.py`, `judge_tools.py`, `run_loop.py`, `claude_cli.py` | ✅ Done |
| Manual pilot with the context-leak control (`runs/t1-loop.md`) | ✅ Done |
| Logs and per-loop results (`runs/log-A/B.jsonl`, `results/A.csv`, `B.csv`) | ✅ Done. The planned per-loop files `runs/<text>-<cond>-<V>.md` were replaced by the JSONL logs, which hold the same content (clean and noisy original, FR, HE, final EN, judge reply). |
| Plot: quality vs. noise (`results/noise-A.png`) | ✅ Done |
| Human labels and confusion matrices (`results/human.csv`, `confusion.md/.png`) | ✅ Done. Judge vs. blind human labels (slide 38), not vs. planted-error control pairs. |
| A/B test (`ab_test.py`, `results/ab.md`) | ✅ Done |
| `evals.md` (one page) and `results/evals-details.md` | ✅ Done |
| Prompts and visual evidence (`prompts/`, `screenshots/`) | ✅ Done. Classroom terminal screenshots were not available. |
| Plots: A vs. B per genre; item preservation per category | ⏳ Future (section 8) |

## 8. Future improvements (not done, within this experiment)

- Save the judge's item checks (`names_ok`, `numbers_ok`, `negations_ok`) and a format-violation
  flag as CSV columns. These would allow criteria 2 and 4 and the item-preservation plot to be
  scored in code. The data can be read from the existing logs without new model calls.
- Plot A vs. B per genre and per noise condition (`noise-B.png`).
- A version C translator prompt that is short in the Hebrew step, plus a retry when an output
  contains commentary or the wrong script.
- Rescore both runs with the current judge prompt, so that every score uses one judge version.

## 9. Out of scope

- The homework (slides 42 onward): a larger test set, more repeats, ≥ 40 human labels, and the
  "catch the fake" game.
- Language pairs other than EN/FR/HE.
- Models other than `haiku` for the translators.
- Real or private data. All names are fictitious.
