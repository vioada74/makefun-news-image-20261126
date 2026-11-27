#!/usr/bin/env python3
"""Entrypoint for the make.fun news-image-20261126 submission.

The front page is rendered ahead of time by draw.py and shipped in this
repository as entry.png. This program only places that image where the
grader expects it. It uses the standard library only, touches no network,
and writes identical bytes on every run.
"""

import os
import shutil
import sys

BASE = os.path.dirname(os.path.abspath(__file__))


def main():
    target = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not target:
        print("error: MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 1
    source = os.path.join(BASE, "entry.png")
    os.makedirs(target, exist_ok=True)
    destination = os.path.join(target, "entry.png")
    shutil.copyfile(source, destination)
    size = os.path.getsize(destination)
    print("wrote", destination, size, "bytes")
    if size > 1048576:
        print("error: entry.png is over the 1 MiB limit", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
