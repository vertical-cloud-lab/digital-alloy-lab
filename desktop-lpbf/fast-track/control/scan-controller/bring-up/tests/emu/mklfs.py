#!/usr/bin/env python3
"""Build a littlefs v2 image for MicroPython's rp2 filesystem.

Usage (run with the venv that has littlefs-python, and with -I):
  /tmp/emu/venv/bin/python -I /tmp/emu/lib/mklfs.py --out fs.img \
      [--block-size 4096] [--block-count 352] [--prog-size 256] [--disk-version 2.0] \
      SRC[=DEST] [SRC[=DEST] ...]

SRC is a host file; DEST is its path on the device (default: the basename of SRC,
in the root). Parent directories of DEST are created. Prints a JSON summary.
"""
import argparse
import json
import os
import sys

from littlefs import LittleFS


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--block-size", type=int, default=4096)
    ap.add_argument("--block-count", type=int, default=352)
    ap.add_argument("--prog-size", type=int, default=256)
    ap.add_argument("--read-size", type=int, default=32)
    ap.add_argument("--disk-version", default="2.0",
                    help="on-disk format to write, e.g. 2.0 (mountable by every littlefs v2 driver)")
    ap.add_argument("files", nargs="*")
    a = ap.parse_args()

    major, minor = (int(x) for x in a.disk_version.split("."))
    fs = LittleFS(block_size=a.block_size, block_count=a.block_count,
                  prog_size=a.prog_size, read_size=a.read_size,
                  disk_version=(major << 16) | minor)
    written = []
    for spec in a.files:
        src, _, dest = spec.partition("=")
        dest = dest or os.path.basename(src)
        dest = "/" + dest.lstrip("/")
        parts = dest.strip("/").split("/")[:-1]
        cur = ""
        for p in parts:
            cur += "/" + p
            try:
                fs.mkdir(cur)
            except FileExistsError:
                pass
        with open(src, "rb") as fh:
            data = fh.read()
        with fs.open(dest, "wb") as fh:
            fh.write(data)
        written.append({"src": src, "dest": dest, "bytes": len(data)})
    with open(a.out, "wb") as fh:
        fh.write(fs.context.buffer)
    json.dump({"image": a.out, "bytes": len(fs.context.buffer), "files": written}, sys.stdout)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
