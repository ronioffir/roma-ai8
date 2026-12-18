# Prompts

This folder documents the prompts behind the L08 classroom assignment (stages 1–12, slides 29–40 of
*L08 Evals: Translation Loop*) and the later cleanup session.

## Sources and status

| Label | Meaning |
|---|---|
| **Slide original** | Copied verbatim from the lecturer's slides (`L08-Evals-Translation-Loop_slides.html`), including the slide's line breaks. These are the prompts the class was told to paste into Claude Code. |
| **Repo original** | A prompt that is stored in this repository or its Git history and was actually used by a script or sub-agent (for example `versions/A/*.md`, or the judge prompt saved in `runs/log-*.jsonl`). |
| **Not recovered** | The prompt is known to exist but its text is not available. |

**Important:** The class work was done on a classroom computer, and no Claude Code transcript of
those sessions exists on this machine. So the exact text that was typed in class cannot be checked.
Every stage file gives the slide prompt verbatim and then lists what the repository shows was
actually used, including any deviation from the slide. **No prompt in this folder is
reconstructed.** If a text could not be recovered, it is listed as missing.

## Files

| File | Stage (slide) | Purpose of the prompt |
|---|---|---|
| [stage01-project-setup.md](stage01-project-setup.md) | 1 (29) | Create the project folders and download the embedding model in the background |
| [stage02-test-set.md](stage02-test-set.md) | 2 (30) | Write the 4-text test set (abstract, news, idioms, factual) |
| [stage03-translator-agents.md](stage03-translator-agents.md) | 3 (31) | Create the three Haiku translator sub-agents (version A) |
| [stage04-first-loop-context-leak.md](stage04-first-loop-context-leak.md) | 4 (32) | Run one blind loop on t1 and the same-session context-leak control |
| [stage05-noise.md](stage05-noise.md) | 5 (33) | Write `noise.py` (char and word noise, fixed seed) |
| [stage06-judge-tools.md](stage06-judge-tools.md) | 6 (34) | Write `judge_tools.py` (Levenshtein and cosine) and test it on ORIG/R1/R3 |
| [stage07-judge-agent.md](stage07-judge-agent.md) | 7 (35) | Create the Sonnet judge sub-agent and its rubric |
| [stage08-run-loop.md](stage08-run-loop.md) | 8 (36) | Write and run `run_loop.py` (20 loops, logs and CSV) |
| [stage09-plot.md](stage09-plot.md) | 9 (37) | Draw the quality-vs-noise graph `noise-A.png` |
| [stage10-human-labels-confusion.md](stage10-human-labels-confusion.md) | 10 (38) | Blind human labelling sheet and two confusion matrices |
| [stage11-version-b-ab-test.md](stage11-version-b-ab-test.md) | 11 (39) | Write version B, rerun the grid, and run the paired permutation test |
| [stage12-evals-report.md](stage12-evals-report.md) | 12 (40) | Write the one-page `evals.md` report |
| [cleanup-session.md](cleanup-session.md) | — | Prompts from the post-class review and cleanup session (verbatim) |

## Prompts that cannot be recovered

- The exact prompts typed in class for stages 1–12, if they differed from the slides. See the
  "Deviations" section in each stage file for the places where the repository shows they did.
- The prompts behind commit `6968218` ("Update judge, 2-panel plot, permutation ab_test, and
  confusion matrix"). That commit rewrote `versions/judge.md`, `plot.py`, `ab_test.py`,
  `confusion.py` and `results/human.csv`. Only the resulting files are available.
- The prompt that produced the first `evals.md` (commit `6e82136`) and version B's rule-list
  prompts (`versions/B/`). The resulting files are in the repo.
- Whether any of the slides' troubleshooting prompts (quoted in each stage file) were used in class.
