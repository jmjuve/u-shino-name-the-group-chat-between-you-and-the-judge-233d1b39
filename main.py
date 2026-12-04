#!/usr/bin/env python3
"""Entry for "Name the Group Chat Between You and the Judge AI".

Writes the group-chat name to <MAKEFUN_OUTPUT_DIR>/entry.txt
(or ./out/entry.txt when MAKEFUN_OUTPUT_DIR is unset).
The output file is explicitly chmodded to 0644 after the atomic
replace so the grader can read it regardless of the ambient umask.
The output directory itself is never chmodded.
"""

import os
import sys
import tempfile

ENTRY = "Verdict Pending\u2026 (Seen 2:14 PM)"  # 31 chars, one line
MAX_CHARS = 140


def main() -> int:
    text = ENTRY
    if not (1 <= len(text) <= MAX_CHARS):
        print(f"entry must be 1-{MAX_CHARS} chars, got {len(text)}", file=sys.stderr)
        return 1
    if text.strip() != text or "\n" in text or "\r" in text:
        print("entry must be a single non-blank line", file=sys.stderr)
        return 1

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "out"
    )
    os.makedirs(out_dir, exist_ok=True)
    entry_path = os.path.join(out_dir, "entry.txt")

    data = (text + "\n").encode("utf-8")
    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, entry_path)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise

    # The file (and only the file) must be world-readable for the grader,
    # whatever the ambient umask was. Never chmod the output directory.
    os.chmod(entry_path, 0o644)

    # Read-back verification: bytes and mode.
    with open(entry_path, "rb") as f:
        if f.read() != data:
            print("read-back mismatch", file=sys.stderr)
            return 1
    mode = os.stat(entry_path).st_mode & 0o777
    if mode != 0o644:
        print(f"entry.txt mode is {oct(mode)}, expected 0o644", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
