# Stage 5: The noise injector noise.py (slide 33)

**Status:** slide original. The exact prompt typed in class was not recovered.

## Prompt to the agent

```text
Write noise.py (max 150 lines, standard library only):
- char_noise(text, level, seed): for a fraction `level`
  of the letters: replace with a keyboard neighbour,
  delete, or swap with the next letter (random choice).
- word_noise(text, level, seed): replace a fraction
  `level` of the words with random unrelated English
  words (e.g. banana, spaceship, violin...).
- Same seed -> same output. Keep punctuation.
- CLI: uv run noise.py FILE --type char|word
       --level 0.2 --seed 42
Demo on texts\t4.txt: print char 20%, char 40%,
word 20%, word 40%.
```

## Troubleshooting prompt on the slide

```text
Read and write all files as UTF-8
```

## What the repository shows

- `noise.py` has 115 lines and uses only the standard library. It also leaves digits unchanged.
- The demo output on t4 was not saved. The noisy inputs of every loop are in
  `runs/log-A.jsonl` (step `noisy_input`).
