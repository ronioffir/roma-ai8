# Stage 3: Three translator sub-agents, version A (slide 31)

**Status:** slide original; the agent prompts themselves are repo originals.

## Prompt to the agent

```text
Create three Claude Code sub-agents in .claude\agents\
translator-fr.md : English -> French
translator-he.md : French  -> Hebrew
translator-en.md : Hebrew  -> English
Each file: YAML front matter with name, description,
"tools: Read" and "model: haiku".
Body = ONE line only (version A):
"Translate the text you receive from X to Y.
 Output only the translation."
Also copy the three bodies into versions\A\ (same file
names, body only) so a script can reuse them.
Show me the three files.
```

## Check inside Claude Code

```text
/agents
```

## Resulting agent prompts (repo original, version A)

These are the bodies of `.claude/agents/translator-*.md` and `versions/A/translator-*.md`. They are
identical, and `runs/log-A.jsonl` (`run_start`) confirms that they were used in run `3575ad5f`.

```text
Translate the text you receive from English to French. Output only the translation.
Translate the text you receive from French to Hebrew. Output only the translation.
Translate the text you receive from Hebrew to English. Output only the translation.
```

## Deviations

None in substance. The `description` fields are shorter than the slide's example ("Step 1 of the
translation loop" is missing).
