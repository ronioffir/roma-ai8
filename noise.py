# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Add character- or word-level noise to a text (standard library only).

Usage: uv run noise.py FILE --type char|word --level 0.2 --seed 42
"""
import argparse
import random
import re

ROWS = ["qwertyuiop", "asdfghjkl", "zxcvbnm"]

# Build a map of the QWERTY neighbours of each letter (same row and adjacent rows).
NEIGHBOURS = {}
for r, row in enumerate(ROWS):
    for c, ch in enumerate(row):
        near = set()
        for dr in (-1, 0, 1):
            rr = r + dr
            if 0 <= rr < len(ROWS):
                for dc in (-1, 0, 1):
                    cc = c + dc
                    if 0 <= cc < len(ROWS[rr]) and (dr, dc) != (0, 0):
                        near.add(ROWS[rr][cc])
        NEIGHBOURS[ch] = sorted(near)

RANDOM_WORDS = [
    "banana", "spaceship", "violin", "pebble", "umbrella", "volcano",
    "giraffe", "teapot", "lantern", "cactus", "saxophone", "pancake",
    "glacier", "marble", "trumpet", "walrus", "pineapple", "submarine",
    "kettle", "comet", "harbor", "pillow", "tornado", "cucumber",
    "dragonfly", "accordion", "meadow", "rocket", "sandal", "lobster",
]

WORD_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")


def _match_case(word, template):
    """Give `word` the capitalisation pattern of `template`."""
    if template.isupper() and len(template) > 1:
        return word.upper()
    if template[0].isupper():
        return word.capitalize()
    return word


def char_noise(text, level, seed):
    """Corrupt a fraction `level` of the letters.

    Each chosen letter is replaced with a keyboard neighbour, deleted, or
    swapped with the next letter (chosen at random). Non-letters are
    never chosen, so punctuation, digits and spaces are kept.
    """
    rng = random.Random(seed)
    chars = list(text)
    letters = [i for i, ch in enumerate(chars) if ch.isalpha()]
    k = round(level * len(letters))
    targets = sorted(rng.sample(letters, k), reverse=True)  # right-to-left keeps indices valid
    for i in targets:
        if i >= len(chars) or not chars[i].isalpha():
            continue
        op = rng.choice(("replace", "delete", "swap"))
        ch = chars[i]
        if op == "replace" and ch.lower() in NEIGHBOURS:
            new = rng.choice(NEIGHBOURS[ch.lower()])
            chars[i] = new.upper() if ch.isupper() else new
        elif op == "delete":
            del chars[i]
        elif op == "swap" and i + 1 < len(chars) and chars[i + 1].isalpha():
            chars[i], chars[i + 1] = chars[i + 1], chars[i]
        # A non-ASCII letter for "replace", or a swap at a word end, leaves the letter as it is.
    return "".join(chars)


def word_noise(text, level, seed):
    """Replace a fraction `level` of the words with random unrelated words.

    Words are alphabetic tokens. Numbers, punctuation and spacing are kept,
    and the replacement takes on the original word's capitalisation.
    """
    rng = random.Random(seed)
    matches = list(WORD_RE.finditer(text))
    k = round(level * len(matches))
    chosen = set(rng.sample(range(len(matches)), k))
    out, pos = [], 0
    for idx, m in enumerate(matches):
        out.append(text[pos:m.start()])
        if idx in chosen:
            out.append(_match_case(rng.choice(RANDOM_WORDS), m.group()))
        else:
            out.append(m.group())
        pos = m.end()
    out.append(text[pos:])
    return "".join(out)


def main():
    p = argparse.ArgumentParser(description="Add noise to a text file.")
    p.add_argument("file")
    p.add_argument("--type", choices=("char", "word"), default="char")
    p.add_argument("--level", type=float, default=0.2)
    p.add_argument("--seed", type=int, default=42)
    a = p.parse_args()
    if not 0.0 <= a.level <= 1.0:
        p.error("--level must be between 0 and 1")
    with open(a.file, encoding="utf-8") as f:
        text = f.read()
    fn = char_noise if a.type == "char" else word_noise
    print(fn(text, a.level, a.seed), end="")


if __name__ == "__main__":
    main()
