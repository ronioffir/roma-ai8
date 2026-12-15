# L08 Evaluation Report: Round-trip Translation EN → FR → HE → EN

All numbers come from the files in this repo: `results/A.csv`, `results/B.csv`, `results/human.csv`,
`results/confusion.md`, `results/noise-A.png`, `runs/log-A.jsonl` (run `3575ad5f`),
`runs/log-B.jsonl` (run `a41f35ee`), and the output of `uv run ab_test.py`.

## 1. Setup

### Texts (`texts/`, psychology, fictitious names only)

| Text | Genre | Words | What it tests |
|---|---|---|---|
| t1 | Academic abstract (sleep and emotion regulation) | 94 | technical terms, hedging ("suggested", "partially") |
| t2 | News item (exam-anxiety program) | 90 | plain facts (e.g. "weekly") |
| t3 | Informal paragraph with 11 idioms (therapy) | 95 | idiomatic sense, informal negations |
| t4 | Factual report (memory study) | 85 | 2 names, a date, the numbers 120 / 65 / 18, negations "did not" / "never" |

### Pipeline (`run_loop.py`, `claude_cli.py`)

- **Isolated translators.** Each step is one `claude -p` call (Haiku) from an empty folder,
  with no tools, MCP servers, settings or saved session. It sees only its system prompt and the
  previous step's output, so the final English is **blind**.
- **Judge.** Sonnet with `versions/judge.md` receives the **clean** original, the final English and
  the `judge_tools.py` metrics, and returns a 1–5 score.
- **Logging.** Every intermediate text goes to `runs/log-<V>.jsonl`, and one row per loop to
  `results/<V>.csv`.
- **Grid.** 4 texts × 5 noise conditions = 20 loops per version, 4 run in parallel, seed 42.
- **Manual pilot.** A first loop on t1 was run with sub-agents before automation. It is in
  `runs/t1-loop.md` and compares the blind back-translation with one from a session that had seen
  the original (the context-leak control).

### Noise (`noise.py`, applied to the input of translator-fr only)

| Condition | Effect |
|---|---|
| none 0.0 | clean text |
| char 0.2 / 0.4 | 20% / 40% of letters get a keyboard-neighbour typo, are deleted, or are swapped with the next letter |
| word 0.2 / 0.4 | 20% / 40% of words are replaced by unrelated words (banana, violin, …) |

Digits and punctuation are never altered.

### Metrics

| Metric | Definition |
|---|---|
| `cosine_sim` | dot product of normalized `paraphrase-multilingual-MiniLM-L12-v2` embeddings (original vs. final) |
| `levenshtein_sim` | 1 − edit_distance / max(len) |
| `judge_score` | 1–5 rubric: 5 faithful · 4 minor drift · 3 partial loss · 2 major error (name, number, connective) · 1 meaning changed |
| `meaning_preserved` | `judge_score ≥ 4` (enforced in code, not taken from the judge's own flag) |

On a control pair, Levenshtein ranked a meaning-reversed sentence (0.76) *above* a correct
paraphrase (0.73), while cosine scored them 0.68 and 0.98. Levenshtein is therefore treated as a
surface measure only.

## 2. Version A findings (`results/A.csv`, `results/noise-A.png`)

The prompt is one line: *"Translate the text you receive from X to Y. Output only the translation."*

Judge score, with cosine_sim in brackets:

| | none | char 0.2 | char 0.4 | word 0.2 | word 0.4 |
|---|---|---|---|---|---|
| t1 | **5** (0.991) | 3 (0.989) | 3 (0.973) | 1 (0.694) | refused |
| t2 | 3 (0.940) | 3 (0.968) | 3 (0.942) | 1 (0.543) | refused |
| t3 | **4** (0.864) | 3 (0.847) | 3 (0.775) | 1 (0.696) | 1 (0.699) |
| t4 | **4** (0.989) | 2 (0.890) | 2 (0.901) | 1 (0.756) | refused |

- **Meaning preserved in 3 of 17 completed loops**, all of them no-noise runs (t1, t3, t4).
  Even with no noise, t2 changed a fact: "weekly" became "biweekly".
- **Character noise:** cosine barely moves (mean 0.946 → 0.924 → 0.898), but the judge drops
  from 4.0 to 2.75. The embedding misses real damage:
  - t3 gained a false fact ("under medication") and reversed "not out of the woods yet";
  - t4 lost both researchers' names, which the noise had already corrupted in the input;
  - t1 dropped its rumination finding.
- **Word noise:** every completed loop scored 1 and cosine fell to 0.54–0.76. The translators
  faithfully carried the nonsense words through, so the original meaning was lost.
- **Refusals:** 3 of 20 loops (t1, t2, t4 at word 0.4) were blocked at translator-fr with
  `API Error: … can't help with this … [bio]`, most likely a false positive on scrambled text. They
  are recorded as results, not worked around.
- **Output format:** a meta line leaked into a translation in t4 char 0.2 ("According to a
  translation of the text:"), and in the manual pilot (`runs/t1-loop.md`, "This is a Hebrew
  translation of the text:").
- **Judge parsing:** twice, Sonnet sent a broken JSON object and then a corrected one. The parser now
  takes the last valid object, and those two rows were rescored from the log without new model calls.

## 3. Human vs. judge (`results/human.csv`, `results/confusion.md`)

The 17 completed A loops were hand-labelled for `human_preserved`. Positive = meaning preserved.

| | human: preserved | human: not preserved |
|---|---|---|
| judge: preserved | TP = 3 | FP = 0 |
| judge: not preserved | FN = 1 | TN = 13 |

**Agreement 0.94 (16/17), precision 1.00, recall 0.75.**

- **No false positives:** the judge never passed a loop the human rejected.
- **One false negative, t1 char 0.2.** The judge gave 3 and noted "core findings are preserved", but
  marked down "study → review" and "reliance → effectiveness of reappraisal". The human judged these
  minor. The disagreement is about the rubric's 3/4 threshold, not a misreading.
- The human and the judge agreed that "weekly → biweekly" (t2) loses meaning.
- **Caveat:** precision rests on 3 positive calls and recall on 4 positive labels, so one label
  more or less moves these numbers a lot.

## 4. Version A vs. version B (`results/B.csv`, `uv run ab_test.py`)

Version B (`versions/B/`) adds explicit rules: exact names, numbers and dates; keep negations and
hedges; translate idioms by sense; fix obvious typos; Hebrew keeps names in Latin letters; no
commentary.

| Metric | A | B | Change (B − A) |
|---|---|---|---|
| Loops completed / refused | 17 / 3 | 18 / 2 | +1 |
| cosine_sim (paired, n = 16) | 0.860 | 0.759 | −0.101 |
| levenshtein_sim (paired) | 0.710 | 0.638 | −0.072 |
| judge_score (paired) | 2.625 | 2.312 | −0.312 |
| meaning_preserved (paired) | 19% | 12% | −6.2 points |
| Total cost | $0.1406 | $0.1678 | +19% |
| Output tokens per loop | 2,007 | 4,168 | +108% |
| Seconds per loop | 24.0 | 30.6 | +6.6 |

"Paired" means the 16 loops completed in both versions. Comparing judge scores loop by loop:
1 improved, 12 stayed the same, 3 got worse. The no-noise condition lost the most (judge
4.00 → 3.25, preserved rate 75% → 50%).

**Where B improved: t2 none, 3 → 4.** "Weekly" survived, where A had "biweekly". B's
"names in Latin letters" rule also fixed A's "Reinholt → Reinhold", and B got through 2 of the 3
loops that A had refused (t1 and t4 at word 0.4).

**Why B dropped overall.** The longer rule list made Haiku explain itself, mostly in the Hebrew step.
A simple check found 6 of 55 B translator outputs with commentary or the wrong script, against
3 of 51 in A:

| Loop | Judge A → B | What happened in B (from `runs/log-B.jsonl`) |
|---|---|---|
| t1 none | 5 → 3 | The Hebrew step began in Persian, then wrote "Wait — I need to stop and correct that…"; the English step translated that commentary too |
| t1 char 0.4 | 3 → 1 | The Hebrew step invented a `<system-reminder>` block and mixed Arabic and English; the English step replied "I don't see any Hebrew text" (cosine −0.05) |
| t4 none | 4 → 2 | A translation error, not commentary: Hebrew "יומיים" (daily, or "two days") was read back as "twice a week" |

B also produced about twice as many output tokens: longer replies, plus the extra commentary.
That explains the higher cost and latency even though B's prompts add only a few hundred input
tokens per call.

**Verdict: A is better than B.** The PRD criteria (judge score ≥ +0.3 and cosine not lower) are not
met. B's rules work for names and facts, but the prompt caused commentary in the output, which cost
more than the rules gained. Next step: a version C with a shorter Hebrew prompt ("write only in
Hebrew script, except names", with no rule list to narrate), plus a check in `run_loop.py` that
retries once when an output contains commentary or the wrong script.

## 5. Cost, tokens and runtime ("10/90" audit)

These totals cover the two automated runs, using the CSV sums and the per-step log entries.

| | A | B | Total |
|---|---|---|---|
| Loops (completed) | 20 (17) | 20 (18) | 40 (35) |
| `claude -p` calls | 71 | 75 | 146 |
| Input tokens* | 83,129 | 110,945 | 194,074 |
| Output tokens | 40,138 | 83,365 | 123,503 |
| Cost (USD) | $0.1406 | $0.1678 | **$0.3084** |
| Summed loop time | 479 s | 612 s | 1,091 s |
| Wall-clock time (4 parallel) | 128 s | 169 s | 297 s |

\*Input tokens include prompt-cache writes and reads.

**Where the money goes (the 10/90 view):**

| Step (model) | Share of calls (A / B) | Share of cost (A / B) |
|---|---|---|
| translator-fr, -he, -en (Haiku) | 76% / 76% | **20% / 33%** |
| judge (Sonnet) | 24% / 24% | **80% / 67%** |

- **About a quarter of the calls (the judge) costs two-thirds to four-fifths of the money.** The
  three Haiku translator calls per loop together cost $0.001–0.003.
- **Cost is spread evenly across loops.** The 10% most expensive loops (2 of 20) account for only
  15% (A) and 13% (B) of each run's cost, so no single text or condition is the problem.
- **Refused loops are nearly free** (about $0.00002 in A) because they stop at the first step.
- Almost all of B's +$0.027 comes from the translators ($0.028 → $0.055), not the judge
  (+$0.0003), which matches the doubled output tokens.

**Not included:** interactive Claude Code session usage, the manual sub-agent pilot
(`runs/t1-loop.md`), the one-off `judge` sub-agent check, and the one-time model downloads.

## 6. Limitations

- One seed (42) and 4 texts. Each condition has n ≤ 4, so per-condition differences are directional only.
- The judge is a single Sonnet call per loop. It is validated against one human on 17 loops.
- The noise is applied before translation, so name errors under character noise partly come from
  the input, not the translators.
- Refusals make the word 0.4 condition mostly empty in A (1 of 4 completed) and partly empty in B (2 of 4).
