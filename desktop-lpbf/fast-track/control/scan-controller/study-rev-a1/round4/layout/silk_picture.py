#!/usr/bin/env python3
"""A picture of a board's top side as JLCPCB would print it: silkscreen (clipped at the mask openings), pads and outline.

    python3 silk_picture.py <board.kicad_pcb> <out.png> [--width 3320]

For a person's look at the silkscreen before an order. kicad-cli plots F.Silkscreen (with the solder mask subtracted,
as JLCPCB clips it), F.Mask and Edge.Cuts to SVG; rsvg-convert rasterizes each; the layers are then painted green
mask, gold pads (the mask openings, ENIG) and white ink. Needs kicad-cli (KiCad 9), rsvg-convert, numpy and Pillow.
"""
import argparse
import subprocess
import sys
import tempfile
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image


def layer_mask(board, layer, tmp, width, subtract_mask):
    svg, png = tmp / f"{layer}.svg", tmp / f"{layer}.png"
    cmd = ["kicad-cli", "pcb", "export", "svg", "-o", str(svg), "--layers", f"{layer},Edge.Cuts", "--mode-single",
           "--page-size-mode", "2", "--exclude-drawing-sheet"]
    if subtract_mask:
        cmd.append("--subtract-soldermask")
    subprocess.run(cmd + [str(board)], check=True, capture_output=True)
    subprocess.run(["rsvg-convert", "-w", str(width), "-o", str(png), str(svg)], check=True)
    return np.array(Image.open(png).convert("RGBA"))[:, :, 3] > 60


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("board")
    ap.add_argument("out")
    ap.add_argument("--width", type=int, default=3320)
    a = ap.parse_args()
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        silk = layer_mask(a.board, "F.Silkscreen", tmp, a.width, True)
        mask = layer_mask(a.board, "F.Mask", tmp, a.width, False)
        edge = layer_mask(a.board, "Edge.Cuts", tmp, a.width, False)
    silk &= ~edge
    mask &= ~edge
    h, w = edge.shape
    outside = np.zeros_like(edge)
    q = deque([(0, 0), (0, w - 1), (h - 1, 0), (h - 1, w - 1)])
    for y, x in q:
        outside[y, x] = True
    while q:   # flood fill from the corners: everything the outline does not enclose
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and not outside[ny, nx] and not edge[ny, nx]:
                outside[ny, nx] = True
                q.append((ny, nx))
    img = np.full((h, w, 3), 255, np.uint8)
    board = ~outside
    img[board] = (22, 84, 46)
    img[board & mask] = (205, 170, 85)
    img[board & silk] = (250, 250, 250)
    img[edge] = (0, 0, 0)
    Image.fromarray(img).save(a.out, optimize=True)
    print(f"{a.out}: {w} x {h} px")


if __name__ == "__main__":
    sys.exit(main())
