"""Lockheed Martin / NASA Juno 3D-printed titanium waveguide brackets (EBM, flown 2011, in orbit at Jupiter since
2016): a palm-size bracket that mounts a rectangular waveguide to the spacecraft. Only 'palm-size', titanium alloy
and the function are published; this is a plausible saddle bracket for WR-75. Issue 430.
Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Juno launches with 3D-printed parts", "Digital Engineering 24/7 (trade press)", "2011",
           "https://www.digitalengineering247.com/article/juno-launches-with-3d-printed-parts", "copyrighted, cited only",
           "Juno carries 3D-printed titanium brackets holding waveguides; printed by electron beam melting"),
    Source("S2", "Juno spacecraft page", "Lockheed Martin", "n/a", "https://www.lockheedmartin.com/en-us/products/juno.html",
           "copyrighted, cited only", "states a dozen printed waveguide brackets in titanium alloy; 'small enough to fit in the palm of your hand' "
           "(via search summaries)"),
    Source("S3", "WR-75 rectangular waveguide: inner 19.05 x 9.525 mm, wall about 1.0 mm", "industry standard", "n/a",
           "https://en.wikipedia.org/wiki/Waveguide_(radio_frequency)", "standard dimensions (cited only)", "guide the bracket holds (assumed)"),
]
d = {
    "guide_w": Dim(21.1, "assumed WR-75 outer width (19.05 + 2 x 1.02 wall)", "assumed"),
    "guide_h": Dim(11.6, "assumed WR-75 outer height (9.525 + 2 x 1.02 wall)", "assumed"),
    "base_l": Dim(80.0, "S2 'fits in the palm of your hand' (palm about 85 mm)", "+-15"),
    "base_w": Dim(44.0, "plausible", "+-10"),
    "base_t": Dim(4.0, "plausible", "+-1.5"),
    "cradle_l": Dim(34.0, "plausible length along the waveguide", "+-10"),
    "wall": Dim(2.5, "plausible", "+-1"),
    "bolt": Dim(5.5, "plausible: clearance for M5 screws on the base", "+-1"),
    "clamp_screw": Dim(3.4, "plausible: M3 clearance for the clamp lugs", "+-0.5"),
}
BL, BW, BT = (d[k].value for k in ("base_l", "base_w", "base_t"))
CL, wall = d["cradle_l"].value, d["wall"].value
gw, gh = d["guide_w"].value, d["guide_h"].value
base = cq.Workplane("XY").box(BL, BW, BT, centered=(True, True, False)).edges("|Z").fillet(6)
base = base.cut(cq.Workplane("XY").pushPoints([(sx * (BL / 2 - 8), sy * (BW / 2 - 8)) for sx in (-1, 1) for sy in (-1, 1)])
                .circle(d["bolt"].value / 2).extrude(BT))
# lightening pockets in the base ends
for sx in (-1, 1):
    base = base.cut(cq.Workplane("XY").box(10, BW - 22, BT - 1.5, centered=(True, True, False)).translate((sx * (BL / 2 - 22), 0, 1.5)).edges("|Z").fillet(2))
# saddle: block with a channel the size of the waveguide, standing on the base, axis along Y
cw, ch = gw + 2 * wall, gh + wall + 2.0
cradle = cq.Workplane("XY").box(cw, CL, ch + 4, centered=(True, True, False)).translate((0, 0, BT))
chan = cq.Workplane("XY").box(gw, CL + 2, gh, centered=(True, True, False)).translate((0, 0, BT + 2.0))
cradle = cradle.cut(chan)
# clamp lugs on both sides of the channel, M3 holes
lugs = cq.Workplane("XY").box(cw + 2 * 8, CL - 6, 3.0, centered=(True, True, False)).translate((0, 0, BT + 2.0 + gh - 1.5))
lugs = lugs.cut(chan)
lugs = lugs.cut(cq.Workplane("XY").pushPoints([(sx * (gw / 2 + wall + 3.5), sy * (CL / 2 - 8)) for sx in (-1, 1) for sy in (-1, 1)])
                .circle(d["clamp_screw"].value / 2).extrude(BT + 20))
# triangular gussets from the saddle to the base ends along X
g = cq.Workplane("YZ").polyline([(-CL / 2 + 2, BT), (CL / 2 - 2, BT), (CL / 2 - 2, BT + 12), (-CL / 2 + 2, BT + 12)]).close().extrude(1)
solid = base.union(cradle).union(lugs)
for sx in (-1, 1):
    web = (cq.Workplane("XZ").polyline([(sx * (cw / 2), BT), (sx * (BL / 2 - 14), BT), (sx * (cw / 2), BT + 14)]).close()
           .extrude(2.5, both=True))
    solid = solid.union(web)
solid = solid.cut(chan)

part = Part(
    slug="lockheed-juno-waveguide-mounting-brackets",
    name="Juno waveguide bracket (plausible saddle bracket for WR-75, palm size)",
    catalog_id="lockheed-juno-waveguide-mounting-brackets",
    material="Ti-6Al-4V (titanium alloy; grade not stated)", process="EBM in the original; LPBF here", grade="D",
    grade_reason="the only published geometry is 'palm-size', titanium, holds a waveguide (S1, S2); everything drawn is "
                 "plausible.",
    sources=S, dims=d,
    plausible=["the whole shape: base 80 x 44 x 4 mm, a saddle for WR-75, clamp lugs, gussets, lightening pockets, holes"],
    pins_down=["titanium alloy, electron-beam-melted, holds a rectangular waveguide, palm size (about 85 mm) (S1, S2)"],
    still_guessed=["every dimension and the actual shape (the originals were topology-optimized for the printer)",
                   "the alloy grade, mass"],
    min_wall=wall, min_hole=d["clamp_screw"].value, section_axis="x", view=(1.2, -1.2, 0.9),
    role="Mounting bracket that holds a rectangular waveguide to Juno's structure; Juno's printed titanium brackets "
         "were among the first flown printed metal parts.",
    method="""
1. Size from 'palm-size' (80 mm). Guide assumed WR-75 (outer 21.1 x 11.6 mm).
2. Base plate with four M5 holes and lightening pockets, a saddle block with a channel for the guide, clamp lugs
   with M3 holes, two gusset webs. All plausible.
""",
    section_suggestion="the saddle block and clamp lugs cut at 11 mm height (about 80 x 44 x 11 mm), full size on the T3 plate",
    print_note="""
The bracket is 80 x 44 x 24 mm: it fits the T3 plate in plan (usable 108 x 47 mm) but at 24 mm tall exceeds the 11 mm
builds; the whole part fits the T3 plate at 0.45 scale, or the D40 plate only at 0.4. Full-size option: cut the bracket
at 11 mm height (base, lugs, the lower half of the saddle channel) to test the 2.5 mm walls, the M3 lug holes and the
channel. The original was electron-beam melted (Arcam), whose layer and feature size differ from FT-1's LPBF;
Ti-6Al-4V is not an FT-1 alloy yet, so use AlSi10Mg as a stand-in.""",
)
if __name__ == "__main__":
    finish(part, solid, HERE, tol=0.05, angtol=0.2)
