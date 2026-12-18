# Stage 6: The semantic measuring tool judge_tools.py ✅ (slide 34)

**Status:** slide original. The exact prompt typed in class was not recovered.

## Prompt to the agent

```text
Write judge_tools.py (max 150 lines). Put its
dependencies in an inline "# /// script" block
(sentence-transformers, rapidfuzz) so "uv run" works.
- levenshtein_sim(a, b): 1 - distance / max(len)
- cosine_sim(a, b): embeddings from
  paraphrase-multilingual-MiniLM-L12-v2, normalized,
  dot product. cosine_dist = 1 - cosine_sim.
- CLI: uv run judge_tools.py FILE_A FILE_B
  -> prints JSON {levenshtein_sim, cosine_sim, cosine_dist}
Test it on these pairs and print a table:
ORIG = "Dr. Cohen did not approve the budget for 2025,
because the report arrived late."
R1 = "Dr. Cohen did not approve the 2025 budget because
the report came late."
R3 = "Dr. Kahn approved the budget for 2025, although
the report arrived late."
```

## What the repository shows

- `judge_tools.py` has 78 lines, with the inline `# /// script` block and the three functions.
- The checkpoint result is recorded only as text, in `PRD.md` and `evals.md`: Levenshtein
  0.73 (R1) vs. 0.76 (R3), cosine 0.98 (R1) vs. 0.68 (R3). The printed table itself was not saved.
