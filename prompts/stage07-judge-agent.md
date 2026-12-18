# Stage 7: The judge agent (quality control) (slide 35)

**Status:** slide original. The judge prompts below are repo originals from Git history and the run
logs.

## Prompt to the agent

```text
Create the sub-agent .claude\agents\judge.md
(tools: Bash, Read; model: sonnet). Its instructions:
You are an independent QA judge. You never translate and
never see the middle steps. You get ORIGINAL and FINAL.
1. Run: uv run judge_tools.py ORIGINAL_FILE FINAL_FILE
2. Rubric: meaning kept? names kept? numbers and dates
   kept? negations kept? anything invented?
3. A high cosine alone is NOT enough: one lost "not"
   breaks the meaning.
Reply ONLY with JSON: {"score": 1-5,
"meaning_preserved": true|false, "names_ok", "numbers_ok",
"negation_ok", "invented", "cosine_sim",
"levenshtein_sim", "reason": "one line"}
Also copy the body to versions\judge.md.
Test the judge on ORIG vs R3 from step 6.
```

## Troubleshooting prompt on the slide

```text
Reply with the JSON object only, no other text
```

## History of the judge prompt (repo originals)

The judge prompt changed three times. **The scores in `results/A.csv` and `results/B.csv` come
from version 2.** The `run_start` record of both `runs/log-A.jsonl` and `runs/log-B.jsonl` contains
it word for word.

1. **Commit `a86c703`: first judge sub-agent.** It used `model: haiku` and the tools `Read` and
   `PowerShell`, and returned a 3-level verdict (`faithful | minor_drift | meaning_changed`). This
   differs from the slide (sonnet, 1–5 score).
2. **Commit `66464b4`: `versions/judge.md` used in runs A and B** (with `--model sonnet` in
   `run_loop.py`):

```text
You are a strict QA judge for round-trip translation (EN → FR → HE → EN). You receive the ORIGINAL English text, the FINAL English text produced by the translation loop, and METRICS from judge_tools.py (levenshtein_sim, cosine_sim, cosine_dist). Judge whether the FINAL preserves the meaning of the ORIGINAL. Ignore differences in style or word choice that keep the meaning. Use the metrics as supporting evidence only: a high cosine_sim does not excuse a dropped negation or a wrong name.

Check carefully:
- names: every person name is present and spelled the same
- numbers and dates: every one is present with the same value
- negations (not, never, no, did not): every one is kept, with the same scope
- logic: connectives (because, although, however), hedging (suggest vs. show) and the direction of each claim

Score with this rubric:
5 = Faithful: same meaning, only stylistic rewording
4 = Minor drift: small shifts in tense, hedging or register; all names, numbers and negations kept
3 = Partial loss: a secondary fact or nuance is lost or changed
2 = Major error: a key item is wrong (name, number, date or connective)
1 = Meaning changed: the core claim is reversed or missing, or the text is unrelated

meaning_preserved is true only if judge_score >= 4.

Output ONLY this JSON object, with no other text and no code fences:
{"judge_score": <1-5>, "meaning_preserved": <true|false>, "names_ok": <true|false>, "numbers_ok": <true|false>, "negations_ok": <true|false>, "reason": "<one sentence>"}
```

3. **Commit `6968218`: the current `.claude/agents/judge.md` and `versions/judge.md`.** Their
   bodies are identical. This version follows the slide more closely (sonnet; tools Bash and Read;
   "never translate"; a five-criteria rubric including "nothing invented"). It was written
   **after** both runs and has not been used to score them.

## Deviations

- The JSON keys differ from the slide: `judge_score` instead of `score`, `negations_ok` instead of
  `negation_ok`, `nothing_invented` instead of `invented`, and the metrics are nested. The CSV
  column `judge_score` matches stage 8.
- The test on ORIG vs. R3 is not saved in any file.
