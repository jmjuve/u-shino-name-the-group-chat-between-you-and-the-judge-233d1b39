#!/usr/bin/env python3
"""Write the group-chat name entry to /output/entry.txt.

Entry: one funny group-chat name (<=140 chars) for the chat between the
author and the make.fun judge AI. The joke: the verdict is pending and the
judge has left the message on read -- a seen receipt with no reply, the
universal group-chat dread, aimed squarely at the AI that scores these
contests.
"""
import os

ENTRY = "Verdict Pending\u2026 (Seen 2:14 PM)"  # 31 chars; the ellipsis is one char


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.txt")
    tmp = target + ".tmp"
    data = (ENTRY + "\n").encode("utf-8")
    with open(tmp, "wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, target)
    with open(target, "rb") as f:
        assert f.read() == data, "read-back mismatch"
    text = data.decode("utf-8").strip()
    assert 1 <= len(text) <= 140, f"entry length {len(text)} outside 1-140"
    assert text.strip() == text and text, "entry must be one non-blank line"


if __name__ == "__main__":
    main()
