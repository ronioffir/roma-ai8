# Stage 2: Test set of four texts (slide 30)

**Status:** slide original. The exact prompt typed in class was not recovered.

## Prompt to the agent (terminal 1)

```text
Create a small test set for a translation evaluation.
Our field is: PSYCHOLOGY   (change to your own field)
Write 4 short English texts, 60-100 words each, into
texts\t1.txt .. texts\t4.txt:
t1 - an academic abstract
t2 - a short news item
t3 - an idiom-rich, informal paragraph
t4 - a factual text with at least 2 person names,
     2 numbers, 1 date and 1 negation ("did not", "never")
Use fictitious names only. No real private data.
Then print a table: file, genre, word count, and the
names/numbers/negations each text contains.
```

## Troubleshooting prompt on the slide

```text
Shorten each text to 60-100 words, keep the hard cases
```

## What the repository shows

- `texts/t1.txt`–`t4.txt` exist with 94, 90, 95 and 85 words. The field is psychology.
- t4 has 2 names (Elena Marwick, Tomas Reinholt), the numbers 120, 65 and 18, the date
  14 March 2024, and the negations "did not" and "never".
- The table that the prompt asks for was not saved to a file. The same information is in
  `evals.md` (section 1).
