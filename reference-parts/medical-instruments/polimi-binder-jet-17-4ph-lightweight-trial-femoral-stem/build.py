"""Lightweight hollow trial femoral stem (hip arthroplasty sizing trial), 18 mm size, binder-jet 17-4PH, from Candidori et
al. 2025 (Politecnico di Milano). Reconstruction for digital-alloy-lab issue 580. The 18 mm diameter, 2 mm wall, three
internal ribs, rounded distal tip with three openings and a proximal manipulator interface are stated in the text; the
length and the shapes of the tip, openings and interface are scaled from the paper's close-up photo of the shorter
printed stem (fig. 15a), using the stated 18 mm diameter (grade C).
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Manufacturing of surgical instruments by Binder Jetting 3D printing: a feasibility study "
           "(Prog Addit Manuf)", "Candidori S, Cocchi L, Mariani M, Bestetti M, Vigano R, Graziosi S, Lecis N "
           "(Politecnico di Milano; parts printed by Aidro on a Desktop Metal Shop System)", "2025",
           "https://doi.org/10.1007/s40964-025-01259-2", "copyrighted, cited only (read through the lab's browser rig)",
           "sec. 3.3.2: 18 mm diameter of a 13-24 mm range, body hollowed to 2 mm, three internal ribs, three openings "
           "in the distal tip, about 43 % lighter (longest sample), printed horizontally; fig. 5a: original and "
           "lightweight design renders with the cross-section (three ribs meeting on the axis); fig. 15a: photos of "
           "the two printed stems and a close-up of the shorter one from above"),
]
# Fig. 15a close-up of the shorter stem, scaled from the stated 18 mm body diameter (360 px): 20.0 px/mm
d = {
    "od": Dim(18.0, "S1 sec. 3.3.2 (stated): size 18 mm, one of 13-24 mm", "+-0.1 mm"),
    "wall": Dim(2.0, "S1 sec. 3.3.2 (stated): body hollowed to a thickness of 2 mm", "design"),
    "rib_n": Dim(3, "S1 sec. 3.3.2 (stated): three internal ribs; fig. 5a cross-section: they meet on the axis",
                 "exact", unit="count"),
    "rib_t": Dim(1.6, "S1 fig. 5a cross-section, scaled from the 18 mm ring", "+-0.4 mm"),
    "length": Dim(52.5, "S1 fig. 15a close-up, scaled: 1050 px apex to proximal end at 20.0 px/mm (shorter sample)",
                  "+-2 mm"),
    "long_length": Dim(74.0, "S1 fig. 15a photo of both stems: the longer is about 1.41 times the shorter (est.)",
                       "+-7 mm"),
    "tip_len": Dim(12.7, "S1 fig. 15a, scaled: ogive tip 255 px from the apex to the cylinder", "+-1 mm"),
    "tip_flat": Dim(4.0, "S1 fig. 5a and 15a: small flat at the apex, about 4 mm across", "+-1 mm"),
    "open_len": Dim(11.5, "S1 fig. 15a, scaled: each opening about 230 px long along the tip", "+-1.5 mm"),
    "open_w": Dim(4.0, "S1 fig. 15a, scaled: openings about 80 px wide", "+-1 mm"),
    "prox_start": Dim(37.8, "S1 fig. 15a, scaled: the proximal interface begins 755 px from the apex", "+-1 mm"),
    "prox_w": Dim(13.0, "S1 fig. 15a, scaled: proximal block 260 px across (narrower than the body)", "+-1 mm"),
    "window": Dim(3.2, "S1 fig. 15a, scaled: transverse window 64 px long (and 8 mm across, 160 px)", "+-0.5 mm"),
    "channel_w": Dim(4.5, "S1 fig. 15a, scaled: the fork's channel 90 px wide between two prongs", "+-0.7 mm"),
}
v = lambda k: float(d[k].value)
R, w = v("od") / 2, v("wall")
Lt, L = v("tip_len"), v("length")
xp = v("prox_start")
rf = v("tip_flat") / 2


def ogive(r_out, n=24):
    """Tangent-ogive tip profile from the flat at x = 0 to the cylinder at x = Lt, radius r_out (XY, y = radius)."""
    # circular arc through (0, rf) tangent to y = r_out at x = Lt: center (Lt, r_out - rho)
    rho = ((Lt) ** 2 + (r_out - rf) ** 2) / (2 * (r_out - rf))
    pts = []
    for i in range(n + 1):
        x = Lt * i / n
        y = (r_out - rho) + math.sqrt(max(rho ** 2 - (Lt - x) ** 2, 0.0))
        pts.append((x, max(y, 0.0)))
    return pts


def revolve_profile(r_out, x_end):
    prof = [(0.0, 0.0)] + ogive(r_out) + [(x_end, r_out), (x_end, 0.0)]
    return cq.Workplane("XY").polyline(prof).close().revolve(360, (0, 0, 0), (1, 0, 0))


outer = revolve_profile(R, xp)
inner = revolve_profile(R - w, xp - 2.0).translate((w * 0.9, 0, 0))   # the tip wall about as thick as the body wall
stem = outer.cut(inner)
# three ribs 120 deg apart, meeting on the axis, from the tip cavity to the proximal cap
rib_len = xp - 2.0 - (Lt * 0.55)
for i in range(int(v("rib_n"))):
    rib = (cq.Workplane("XY").box(rib_len, v("rib_t"), R - w + 0.3, centered=(False, True, False))
           .translate((Lt * 0.55, 0, 0)).rotate((0, 0, 0), (1, 0, 0), 90 + 120 * i))
    stem = stem.union(rib)
# three slot openings through the tip wall, between the ribs (60 deg off each rib)
for i in range(3):
    ang = 90 + 60 + 120 * i
    slot = (cq.Workplane("XY").box(v("open_len"), v("open_w"), R + 2, centered=(False, True, False))
            .edges("|Z").fillet(v("open_w") / 2 - 0.05)
            .translate((1.2, 0, 0)).rotate((0, 0, 0), (1, 0, 0), ang))
    stem = stem.cut(slot)
# proximal interface: a block narrower than the body (13 mm), split into a fork by a 4.5 mm channel, with a
# transverse window at its root (S1 fig. 15a)
pw = v("prox_w")
block = cq.Workplane("XY").box(L - xp, pw, pw, centered=(False, True, True)).translate((xp, 0, 0)).edges("|X").fillet(1.5)
block = block.cut(cq.Workplane("XY").box(L - xp - v("window") + 1, v("channel_w"), pw + 2, centered=(False, True, True))
                  .translate((xp + v("window") + 0.0, 0, 0)))
block = block.cut(cq.Workplane("XY").box(v("window"), 8.0, pw + 2, centered=(False, True, True)).translate((xp, 0, 0)))
stem = stem.union(block)
shape = stem.translate((0, 0, R))
assert shape.val().isValid()

part = Part(
    slug="polimi-binder-jet-17-4ph-lightweight-trial-femoral-stem",
    name="Lightweight hollow trial femoral stem, 18 mm size, shorter of the two printed (binder-jet 17-4PH, "
         "Politecnico di Milano study)",
    catalog_id="polimi-binder-jet-17-4ph-lightweight-trial-femoral-stem", material="17-4PH", process="binder jet",
    grade="C",
    grade_reason="S1 states the 18 mm diameter, the 2 mm wall, the three ribs and the three tip openings; the length "
                 "(52.5 mm for the shorter stem), the ogive tip, the openings and the forked proximal block are scaled "
                 "from S1's close-up photo (fig. 15a) using that 18 mm diameter, and the rib layout comes from the "
                 "fig. 5a cross-section. The fork's depth and the window's exact shape are estimates.",
    sources=S, dims=d,
    plausible=["the fork and window depth through the block", "a 13 mm square proximal block with 1.5 mm rounded edges",
               "slot-shaped openings 60 deg off each rib", "the tip wall as thick as the body wall"],
    pins_down=["18 mm OD, 2 mm wall, three ribs meeting on the axis, three tip openings (S1)",
               "the shorter printed stem is about 52.5 mm long with a 12.7 mm ogive tip (S1 fig. 15a, scaled)",
               "the longer printed stem is about 74 mm (fig. 15a, ratio of the two)"],
    still_guessed=["the longer stem (not drawn)", "fork depth and window shape", "the separate Live Sinter supports"],
    min_wall=w, min_hole=v("channel_w"), section_axis="y", section_at=0.0, view=(1, -1.1, 0.9),
    role="A femoral trial (sizing) stem in a hip instrument set: the surgeon seats it in the broached canal to pick "
         "the stem size. It carries no load, so the study hollowed it to save weight, with ribs to keep it from sagging "
         "in the sintering furnace and openings in the tip to let the loose powder out.",
    method="""
1. S1's text gives the 18 mm diameter, the 2 mm wall, three internal ribs, three openings in the rounded tip and a
   proximal interface; fig. 5a's cross-section shows the three ribs meeting on the axis.
2. S1 fig. 15a has a close-up of the shorter printed stem from above. Its body is 360 px across, the stated 18 mm, so
   the photo is 20.0 px/mm: the stem is 1050 px (52.5 mm) long, the ogive tip 12.7 mm, each opening about 11.5 x 4 mm,
   and the proximal block 13 mm across from 37.8 mm, with a 3.2 mm transverse window and a 4.5 mm fork channel.
3. The tip is a tangent ogive down to a 4 mm flat; the body is hollowed to 2 mm; the ribs run from the tip cavity to
   the proximal cap; the openings are cut between the ribs.
""",
    section_suggestion="the distal 14 mm (tip, openings and ribs) standing on its cut face on the D25 sleeve",
    print_note="""
The stem is 18 mm across, more than the T3 plate's 11 mm build height and the D40 plate's 15 mm, so it cannot print
whole on FT-1 in any direction. Print the distal 14 mm standing on its cut face on the D25 sleeve (the 18 mm circle fits
its 20.8 mm): the ogive tip, the three openings and the rib junction, which are what the study's sintering supports and
powder removal were about. The 2 mm wall, 1.6 mm ribs and 4 mm openings are well above FT-1's limits. 17-4PH is one
of FT-1's steels; the original was binder jetted and sintered.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.1)
