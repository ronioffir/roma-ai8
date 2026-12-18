# Stage 8: The orchestrator run_loop.py, 20 loops (slide 36)

**Status:** slide original. The exact prompt typed in class was not recovered.

## Prompt to the agent

```text
Write run_loop.py (max 150 lines; split into modules
if needed). For --version A or B:
- prompts: versions\<V>\translator-fr|he|en.md and
  versions\judge.md
- grid: every texts\t*.txt x conditions
  [none 0, char 0.2, char 0.4, word 0.2, word 0.4],
  seed 42 (noise.py, applied before translator-fr only)
- each step = one call: claude -p --model haiku
  --system-prompt <prompt> --output-format json
  (text on stdin). Judge: --model sonnet, input =
  original + final + judge_tools.py metrics.
- 4 loops in parallel. Log EVERY intermediate text to
  runs\log-<V>.jsonl (system log).
- results\<V>.csv: text, noise, level, cosine_sim,
  levenshtein_sim, judge_score, meaning_preserved,
  input_tokens, output_tokens, cost_usd, seconds
Run it: uv run run_loop.py --version A
```

## Troubleshooting prompts on the slide

```text
Use 2 parallel workers and only t1, t2
Call claude via shutil.which("claude")
```

## What the repository shows

- `run_loop.py` has 150 lines. The isolated `claude -p` call was split out into `claude_cli.py`,
  which the prompt allows ("split into modules if needed").
- The CSV columns match the prompt exactly.
- Run A: `3575ad5f` with 71 calls and $0.1406. The `run_start` record in `runs/log-A.jsonl` holds
  every system prompt that was used.
- Two judge rows (t1 and t3, char 0.4) were rescored afterwards from the log with no new model
  calls, after the judge reply parser was fixed (`parse_json` takes the last valid JSON object).
  The prompt for that fix was not recovered.
