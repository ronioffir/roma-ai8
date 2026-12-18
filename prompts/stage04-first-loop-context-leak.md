# Stage 4: First loop and the context-leak experiment ✅ (slide 32)

**Status:** slide original. The exact prompts typed in class were not recovered.

## Prompt (a): blind loop through the sub-agents

```text
Run the translation loop on texts\t1.txt with sub-agents:
1. give the text to translator-fr
2. give ONLY its French output to translator-he
3. give ONLY the Hebrew output to translator-en
Never show the original to translator-he or translator-en.
Save runs\t1-loop.md with 4 sections: original, French,
Hebrew, final English (blind).
```

## Prompt (b): the same step in the same session

```text
Now translate the Hebrew version back to English YOURSELF,
in this session. Append it to runs\t1-loop.md as
"final English (same session)". Then list every
difference between the two finals and the original.
```

## Troubleshooting prompt on the slide

```text
Use the Agent tool with subagent_type translator-fr (then -he, -en)
```

## What the repository shows

- `runs/t1-loop.md` has the 5 versions (original, French, Hebrew, blind final and same-session
  final) and an 18-row difference table: the blind final differs in 17 places and the
  same-session final in 16.
- It records that translator-he added a meta line ("This is a Hebrew translation of the text:"),
  which was removed before the next step.
- No screenshot of the three separate sub-agent calls was saved.
