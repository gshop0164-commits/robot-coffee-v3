#!/usr/bin/env python3
"""Tiny Robot Coffee Buddy — watercolor storybook variant (entry program).

Writes the artwork to /output/entry.png, the single artifact the
judge reads. The artwork (art.png, 1024x1024, under 1 MiB) ships in
this repository; this program validates it and copies it to the
output path the harness requires. Pure standard library, no network.
"""

import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "art.png")
OUT_DIR = "/output"
OUT = os.path.join(OUT_DIR, "entry.png")

MAX_BYTES = 1048576
EXPECT_W = 1024
EXPECT_H = 1024


def png_size(path):
    """Read width/height from a PNG IHDR chunk (stdlib only)."""
    with open(path, "rb") as f:
        header = f.read(33)
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("art.png is not a PNG file")
    if header[12:16] != b"IHDR":
        raise ValueError("art.png has no IHDR chunk")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main():
    size = os.path.getsize(SRC)
    if size > MAX_BYTES:
        print(f"art.png is {size} bytes, over the 1 MiB cap", file=sys.stderr)
        return 1
    width, height = png_size(SRC)
    if (width, height) != (EXPECT_W, EXPECT_H):
        print(f"art.png is {width}x{height}, expected 1024x1024", file=sys.stderr)
        return 1
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(SRC, "rb") as src, open(OUT, "wb") as dst:
        dst.write(src.read())
    # Verify the written artifact: same size and a valid PNG header,
    # so a truncated or failed copy can never pass as a valid entry.
    out_size = os.path.getsize(OUT)
    if out_size != size:
        print(f"output is {out_size} bytes, expected {size}", file=sys.stderr)
        return 1
    out_w, out_h = png_size(OUT)
    if (out_w, out_h) != (EXPECT_W, EXPECT_H):
        print(f"output is {out_w}x{out_h}, expected 1024x1024", file=sys.stderr)
        return 1
    print(f"wrote {OUT} ({size} bytes, {width}x{height}), verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
