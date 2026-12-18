# Stage 1: Project folder and embedding model download (slide 29)

**Status:** slide original. This stage has terminal commands, not an agent prompt. It is not
known whether the exact commands typed in class matched them.

## Terminal 1 (PowerShell 7): folders, then start Claude Code

```text
mkdir ~\AI-Course\L08\texts, ~\AI-Course\L08\runs, ~\AI-Course\L08\results
mkdir ~\AI-Course\L08\.claude\agents
cd ~\AI-Course\L08
claude
```

## Terminal 2: download the embedding model in the background

```text
uv run --with sentence-transformers python -c "from sentence_transformers import SentenceTransformer as S; S('paraphrase-multilingual-MiniLM-L12-v2'); print('MODEL READY')"
```

## Troubleshooting tip on the slide

- `uv` not recognized → `winget install astral-sh.uv`, then open a new terminal.

## What the repository shows

- The folders `texts/`, `runs/`, `results/` and `.claude/agents/` exist.
- The class used Windows paths (`~\AI-Course\L08`). This repository is `roma-ai8`, not `L08`.
- The first committed judge agent (commit `a86c703`) lists the `PowerShell` tool, which confirms
  that the class work ran on Windows.
