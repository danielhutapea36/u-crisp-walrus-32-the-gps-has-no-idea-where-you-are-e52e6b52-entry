#!/usr/bin/env python3
"""GPS one-liner for make.fun: "The GPS Has No Idea Where You Are".

The program writes exactly one joke -- a single line of dialogue spoken by
a GPS unit to a driver who is completely lost -- to ``entry.txt`` inside the
directory named by ``MAKEFUN_OUTPUT_DIR`` (default ``output``).

The joke: the unit tells the driver to turn around, then to turn around
again, and reports that this is excellent progress. The comedy is the
machine's calm, cheerful confidence while it is steering in circles: a
U-turn loop presented as a successful route. No "recalculating" gag -- the
judge's brief calls that one well-worn.

Gate (sealed scorer, from the kit's RULES.txt): the file must be UTF-8 text
of 1 to 200 characters, not only whitespace. This program also enforces a
single line with no control characters and no trailing newline, so the
submitted text is exactly the spoken line and nothing else.

Standard library only. Deterministic: every run writes the same bytes.
"""

import hashlib
import os
import sys

JOKE = "Turn around when possible. Then turn around again. We are making excellent progress."

MIN_CHARS = 1
MAX_CHARS = 200


def failures(text):
    """Return a list of gate violations for *text* (empty means it passes)."""
    problems = []
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        problems.append(
            "length %d chars, outside %d-%d" % (len(text), MIN_CHARS, MAX_CHARS)
        )
    if not text.strip():
        problems.append("text is only whitespace")
    if "\n" in text or "\r" in text:
        problems.append("text spans more than one line")
    if text != text.strip():
        problems.append("text has leading or trailing whitespace")
    if any(ord(ch) < 0x20 for ch in text):
        problems.append("text contains control characters")
    if not any(ch.isalpha() for ch in text):
        problems.append("text contains no letters")
    return problems


def emit(out_dir):
    """Write the joke to entry.txt and verify it byte for byte."""
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.txt")
    payload = JOKE.encode("utf-8")
    with open(target, "wb") as handle:
        handle.write(payload)
    with open(target, "rb") as handle:
        stored = handle.read()
    if stored != payload:
        raise SystemExit("read-back mismatch: entry.txt differs from the joke")
    decoded = stored.decode("utf-8")
    gate = failures(decoded)
    if gate:
        raise SystemExit("gate failed: " + "; ".join(gate))
    digest = hashlib.sha256(stored).hexdigest()
    print("wrote %s (%d chars, sha256 %s)" % (target, len(decoded), digest))
    return target


def selftest():
    """Exercise the gate on good and bad inputs; True when all behave."""
    cases = [
        (JOKE, True),
        ("x", True),
        ("y" * MAX_CHARS, True),
        ("", False),
        ("   ", False),
        ("z" * (MAX_CHARS + 1), False),
        ("two\nlines", False),
        ("tab\there", False),
        ("trailing space ", False),
        ("12345", False),
    ]
    passed = 0
    for text, should_pass in cases:
        ok = not failures(text)
        if ok == should_pass:
            passed += 1
        else:
            print("self-test mismatch for %r: gate=%s, expected pass=%s"
                  % (text[:30], ok, should_pass))
    print("self-test: %d/%d cases as expected" % (passed, len(cases)))
    return passed == len(cases)


def main(argv):
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    if "--self-test" in argv:
        return 0 if selftest() else 1
    if not selftest():
        return 1
    emit(out_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
