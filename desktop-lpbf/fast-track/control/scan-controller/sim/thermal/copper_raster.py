"""The routed board's copper, rasterized for the thermal model (issue 551): runs ../si/extract_board.py's extraction
and raster on the current scan-controller.kicad_pcb and writes out/copper_raster.npz (per-layer copper fraction,
uint8 = fraction x 255, 0.5 mm cells) with the board file's sha256 and its track and via counts, so board_thermal.py
can tell whether the raster still matches the board. Runs in the system python (pcbnew).

    python3 copper_raster.py
"""
from __future__ import annotations

import hashlib
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "si"))
import extract_board as X  # noqa: E402


def main():
    path = X.BOARD
    g = X.extract(path)
    cu = X.raster(g)
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    (HERE / "out").mkdir(exist_ok=True)
    np.savez_compressed(HERE / "out" / "copper_raster.npz", grid=X.CELL, board_sha256=sha,
                        n_tracks=len(g["tracks"]) + len(g["arcs"]), n_vias=len(g["vias"]),
                        n_zone_layers=len(g["zones"]),
                        **{n: np.round(a * 255).astype(np.uint8) for n, a in cu.items()})
    print(f"{path.name}: {len(g['tracks'])} tracks, {len(g['arcs'])} arcs, {len(g['vias'])} vias, "
          f"{len(g['zones'])} zone layers; copper fraction " +
          ", ".join(f"{n} {a.mean():.3f}" for n, a in cu.items()) + f"; sha256 {sha[:12]}")


if __name__ == "__main__":
    main()
