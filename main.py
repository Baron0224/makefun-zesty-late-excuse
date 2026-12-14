#!/usr/bin/env python3
"""Entry for make.fun bounty: The Funniest One-Line Late Excuse.

Writes a single-sentence late excuse to /output/entry.txt.
Gate: UTF-8, 1-160 chars, single sentence.
Candidate drafting and scoring live in candidates.md.
"""

import os
import sys

# Polished winner from candidates.md: dropped "a toll of" (the verb
# "charged me one french fry" already implies the toll) and swapped
# "and" for "so" so the consequence lands in a single beat.
LINE = "Sorry I'm late — a pigeon charged me one french fry to cross the sidewalk, so I had to go buy one."

MIN_CHARS = 1
MAX_CHARS = 160

# Clichés the judges explicitly penalise, plus oversleep-entry words so the
# two entries stay clearly different jokes.
BANNED = ["dog", "traffic", "homework", "car broke", "alarm", "snooze", "overslept", "dream"]

# A late excuse must actually say it is about being late.
REQUIRED = ["late"]


def validate(text):
    """Return a list of problems with text; empty list means it passes."""
    problems = []
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        problems.append(f"length {len(text)} outside {MIN_CHARS}-{MAX_CHARS}")
    if "\n" in text or "\r" in text:
        problems.append("contains a newline")
    if text != text.strip():
        problems.append("has leading/trailing whitespace")
    if "  " in text:
        problems.append("contains a double space")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        problems.append("not encodable as UTF-8")
    terminators = sum(text.count(c) for c in ".!?")
    if terminators != 1 or not text.endswith("."):
        problems.append("not a single sentence ending in one period")
    lowered = text.lower()
    for word in BANNED:
        if word in lowered:
            problems.append(f"banned word present: {word!r}")
    for word in REQUIRED:
        if word not in lowered:
            problems.append(f"premise keyword missing: {word!r}")
    return problems


# Bad variants the validator must reject. Each one breaks a different rule:
# multi-sentence, banned cliché, missing premise, over-length, newline,
# empty, double space, and contamination from the oversleep entry.
BAD_VARIANTS = [
    "Sorry I'm late. Traffic was terrible this morning.",
    "Sorry I'm late because my dog ate my homework.",
    "A pigeon charged me one french fry to cross the sidewalk, so I had to go buy one.",
    "Sorry I'm late " + "x" * 200 + ".",
    "Sorry I'm late\nbecause reasons.",
    "",
    "Sorry I'm  late — a pigeon charged me one french fry.",
    "Sorry I'm late, I hit snooze in my dream.",
]


def self_test():
    """The chosen line must pass and every bad variant must be rejected."""
    if validate(LINE):
        return False
    return all(validate(bad) for bad in BAD_VARIANTS)


def main():
    if not self_test():
        print("SELF-TEST FAILED: validator accepted a bad variant or rejected the entry", file=sys.stderr)
        return 1

    problems = validate(LINE)
    if problems:
        print("VALIDATION FAILED:", "; ".join(problems), file=sys.stderr)
        return 1

    # The grader exports MAKEFUN_OUTPUT_DIR=/output; honour it when set
    # and fall back to /output so local runs behave identically.
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    expected = (LINE + "\n").encode("utf-8")
    with open(out_path, "wb") as f:
        f.write(expected)

    # Read back and verify byte-for-byte: two grader runs must produce
    # identical output, so a silent short write has to fail loudly here.
    with open(out_path, "rb") as f:
        actual = f.read()
    if actual != expected:
        print("WRITE VERIFICATION FAILED: file bytes differ from entry line", file=sys.stderr)
        return 1

    # The grader mounts /output owned by root (mode 0777): chmod on the
    # mount point itself can raise EPERM. Guard every chmod so a
    # permission quirk can never crash an otherwise good run.
    try:
        os.chmod(out_path, 0o644)
    except OSError:
        pass
    try:
        os.chmod(out_dir, 0o755)
    except OSError:
        pass

    print(LINE)
    print(f"chars: {len(LINE)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
