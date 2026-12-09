#!/usr/bin/env python3
"""Funniest "I'm Not a Robot" Proof Wins — one-line proof of humanity.

Writes a single sentence (at most 25 words) to /output/entry.txt,
validates the gate in code, and verifies the file by reading it back.
Pure Python standard library only.
"""

import os
import re

SENTENCE = (
    "I rehearse phone calls in the shower, nail every line, then answer "
    "the real one with a panicked hello and immediate regret."
)

OUTPUT_PATH = "/output/entry.txt"
MAX_WORDS = 25
MAX_CHARS = 250

_SENTENCE_END = re.compile(r"[.!?]$")
_MARKS = re.compile(r"[.!?]")


def build_report(text):
    """Run every gate check and return a (passed, report) pair.

    The gate is the sealed scorer's rule plus the brief's own limits:
    UTF-8, 1-250 characters, non-whitespace, one sentence, <=25 words.
    """
    stripped = text.strip()
    checks = {
        "non_empty": bool(stripped),
        "single_line": "\n" not in stripped and "\r" not in stripped,
        "no_double_space": "  " not in stripped,
        "one_sentence": (
            len(_MARKS.findall(stripped)) == 1
            and bool(_SENTENCE_END.search(stripped))
        ),
        "word_limit": len(stripped.split()) <= MAX_WORDS,
        "char_limit": 1 <= len(stripped) <= MAX_CHARS,
    }
    failed = [name for name, ok in checks.items() if not ok]
    report = {
        "chars": len(stripped),
        "words": len(stripped.split()),
        "checks": checks,
        "failed": failed,
    }
    return not failed, report


def main():
    entry = " ".join(SENTENCE.split())
    passed, report = build_report(entry)
    if not passed:
        raise SystemExit(f"gate failed: {report['failed']}")

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8", newline="") as handle:
        handle.write(entry)
    os.chmod(OUTPUT_PATH, 0o644)

    with open(OUTPUT_PATH, "rb") as handle:
        raw = handle.read()
    if raw.decode("utf-8") != entry:
        raise SystemExit("read-back mismatch")
    mode = os.stat(OUTPUT_PATH).st_mode & 0o777
    if mode != 0o644:
        raise SystemExit(f"output mode {oct(mode)}, expected 0o644")

    print(f"entry: {entry}")
    print(f"chars={report['chars']} words={report['words']} "
          f"bytes={len(raw)} mode={oct(mode)} -> {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
