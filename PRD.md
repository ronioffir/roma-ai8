# PRD – Round-trip Translation Evaluation Loop

## 1. Goal

Measure how faithfully meaning is preserved when a text is translated EN → FR → HE → EN by
isolated LLM sub-agents. Then find out:

- which kinds of content break first (names, numbers, negations, idioms, hedging);
- how input noise affects the result;
- whether a better prompt (version B) beats the baseline (version A).

The field is psychology. The test set has 4 texts (`texts/t1–t4`) in different genres.

## 2. System architecture

```
original EN ─► translator-fr ─► FR ─► translator-he ─► HE ─► translator-en ─► final EN (blind)
     │                                                                              │
     └──────────────────────────────► judge ◄───────────────────────────────────────┘
                              (judge_tools.py + item checks)
```

- **Isolated sub-agents (required).** Each translator is a separate Claude Code sub-agent
  (`.claude/agents/`, model `haiku`, tool `Read`). It receives **only** the previous step's output
  and never sees the original, so the final English is blind.
- **Context leak (control condition).** The main session, which *has* seen the original, translates
  the Hebrew back to English itself ("same session"). Any similarity it gains over the blind run
  comes from the leak, not from translation quality. In `runs/t1-loop.md`, the blind final differs
  from the original in 17 places and the same-session final in 16.
- **Prompt versions.** The prompt bodies are stored in `versions/<V>/translator-*.md`, so scripts
  can swap them without editing the agents.
- **Output hygiene.** Each step's output must contain only the translation. Meta lines (as seen
  from translator-he in the t1 run) are logged as format violations and removed before the next step.

## 3. Evaluation metrics

| Metric | Source | Definition | Detects |
|---|---|---|---|
| `levenshtein_sim` | `judge_tools.py` | 1 − edit_distance / max(len) | surface or wording change |
| `cosine_sim` | `judge_tools.py` | dot product of normalized MiniLM-L12 multilingual embeddings | semantic similarity |
| `cosine_dist` | `judge_tools.py` | 1 − cosine_sim | semantic drift |
| Item preservation | `judge` agent | share of names, numbers/dates and negations kept | critical factual errors |
| Judge score | `judge` agent | 5-point rubric (below) | overall meaning fidelity |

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

The current `judge.md` returns a 3-level verdict (`faithful | minor_drift | meaning_changed`).
It must be extended to output this 1–5 score.

## 4. Noise injection conditions

The noise is applied to the **original English** before the loop with `noise.py`, using seed 42
everywhere:

| Condition | Command |
|---|---|
| clean | — |
| char 20% / 40% | `--type char --level 0.2` / `0.4` |
| word 20% / 40% | `--type word --level 0.2` / `0.4` |

That gives 5 conditions × 4 texts = 20 loops per prompt version. The judge always compares
against the **clean** original. Noise never touches digits or punctuation, so losing a number
means the translators dropped it.

## 5. A/B test

- **A (baseline, exists):** a one-line prompt, "Translate the text you receive from X to Y.
  Output only the translation."
- **B (to be written):** an expanded prompt, for example: keep names, numbers, dates and
  negations exactly; keep hedging; translate idioms by meaning; never add commentary.
- **Controls:** same texts, noise conditions, seeds, model (`haiku`) and judge for A and B.
  Isolated sub-agents only.
- **B wins if,** over the 20 loops:
  1. the mean judge score is higher by ≥ 0.3, and
  2. item preservation is ≥ A's in every category, and
  3. the mean `cosine_sim` is not lower, and
  4. B has no more format violations than A.

  If the results are mixed, report them per genre and per noise condition; there is no overall winner.

## 6. Deliverables

| Deliverable | Content |
|---|---|
| `runs/<text>-<cond>-<V>.md` | Per loop: original (clean and noisy), FR, HE, final EN, judge JSON |
| `evals.md` | Results table (text × condition × version: metrics, item preservation, judge score), A/B decision, notable failures |
| Confusion matrix | Judge verdict (preserved / changed) vs ground truth on labelled control pairs (paraphrases vs planted errors, like R1 vs R3) |
| Plots | `cosine_sim` and judge score vs noise level (char vs word); A vs B per genre; item preservation per category |

## 7. Out of scope

- Human evaluation, or language pairs other than EN/FR/HE.
- Models other than `haiku` for the translators.
- Real or private data. All names are fictitious.
