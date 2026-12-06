#!/usr/bin/env python3
"""Entrypoint for the 6 December 2026 one-page news entry.

render.py drew entry.png offline (Pillow, DejaVu fonts); this
program is what the grader runs. It sanity-checks the stored PNG
(signature plus IHDR size caps) and then writes those exact bytes
to <output>/entry.png, where <output> is $MAKEFUN_OUTPUT_DIR when
set and /output otherwise. Standard library only, no network, no
clock: two runs always produce the same file.
"""

import os
import struct
import sys

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_EDGE = 1024
MAX_BYTES = 1_048_576


def load_poster(path):
    """Return the PNG bytes at path, or raise ValueError if unfit."""
    with open(path, "rb") as fh:
        data = fh.read()
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.png is {len(data)} bytes, over the cap")
    if not data.startswith(PNG_MAGIC):
        raise ValueError("entry.png does not start with the PNG signature")
    width, height = struct.unpack(">II", data[16:24])
    if width > MAX_EDGE or height > MAX_EDGE:
        raise ValueError(f"entry.png is {width}x{height}, over the cap")
    return data


def emit(data, dest_dir):
    """Write data to dest_dir/entry.png via raw fd writes."""
    os.makedirs(dest_dir, exist_ok=True)
    fd = os.open(os.path.join(dest_dir, "entry.png"),
                 os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    try:
        view = memoryview(data)
        while view:
            view = view[os.write(fd, view):]
    finally:
        os.close(fd)


def main(argv):
    here = os.path.dirname(os.path.abspath(__file__))
    try:
        poster = load_poster(os.path.join(here, "entry.png"))
    except (OSError, ValueError) as exc:
        sys.stderr.write(f"cannot ship poster: {exc}\n")
        return 1
    emit(poster, os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
