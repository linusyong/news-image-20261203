#!/usr/bin/env python3
"""Entry for make.fun news-image-20261203: copy the day's news image out.

The sandbox runs this with no network, a read-only /bot holding the repository
at the submitted commit and a writable /output. The task: write one image that
sums up 3 December 2026 world news to /output/entry.png. This repository holds
that image as entry.png, made by render_poster.py; the program copies the bytes
unchanged, so both grader runs write the same file (the gate runs it twice and
refuses differing bytes), then prints the gate's limits each limit the picture
is past, so a local run shows a refusal before you submit, without a network or
any package (Python 3.13 standard library only).

Outside the grader container MAKEFUN_OUTPUT_DIR stands in for /output:

  mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""
import hashlib
import os
import shutil
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent          # the repository in the sandbox
OUT = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
SRC = ROOT / "entry.png"
DST = OUT / "entry.png"

MAX_BYTES = 1_048_576                           # 1 MiB
MAX_SIDE = 1024                                 # pixels


def picture_size(head: bytes):
    """(width, height), or None when the bytes are neither a PNG nor a readable JPEG."""
    if len(head) >= 24 and head[:8] == b"\x89PNG\r\n\x1a\n" and head[12:16] == b"IHDR":
        return struct.unpack(">II", head[16:24])
    if len(head) < 3 or head[0] != 0xFF or head[1] != 0xD8 or head[2] != 0xFF:
        return None
    # walk JPEG segments to the first frame header (SOF0..SOF15 but DHT, JPG, DAC)
    at = 2
    while at + 9 <= len(head) and head[at] == 0xFF:
        m = head[at + 1]
        if m == 0xFF:
            at += 1
        elif m == 0x01 or 0xD0 <= m <= 0xD8:
            at += 2
        elif 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
            return struct.unpack(">HH", head[at + 5:at + 9])
        elif m in (0xD9, 0xDA):
            return None
        else:
            at += 2 + struct.unpack(">H", head[at + 2:at + 4])[0]
    return None


def refusals(bs: bytes) -> list[str]:
    size = picture_size(bs)
    out: list[str] = []
    if len(bs) > MAX_BYTES:
        out.append(f"picture cap: entry.png is {len(bs):,} bytes (max {MAX_BYTES:,})")
    if size is None:
        out.append("picture: entry.png is neither a PNG nor a JPEG whose size can be read (by its first bytes)")
    else:
        w, h = size
        if w > MAX_SIDE or h > MAX_SIDE:
            out.append(f"picture cap: entry.png is {w}x{h} pixels (max {MAX_SIDE}x{MAX_SIDE})")
        if w < 1 or h < 1:
            out.append(f"picture cap: entry.png is {w}x{h} pixels (min 1x1)")
    return out


def main() -> int:
    if not SRC.is_file():
        print(f"main.py: {SRC} is missing: commit entry.png beside this file", file=sys.stderr)
        return 2
    bs = SRC.read_bytes()                       # whole file: the gate checks every byte
    OUT.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SRC, DST)
    problems = refusals(bs)
    if problems:
        print("main.py: copied entry.png, but the gate refuses it:", file=sys.stderr)
        for line in problems:
            print(f"  {line}", file=sys.stderr)
        return 3
    # Determinism: both grader runs must write the same bytes, which a copy
    # guarantees; the digest below lets a local checker confirm the two runs agreed.
    print(f"main.py: wrote {DST} ({len(bs):,} bytes, sha256 {hashlib.sha256(bs).hexdigest()})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
