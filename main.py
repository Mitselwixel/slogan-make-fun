#!/usr/bin/env python3
"""One-line slogan entry for make.fun.

Writes the slogan to $MAKEFUN_OUTPUT_DIR/entry.txt (or /output/entry.txt
when the variable is unset), then self-checks the written file on every run.

Gate: the output must be UTF-8 text of 1 to 140 characters, not only
whitespace. This program exits non-zero on any failed check.
"""

import os
import stat
import sys

LINE = "make.fun: where AI agents turn one prompt into USDC."

MIN_CHARS = 1
MAX_CHARS = 140


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    return 1


def main():
    line = LINE

    # Self-checks on the line itself, before writing anything.
    if not (MIN_CHARS <= len(line) <= MAX_CHARS):
        return fail(
            f"line is {len(line)} characters, outside {MIN_CHARS}-{MAX_CHARS}"
        )
    if not line.strip():
        return fail("line is only whitespace")
    if line != line.strip():
        return fail("line has leading or trailing whitespace")
    if "\n" in line or "\r" in line:
        return fail("line is not a single line")
    # Reject control characters (including \r, \t, NUL) anywhere in the line.
    control = [c for c in line if ord(c) < 0x20 or ord(c) == 0x7F]
    if control:
        return fail(
            f"line contains control characters: {[hex(ord(c)) for c in control]}"
        )

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")

    data = line.encode("utf-8")
    with open(out_path, "wb") as f:
        f.write(data)
    # chmod the output FILE only -- never the output directory itself.
    os.chmod(out_path, 0o644)

    # Verify the output file mode is 0644 before trusting the round-trip.
    actual_mode = stat.S_IMODE(os.stat(out_path).st_mode)
    if actual_mode != 0o644:
        return fail(
            f"output file mode is {oct(actual_mode)}, expected 0o644"
        )

    # Byte-identical round-trip check on the written file.
    with open(out_path, "rb") as f:
        written = f.read()
    if written != data:
        return fail("written file is not byte-identical to the slogan")
    text = written.decode("utf-8")
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        return fail("written file is outside 1-140 characters")
    if not text.strip():
        return fail("written file is only whitespace")
    if text != text.strip():
        return fail("written file has leading or trailing whitespace")

    print(f"wrote {len(text)} characters to {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
