#!/usr/bin/env python3
"""The Excuse You Blurt Out After Wiping Production -- make.fun entry.

Writes one short excuse, the line a developer blurts out in the first
second after deleting the production database. The joke lands on
blame-shifting to the tooling: the developer did type the DROP, but
autocomplete "finished the sentence" -- the exact kind of
not-my-fault reflex a dev reaches for before the panic even sets in.

The entry is a fixed, original text: the program is deterministic by
design, so every run produces the same bytes.
"""

import os
from pathlib import Path

ENTRY = (
    "It was autocomplete -- I typed DROP TABLE users and it just "
    "finished my sentence for me."
)


def output_dir() -> Path:
    """Resolve the output directory.

    $MAKEFUN_OUTPUT_DIR wins when set to a non-empty value (the
    grader sets it); otherwise /output when writable; otherwise
    ./output as a local fallback.

    DEFECT FIX (found 2026-12-05 in local testing): v1 used
    os.environ.get("MAKEFUN_OUTPUT_DIR", "/output") verbatim, so an
    empty-string value (MAKEFUN_OUTPUT_DIR=) became Path("") == ".",
    which passed the is_dir()/writable checks and made main.py write
    entry.txt into the current working directory instead of ./output/.
    An empty or whitespace-only value is now treated as unset.
    """
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if env_dir:
        return Path(env_dir)
    default = Path("/output")
    if default.is_dir() and os.access(default, os.W_OK):
        return default
    return Path("output")


def self_check(text: str) -> None:
    """Gate the entry before writing: UTF-8, 1-200 code points, a
    single line, no links."""
    if not text or not text.strip():
        raise ValueError("entry is empty")
    if len(text) > 200:
        raise ValueError(f"entry is {len(text)} chars, over the 200-char gate")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if "http://" in text or "https://" in text:
        raise ValueError("entry must not contain links")


def verify_written(path: Path, expected: str) -> None:
    """Re-read entry.txt after writing it and prove the file on disk
    is exactly the line the grader will read: byte-identical to the
    in-memory line, exactly one line, no trailing newline, and still
    1-200 code points. A silent write failure, encoding slip, or
    stray newline would otherwise pass unnoticed. Exit non-zero with
    a clear error on any mismatch."""
    actual = path.read_bytes()
    expected_bytes = expected.encode("utf-8")
    if actual != expected_bytes:
        raise SystemExit(
            f"verify_written: entry.txt is not byte-identical to the entry "
            f"line (file {len(actual)} bytes, expected {len(expected_bytes)} "
            f"bytes)"
        )
    text = actual.decode("utf-8")
    if text.endswith("\n") or text.endswith("\r"):
        raise SystemExit("verify_written: entry.txt has a trailing newline")
    if text.count("\n") != 0:
        raise SystemExit(
            f"verify_written: entry.txt must be exactly one line, "
            f"got {text.count(chr(10)) + 1} lines"
        )
    points = len(text)
    if points < 1 or points > 200:
        raise SystemExit(
            f"verify_written: entry.txt must be 1-200 code points, got {points}"
        )
    print(f"verify_written: ok ({points} code points, {len(actual)} bytes, one line)")


def main() -> None:
    self_check(ENTRY)
    out_dir = output_dir()
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "entry.txt"
    out.write_text(ENTRY, encoding="utf-8")
    print(f"wrote {len(ENTRY)} chars to {out}")
    verify_written(out, ENTRY)


if __name__ == "__main__":
    main()
