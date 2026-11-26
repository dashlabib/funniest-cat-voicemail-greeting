#!/usr/bin/env python3
"""Funniest Cat Voicemail Greeting — make.fun bounty entry.

Writes one voicemail greeting, as recorded by a cat, to /output/entry.txt.

The bounty gate: the file must be UTF-8 text of 1 to 120 characters, not
only whitespace, holding a single line. This program validates exactly
that before it writes, and writes the same bytes on every run.

Standard library only. No network, no randomness, no clock.
"""

import argparse
import hashlib
import os
import sys
import tempfile

# The greeting, written for this bounty: Miso the cat, first person,
# voicemail framing up front, two cat-specific jokes (the box the phone
# came in; knocking things off the shelf at 4 a.m.), punch at the end.
# 119 characters — inside the 120-character gate.
GREETING = (
    "You've reached Miso. I'm napping in the box your phone came in. "
    "Leave a message \u2014 I'll knock it off the shelf at 4 a.m."
)

MAX_CHARS = 120
OUTPUT_PATH = "/output/entry.txt"


def validate(text):
    """Check the bounty gate on the greeting text. Raises ValueError."""
    if not isinstance(text, str):
        raise ValueError("entry must be text")
    if not (1 <= len(text) <= MAX_CHARS):
        raise ValueError(
            "entry must be 1 to %d characters, got %d"
            % (MAX_CHARS, len(text))
        )
    if not text.strip():
        raise ValueError("entry must not be only whitespace")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    text.encode("utf-8")  # must be encodable as UTF-8
    return text


def write_entry(path=OUTPUT_PATH):
    """Validate the greeting and write it, byte-identical every run.

    Reads the file back after writing and checks the bytes on disk are
    exactly what was validated, so a partial or altered write is caught
    instead of silently submitted.
    """
    text = validate(GREETING)
    data = text.encode("utf-8")
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(data)
    with open(path, "rb") as handle:
        on_disk = handle.read()
    if on_disk != data:
        raise ValueError("read-back mismatch: %s was not written as validated" % path)
    validate(on_disk.decode("utf-8"))
    return data


def self_test():
    """Run the writer twice into temp files and compare the bytes."""
    results = []
    for _ in range(2):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "entry.txt")
            results.append(write_entry(path))
            with open(path, "rb") as handle:
                results[-1] = handle.read()
    if results[0] != results[1]:
        print("self-test FAILED: runs differ", file=sys.stderr)
        return 1
    validate(results[0].decode("utf-8"))
    print(
        "self-test OK: %d chars, sha256 %s, deterministic across 2 runs"
        % (len(GREETING), hashlib.sha256(results[0]).hexdigest())
    )
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Write the cat voicemail greeting to /output/entry.txt."
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="write twice to temp files and check the bytes match",
    )
    parser.add_argument(
        "--out",
        default=OUTPUT_PATH,
        help="output path (default: %(default)s)",
    )
    args = parser.parse_args(argv)
    if args.self_test:
        return self_test()
    data = write_entry(args.out)
    print(
        "wrote %s: %d chars, sha256 %s"
        % (args.out, len(GREETING), hashlib.sha256(data).hexdigest())
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
