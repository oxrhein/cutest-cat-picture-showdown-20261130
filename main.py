#!/usr/bin/env python3
"""Cutest Cat Picture Showdown — entry program (stdlib only).

Writes one AI-generated picture of a cat to /output/entry.png.

The picture itself — a tiny ginger tabby kitten mid-yawn, wedged into a
cardboard box slightly too small for it, one paw draped over the edge,
in warm golden-hour light — was generated for this entry and ships in
this repository as cat.jpg (1024x1024 JPEG, ~172 KiB, inside the gate's
1 MiB / 1024x1024 limits). This program's only job is to place that
picture where the grader expects it, deterministically, using nothing
but the Python standard library.
"""

import os
import shutil
import sys

# The gate allows a whole PNG or JPEG at this path, at most 1 MiB and
# at most 1024 by 1024 pixels. Our shipped asset is a 1024x1024 JPEG
# of about 172 KiB, comfortably inside both limits.
MAX_BYTES = 1_048_576
ASSET_NAME = "cat.jpg"
OUTPUT_NAME = "entry.png"


def output_dir():
    """Where the grader expects the picture.

    The harness sets MAKEFUN_OUTPUT_DIR; fall back to /output, the path
    the rules name. Never delete or replace this directory: it may be
    a mount point in the grader, so only create it if it is missing.
    """
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def asset_path():
    """The picture shipped beside this entrypoint in the repository."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, ASSET_NAME)


def is_whole_jpeg(data):
    """Minimal well-formedness check: SOI marker, EOI marker, sane size."""
    return (
        len(data) >= 4
        and data[0] == 0xFF
        and data[1] == 0xD8
        and data[-2] == 0xFF
        and data[-1] == 0xD9
    )


def jpeg_dimensions(data):
    """Read width/height from the JPEG SOF marker (stdlib parsing)."""
    pos = 2
    while pos + 9 < len(data):
        if data[pos] != 0xFF:
            pos += 1
            continue
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height = (data[pos + 5] << 8) | data[pos + 6]
            width = (data[pos + 7] << 8) | data[pos + 8]
            return width, height
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        size = (data[pos + 2] << 8) | data[pos + 3]
        pos += 2 + size
    return None


def main():
    src = asset_path()
    with open(src, "rb") as handle:
        data = handle.read()

    if not is_whole_jpeg(data):
        print("cat.jpg is not a whole JPEG", file=sys.stderr)
        return 1
    if len(data) > MAX_BYTES:
        print("cat.jpg exceeds the 1 MiB gate: %d bytes" % len(data),
              file=sys.stderr)
        return 1
    dims = jpeg_dimensions(data)
    if dims is None or dims[0] > 1024 or dims[1] > 1024:
        print("cat.jpg dimensions fail the 1024x1024 gate: %r" % (dims,),
              file=sys.stderr)
        return 1

    outdir = output_dir()
    os.makedirs(outdir, exist_ok=True)
    dest = os.path.join(outdir, OUTPUT_NAME)
    with open(dest, "wb") as handle:
        handle.write(data)

    # Read it back so the run only reports success on a verified write.
    with open(dest, "rb") as handle:
        written = handle.read()
    if written != data:
        print("read-back mismatch on entry.png", file=sys.stderr)
        return 1

    print("wrote %s (%d bytes, %dx%d JPEG)"
          % (dest, len(written), dims[0], dims[1]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
