"""Titanium honeycomb spectacle frame (Hoet, printed by Raytech on an EOS M 290 in EOS Titanium Ti64). Reconstruction
for digital-alloy-lab issue 580. Only the machine, material and the honeycomb idea are stated; sizes are those of a typical
adult frame (grade D). Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Metal 3D printing for glasses frames (Hoet customer story)", "EOS GmbH", "n.d.", "https://www.eos.info/en-us/industries/customer-success-stories/hoet-additive-manufacturing-for-lifestyle-products-3d-printed-glasses-frames", "copyrighted", "photos of honeycomb titanium frames; quotes: eyeglass frames with a honeycomb structure made of titanium using the EOS M 290 / EOS Titanium Ti64"),
    Source("S2", "Seeing the world through 3D printed frames", "3D Printing Industry", "2013", "https://3dprintingindustry.com/news/seeing-world-3d-printed-frames-19688/", "copyrighted", "(search snippet); quotes: (search snippet) the first glasses to be made from 3D printed metal"),
    Source("S3", "21 CFR 886.5842 Spectacle frame", "eCFR / FDA", "2025", "https://www.ecfr.gov/current/title-21/section-886.5842", "US-gov public domain", "classification; quotes: A spectacle frame is a device made of metal or plastic intended to hold prescription spectacle lenses"),
]
d = {
    "lens_w": Dim(48.0, "est.: lens opening width (a typical adult frame is 48-54 mm)", "+-4 mm"),
    "lens_h": Dim(38.0, "est.: lens opening height", "+-4 mm"),
    "rim": Dim(5.0, "est.: rim width around each lens, wide enough for one row of honeycomb cells", "+-1.5 mm"),
    "bridge": Dim(18.0, "est.: gap between the rims (bridge size 16-20 mm)", "+-3 mm"),
    "front_t": Dim(4.0, "est.: front thickness", "+-1 mm"),
    "temple_len": Dim(130.0, "est.: temple length (typical 135-145 mm, shortened to the printed straight arm)", "+-10 mm"),
    "temple_h": Dim(6.5, "est.: temple height", "+-1 mm"),
    "temple_t": Dim(2.4, "est.: temple thickness", "+-0.5 mm"),
    "cell": Dim(3.0, "est.: honeycomb cell, corner to corner (the real cell size is not published)", "+-1 mm"),
    "wall": Dim(1.0, "est.: minimum wall between cells", "+-0.3 mm"),
}
v = lambda k: float(d[k].value)
lw, lh, rim, br, ft = v("lens_w"), v("lens_h"), v("rim"), v("bridge"), v("front_t")
oa, ob = lw / 2 + rim, lh / 2 + rim
cx = br / 2 + oa  # lens center offset
cell = v("cell")


def hexcell(x, y, ang_deg, depth, z0):
    h = cq.Workplane("XY").polygon(6, cell).extrude(depth).rotate((0, 0, 0), (0, 0, 1), ang_deg)
    return h.translate((x, y, z0)).val()


# front lies in the XY plane (x across, y up), thickness along z from -ft/2 to ft/2; temples go to -z
front = None
for s_ in (-1, 1):
    ring = cq.Workplane("XY").ellipse(oa, ob).extrude(ft).translate((s_ * cx, 0, -ft / 2)).cut(
        cq.Workplane("XY").ellipse(lw / 2, lh / 2).extrude(ft + 2).translate((s_ * cx, 0, -ft / 2 - 1)))
    front = ring if front is None else front.union(ring)
bridge = cq.Workplane("XY").box(br + 2 * rim * 0.6, 5.0, ft - 1.0).translate((0, ob * 0.45, 0))
front = front.union(bridge)
# honeycomb ring: through-cells around each rim at its center line
cells = []
ra, rb = lw / 2 + rim / 2, lh / 2 + rim / 2
n = 34
for s_ in (-1, 1):
    for i in range(n):
        th = 2 * math.pi * (i + 0.5) / n
        x, y = ra * math.cos(th), rb * math.sin(th)
        tang = math.degrees(math.atan2(rb * math.cos(th), -ra * math.sin(th)))
        cells.append(hexcell(s_ * cx + x, y, tang, ft + 2, -ft / 2 - 1))
front = front.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(cells)))
# endpieces and temples
tl, th_, tt = v("temple_len"), v("temple_h"), v("temple_t")
body = front
for s_ in (-1, 1):
    xo = s_ * (cx + oa - 1.0)
    endp = cq.Workplane("XY").box(5.0, 9.0, 8.0).translate((xo + s_ * 0.5, ob * 0.35, -ft / 2 - 2))
    temple = cq.Workplane("XY").box(tt, th_, tl).translate((xo + s_ * 0.5, ob * 0.35, -ft / 2 - 2 - tl / 2 + 3))
    nh = int((tl - 20) // (cell + 1.4))
    tc = []
    for i in range(nh):
        z = -ft / 2 - 2 - 12 - i * (cell + 1.4)
        h = cq.Workplane("XZ").polygon(6, cell).extrude(tt + 2).translate((xo + s_ * 0.5, ob * 0.35 + 0, z))
        # XZ workplane extrudes along -Y; build along x instead with a YZ workplane
        h = cq.Workplane("YZ").polygon(6, cell).extrude(tt + 2).translate((xo + s_ * 0.5 - (tt + 2) / 2, ob * 0.35, z))
        tc.append(h.val())
    temple = temple.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(tc)))
    body = body.union(endp).union(temple)
shape = cq.Workplane("XY").add(body.val())

part = Part(
    slug="hoet-raytech-eos-ti64-honeycomb-eyewear-frame",
    name="Titanium honeycomb spectacle frame (Hoet / Raytech, EOS M 290, Ti64; typical adult frame size)",
    catalog_id="hoet-raytech-eos-ti64-honeycomb-eyewear-frame", material="Ti-6Al-4V", process="LPBF (EOS M 290)",
    grade="D",
    grade_reason="stated: EOS M 290, EOS Titanium Ti64, honeycomb structure (S1). No dimension was found; the frame size is "
                 "a typical adult frame and the honeycomb cell is estimated.",
    sources=S, dims=d,
    plausible=["elliptic lens openings with a 5 mm rim of through hexagonal cells", "a flat bridge bar",
               "straight temples with a row of hexagonal windows, joined to the front by solid endpieces (printed "
               "frames use a hinge or a flexible joint)", "48 x 38 mm lenses, 18 mm bridge, 130 mm temples"],
    pins_down=["EOS M 290, EOS Titanium Ti64, honeycomb structure on a spectacle frame (S1)"],
    still_guessed=["all sizes", "cell pattern and size", "hinge or joint", "rim profile"],
    min_wall=v("wall"), min_hole=cell * math.sqrt(3) / 2, section_axis="x", section_at=-(cx + oa - 0.5), view=(1.3, 0.9, 0.5),
    role="Holds prescription lenses in front of the eyes; the honeycomb keeps the frame light and flexible. Hoet prints "
         "frames on demand, which cut its surplus stock by 30-40 % (S1).",
    method="""
1. S1 gives the machine, material and the honeycomb idea only.
2. A typical adult frame is drawn: two 48 x 38 mm elliptic lens openings with 5 mm rims, an 18 mm gap bridged by a bar,
   and two 130 mm straight temples.
3. A ring of 34 hexagonal through-cells (3.0 mm corner to corner) runs around each rim; each temple has a row of
   hexagonal windows.
""",
    section_suggestion="the front at full size on the T3 plate, standing on its lower edge",
    print_note="""
The frame is about 138 x 48 x 133 mm and does not fit FT-1 whole; print the front alone (about 138 x 48 mm, at 0.8x) lying flat
on the T3 plate, or the whole frame at about 0.4x. The 1.0 mm cell walls are above the 0.40 mm line, and the 2.6 mm
cell openings above the 0.8 mm line.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.03, angtol=0.1)
