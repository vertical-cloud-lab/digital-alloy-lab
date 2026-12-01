"""Shared loading, colouring and camera helpers for the renders and animations (PyVista, off-screen)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pyvista as pv

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import params as P  # noqa: E402

pv.OFF_SCREEN = True
BG = "white"
LABEL = {"strong": "strong metal-AM candidate", "possible": "AM trade study", "no": "conventional"}


def load():
    """Parts metadata (assembly order) + AM verdicts + full and half-section meshes."""
    meta = json.loads((P.OUT / "parts.json").read_text())
    am = {r["key"]: r for r in json.loads((P.OUT / "am_candidates.json").read_text())["rows"]}
    for m in meta:
        mesh = pv.read(str(P.OUT / "cache" / f"{m['key']}.stl"))
        m["mesh"] = mesh
        m["half"] = cut_half(mesh)
        m["verdict"] = am[m["key"]]["verdict"] if m["key"] in am else m["am"]
    return meta


def cut_half(mesh):
    """Remove the y < 0 half (the side facing the default camera) so the inside shows."""
    try:
        c = mesh.clip_closed_surface(normal=(0, -1, 0), origin=(0, 0, 0))
        if c.n_points:
            return c
    except Exception:  # noqa: BLE001
        pass
    return mesh.clip(normal=(0, -1, 0), origin=(0, 0, 0))


def am_color(m):
    return P.AM_COLORS[m["verdict"]]


def mat_color(m):
    return P.MATERIALS[m["material"]]["color"]


def side_camera(pl, z0, z1, dist_scale=1.0, elev=0.0, azim=0.0, up_left=True):
    """Rocket axis (Z) horizontal on screen, nose to the right, looking from -Y."""
    zc = 0.5 * (z0 + z1)
    d = (z1 - z0) * 1.05 * dist_scale
    a, e = np.radians(azim), np.radians(elev)
    pos = (d * np.sin(e), -d * np.cos(e) * np.cos(a), zc + d * np.cos(e) * np.sin(a))
    pl.camera.position = pos
    pl.camera.focal_point = (0, 0, zc)
    pl.camera.up = (-1, 0, 0)


def legend_entries():
    return [[LABEL[k], P.AM_COLORS[k]] for k in ("strong", "possible", "no")]


def plotter(size):
    pl = pv.Plotter(off_screen=True, window_size=size, lighting="three lights")
    pl.set_background(BG)
    pl.enable_anti_aliasing("ssaa")
    return pl
