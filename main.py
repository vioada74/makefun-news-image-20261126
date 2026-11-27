#!/usr/bin/env python3
"""Ship the rendered front page to the grader's output directory.

draw.py renders entry.png ahead of time; this entrypoint only copies that
file into MAKEFUN_OUTPUT_DIR. Standard library only: no network, no
re-rendering, fully deterministic.
"""

import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIMIT = 1_048_576


def run():
    target = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not target:
        print("MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 1

    source = HERE / "entry.png"
    dest_dir = Path(target)
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / "entry.png"
    shutil.copyfile(source, dest)

    size = dest.stat().st_size
    print(f"wrote {dest} ({size} bytes)")
    if size > LIMIT:
        print("entry.png exceeds the 1 MiB limit", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
