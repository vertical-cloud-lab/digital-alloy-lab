"""Stills of the powder-recovery design (powder-recovery.md, 2026-12-06): the overflow bin clamped under the chamber floor on its
two cam shafts, the bin released and part-way out to the front, and the brush cartridge in the recoater arm's pocket.

    xvfb-run -a -s '-screen 0 1920x1080x24' /tmp/venv/bin/python desktop-lpbf/cad/render_recovery.py

Writes cad/img/recovery/*.png. The guard is hidden in every view (render_low.SECTION_HIDE), as in render_low's
process-module stills; the VLM tray and the other two modules are left out so the space under the floor can be seen."""
from __future__ import annotations

import pathlib
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lpbf_low as M  # noqa: E402
import render_low as R  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parent / "img" / "recovery"
HIDE = R.SECTION_HIDE
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def shown(p):
    return not any(k in p.name for k in HIDE)


def shown_no_legs(p):
    """The bin views also leave out the chamber legs (one part, all four legs) and the optics bridge's posts (one part, all
    four), which stand in front of the bin from every view low enough to see under the floor."""
    return shown(p) and not p.name.startswith(("Chamber legs", "Optics bridge posts"))


def save(sc, name, text):
    """The frame with its caption on a white band above it, so the caption never sits on a dark part."""
    im = Image.fromarray(sc.shot())
    band = 46
    out = Image.new("RGB", (im.width, im.height + band), "white")
    out.paste(im, (0, band))
    try:
        font = ImageFont.truetype(FONT, 22)
    except OSError:
        font = ImageFont.load_default()
    ImageDraw.Draw(out).text((14, 11), text, fill=(29, 39, 51), font=font)
    out.save(OUT / name)


def bin_views():
    parts = M.build(include_tray=False, brush=False)
    sc = R.Scene(parts, (R.W, R.H))
    f = (100.0, -80.0, -62.0)
    # clamped: both cranks pointing in, the bin on its O-ring, the chamber door shut
    sc.set(visible=shown_no_legs)
    sc.cam(R.orbit(f, 700, 35, 8), f)
    save(sc, "bin-clamped.png", "Overflow bin clamped: two cam shafts with a crank each, door shut (legs, bridge posts and guard hidden)")
    # released (both cranks half a turn, pointing out) and 153 mm along its way out
    state = dict(M.BIN_RELEASED, bin=153.0)
    sc.set(visible=shown_no_legs, state=state)
    save(sc, "bin-out.png", "Released: both cranks turned out, the bin 3 mm down and 150 mm out over the shafts (legs, bridge posts and guard hidden)")
    print("bin views done")


def brush_view():
    parts = M.build(include_tray=False, brush=True)
    sc = R.Scene(parts, (R.W, R.H))
    # the chamber door open, the brush cartridge carried by the recoater 60 mm from its park, seen through the door opening
    f = (-35.0, 0.0, 8.0)
    sc.set(visible=shown, state={"door": 95.0, "recoater": 60.0})
    sc.cam(R.orbit(f, 420, 18, 20), f)
    save(sc, "brush-cartridge.png", "Brush cartridge in the recoater arm's pocket (LPBF_BRUSH=1): a 144 mm strip brush on each long face, door open")
    print("brush view done")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    what = sys.argv[1:] or ["bin", "brush"]
    if "bin" in what:
        bin_views()
    if "brush" in what:
        brush_view()
