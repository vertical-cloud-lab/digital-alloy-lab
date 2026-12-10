"""The scan-field check (#363, #357's note for #356): every vector a list would mark, inside the state's field.

The supervisor runs it on the whole recipe before the purge (check_recipe) and again on each layer's list as released,
just before it is loaded onto the card, so a closed-loop change can't move a vector out either. The field and its
frame are config.ScanField's: the scan program's machine frame, not the card's field coordinates.
"""
from __future__ import annotations

from typing import Iterable, List

import numpy as np

TOL_MM = 1e-6


def outside(field, segs) -> np.ndarray:
    """Mask of the vectors (rows x0 y0 x1 y1, mm, machine frame) with an end outside the field: outside the optics'
    round field, outside the bed's area, or not a finite number. Both shapes are convex, so the ends decide."""
    segs = np.asarray(segs, float).reshape(-1, 4)
    ends = segs.reshape(-1, 2, 2)
    x, y = ends[..., 0], ends[..., 1]
    cx, cy = field.center
    with np.errstate(invalid="ignore"):
        r = np.hypot(x - cx, y - cy)
        bad = ~(r <= field.d_mm / 2 + TOL_MM)                      # NaN compares False: outside
        a = field.area
        if a is not None:
            if a[0] == "circle":
                bad |= ~(r <= a[1] / 2 + TOL_MM)
            else:
                x0, x1, y0, y1 = a[1:]
                bad |= ~((x >= x0 - TOL_MM) & (x <= x1 + TOL_MM) & (y >= y0 - TOL_MM) & (y <= y1 + TOL_MM))
    return bad.any(axis=1)


def _message(field, k: int, segs: np.ndarray, mask: np.ndarray) -> str:
    s = segs[np.flatnonzero(mask)[0]]
    return (f"layer {k}: {int(mask.sum())} of {len(mask)} vectors outside the field {field.describe()}; the first "
            f"({s[0]:.2f}, {s[1]:.2f}) -> ({s[2]:.2f}, {s[3]:.2f}) mm")


def check_layer(field, layer) -> List[str]:
    """[] if every vector of the layer (scanprog.Layer, or anything with .index and .segs) is inside, else one line."""
    m = outside(field, layer.segs)
    return [_message(field, layer.index, np.asarray(layer.segs, float), m)] if m.any() else []


def check_program(field, prog, layers: Iterable[int]) -> List[str]:
    """One line for each layer of the recipe (scanprog.ScanProgram) with a vector outside the field."""
    m = outside(field, prog.segs)
    if not m.any():
        return []
    out = []
    for k in layers:
        a, b = int(prog.layer_ptr[k]), int(prog.layer_ptr[k + 1])
        if m[a:b].any():
            out.append(_message(field, k, prog.segs[a:b], m[a:b]))
    return out
