#!/usr/bin/env python3
"""Poster renders and an assembly STEP of byu-vcl's under-deck stir module, frame v2 (2026-11-24).

Builds the parts with byu-vcl's own CadQuery script (hardware/vial-stirrer-cubxl/under-deck/
build_under_deck.py, pinned at 467ced43), swaps in frame(2) and hall_body(2), and writes:

    stir-module-v2-assembly.step      every part of one module, named and coloured, on a patch of deck
    stir-module-v2-on-deck.png        one module, assembled, seen through the clear deck
    stir-module-v2-exploded.png       one module, exploded along its axis
    stir-modules-v2-four.png          four modules side by side (50 mm apart in X, 45 in Y)

    xvfb-run -a python render_stir_v2.py <byu-vcl hardware/vial-stirrer-cubxl dir> <out dir>
"""
from __future__ import annotations

import pathlib
import sys
import tempfile

SRC = pathlib.Path(sys.argv[1]).resolve()
OUT = pathlib.Path(sys.argv[2]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(SRC / "under-deck"))

import cadquery as cq  # noqa: E402
import build_under_deck as ud  # noqa: E402

TMP = pathlib.Path(tempfile.mkdtemp())

# byu-vcl's colours (render_under_deck.py), so these match the renders already in the repo
COL = {"deck": (0.78, 0.84, 0.90), "base": (0.33, 0.35, 0.39), "carrier": (0.93, 0.92, 0.88),
       "mag_n": (0.85, 0.13, 0.13), "mag_s": (0.15, 0.30, 0.85), "fan": (0.16, 0.16, 0.18), "hall": (0.05, 0.05, 0.05),
       "vial": (0.86, 0.93, 0.97), "cap": (0.25, 0.25, 0.28), "bar": (0.97, 0.97, 0.97), "collar": (0.96, 0.47, 0.05),
       "frame": (0.98, 0.66, 0.20), "clamp_screws": (0.70, 0.71, 0.74), "fan_screws": (0.70, 0.71, 0.74),
       "inserts": (0.80, 0.62, 0.25)}


def module():
    """One module, v2, in deck coordinates (z 0 = the deck's top face, the vial's axis at x = y = 0)."""
    b = ud.bought()
    carrier = cq.importers.importStep(str(SRC / "step" / "magnet_carrier.step")).translate((0, 0, ud.DZ))
    parts = {"collar": [ud.collar()], "frame": [ud.frame(2)], "base": [ud.base()], "carrier": [carrier],
             "fan": [b["fan"]], "mag_n": [b["magnets"][0]], "mag_s": [b["magnets"][1]], "hall": [ud.hall_body(2)],
             "vial": [b["vial"]], "cap": [b["cap"]], "bar": [b["bar"]], "clamp_screws": b["screws"],
             "fan_screws": b["fan_screws"], "inserts": b["inserts"]}
    return parts


NAMES = {"collar": "collar", "frame": "frame_v2", "base": "base_compact_2026-11-04", "carrier": "magnet_carrier",
         "fan": "fan_40mm_simplified", "mag_n": "magnet_N", "mag_s": "magnet_S", "hall": "hall_sensor_US1881",
         "vial": "vial_simplified", "cap": "vial_cap_simplified", "bar": "stir_bar", "clamp_screws": "clamp_screw_M3x12",
         "fan_screws": "fan_screw_M3x16", "inserts": "heat_set_insert_M3"}


def save_step(parts, deck, path):
    assy = cq.Assembly(name="under_deck_stir_module_v2")
    assy.add(deck, name="deck_patch_9mm", color=cq.Color(*COL["deck"], 0.4))
    for k, shapes in parts.items():
        for i, s in enumerate(shapes):
            name = NAMES[k] if len(shapes) == 1 else f"{NAMES[k]}_{i + 1}"
            assy.add(s, name=name, color=cq.Color(*COL[k]))
    assy.save(str(path), exportType="STEP")


_mesh_cache = {}


def mesh(shape, key):
    import pyvista as pv
    if key not in _mesh_cache:
        f = TMP / f"{key}.stl"
        cq.exporters.export(shape, str(f), tolerance=0.02, angularTolerance=0.12)
        _mesh_cache[key] = pv.read(str(f))
    return _mesh_cache[key]


def render(scene, cam, size, path, zoom=1.0, deck_op=0.35):
    """scene: list of (pyvista mesh, colour key, dz). Transparent background, cropped to the parts."""
    import pyvista as pv
    from PIL import Image
    p = pv.Plotter(off_screen=True, window_size=size)
    p.set_background("white")
    for m, k, dz, dxy in scene:
        mm = m.translate((dxy[0], dxy[1], dz), inplace=False)
        op = deck_op if k == "deck" else (0.30 if k == "vial" else 1.0)
        p.add_mesh(mm, color=COL[k], opacity=op, smooth_shading=False, specular=0.25, specular_power=20,
                   ambient=0.28, diffuse=0.75)
    p.camera_position = cam
    p.camera.zoom(zoom)
    p.enable_anti_aliasing("ssaa")
    raw = TMP / "shot.png"
    p.screenshot(str(raw), transparent_background=True)
    p.close()
    im = Image.open(raw).convert("RGBA")
    box = im.getchannel("A").getbbox()
    pad = 40
    im = im.crop((max(box[0] - pad, 0), max(box[1] - pad, 0), min(box[2] + pad, im.width), min(box[3] + pad, im.height)))
    im.save(path, dpi=(300, 300))
    print("wrote", path.name, im.size, flush=True)


def main():
    parts = module()
    deck1 = ud.deck(45.0, 40.0)
    save_step(parts, deck1, OUT / "stir-module-v2-assembly.step")
    print("wrote stir-module-v2-assembly.step", flush=True)

    one = []
    for k, shapes in parts.items():
        for i, s in enumerate(shapes):
            one.append((mesh(s, f"{k}{i}"), k))
    d1 = mesh(deck1, "deck1")

    # 1. assembled, seen from above the front-left, through the clear deck
    d_on = d1   # x +-45 and y +-40 fall between slots, so the patch has clean edges
    scene = [(m, k, 0.0, (0, 0)) for m, k in one] + [(d_on, "deck", 0.0, (0, 0))]
    render(scene, [(-220, -270, 170), (0, 0, 0), (0, 0, 1)], (3600, 3600), OUT / "stir-module-v2-on-deck.png", zoom=1.0)

    # 2. exploded along the axis: vial, collar and clamp screws up; frame, carrier, fan and base down
    explode = {"vial": 72, "cap": 72, "bar": 72, "collar": 36, "clamp_screws": 50, "deck": 0, "frame": -22,
               "inserts": -22, "hall": -22, "fan_screws": -22, "carrier": -40, "mag_n": -40, "mag_s": -40, "fan": -56,
               "base": -76}
    dx = d1
    scene = [(m, k, explode[k], (0, 0)) for m, k in one] + [(dx, "deck", 0.0, (0, 0))]
    render(scene, [(-330, -390, 150), (0, 0, 2), (0, 0, 1)], (3000, 5000), OUT / "stir-module-v2-exploded.png",
           zoom=0.82, deck_op=0.30)

    # 3. four side by side, from above the front-left
    px, py = ud.PITCH_X, ud.PITCH_Y
    deck4 = ud.deck(57.0, 58.5, px / 2, py / 2)   # edges between slots
    d4 = mesh(deck4, "deck4")
    scene = [(m, k, 0.0, (dx, dy)) for dx, dy in [(0, 0), (px, 0), (0, py), (px, py)] for m, k in one]
    scene.append((d4, "deck", 0.0, (0, 0)))
    c = (px / 2, py / 2)
    render(scene, [(c[0] - 260, c[1] - 320, 230), (c[0], c[1], -4), (0, 0, 1)], (3600, 3000),
           OUT / "stir-modules-v2-four.png", zoom=1.3)


if __name__ == "__main__":
    main()
