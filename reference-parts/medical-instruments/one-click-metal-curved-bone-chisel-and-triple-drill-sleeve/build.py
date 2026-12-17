"""One Click Metal's LPBF curved bone-cutting chisel and triple drill sleeve (Metal AM magazine, Jan 2026), drawn as one
plate with both instruments. The press item gives only what each tool is; all sizes are typical-instrument estimates.
Reconstruction for digital-alloy-lab issue 580. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "One Click Metal showcases surgical tools made with Additive Manufacturing", "Metal AM magazine", "2026-01-06",
           "https://www.metal-am.com/one-click-metal-showcases-surgical-tools-made-with-additive-manufacturing/",
           "copyrighted, cited only",
           "existence and function: a curved bone-cutting chisel for orthopedic work and a triple drill sleeve that aligns "
           "drill paths during screw placement (search snippet; the page refused the runner, photos not viewed)"),
    Source("S2", "One Click Metal enables patient-specific implants at Lerdsin Hospital", "Metal AM magazine", "2026-01-29",
           "https://www.metal-am.com/one-click-metal-enables-patient-specific-implants-at-lerdsin-hospital/",
           "copyrighted, cited only", "the machine class: laser powder bed fusion with 200 W fiber lasers (snippet)"),
]
d = {
    "chisel_len": Dim(110.0, "est.: osteotome blade plus integral handle, typical 100-150 mm", "+-30 mm"),
    "blade_w": Dim(15.0, "est.: curved osteotome blade width, typical 10-20 mm", "+-5 mm"),
    "blade_t": Dim(1.5, "est.: blade thickness (0.2 mm above FT-1's 0.40 mm wall line)", "+-0.5 mm"),
    "blade_len": Dim(35.0, "est.: curved cutting blade length", "+-10 mm"),
    "blade_arc_r": Dim(30.0, "est.: blade curvature radius across its width (a gouge-like curved chisel)", "+-10 mm"),
    "handle_d": Dim(12.0, "est.: round integral handle diameter", "+-3 mm"),
    "sleeve_len": Dim(30.0, "est.: sleeve body length along the drill axes", "+-8 mm"),
    "sleeve_w": Dim(26.0, "est.: sleeve block width across three bores", "+-6 mm"),
    "sleeve_t": Dim(9.0, "est.: sleeve block thickness", "+-3 mm"),
    "bore_d": Dim(3.0, "est.: bore for a 2.5 mm drill (3.2 mm screws' pilot) with 0.5 mm clearance", "+-0.5 mm"),
    "bore_pitch": Dim(8.0, "est.: center distance of adjacent bores", "+-2 mm"),
    "bore_splay_deg": Dim(8.0, "est.: outer bores diverge from the center one by this angle (aligns screw paths)", "+-4 deg", unit="deg"),
}
v = lambda k: float(d[k].value)

# chisel: along +x, blade (curved plate) at x 0..blade_len, round handle behind it
bl, bw, bt, ar, hd = v("blade_len"), v("blade_w"), v("blade_t"), v("blade_arc_r"), v("handle_d")
half = math.asin(bw / 2 / ar)
ring = (cq.Workplane("YZ").center(0, ar).circle(ar + bt / 2).circle(ar - bt / 2).extrude(bl))  # tube, axis x, axis at z=ar
wedge = (cq.Workplane("YZ").polyline([(0, ar), (-(ar + 2) * math.sin(half), ar - (ar + 2) * math.cos(half)),
                                      ((ar + 2) * math.sin(half), ar - (ar + 2) * math.cos(half))]).close().extrude(bl))
blade = ring.intersect(wedge)
# bevel the cutting edge: cut a wedge off the outer face over the last 3 mm
bevel = (cq.Workplane("XZ").polyline([(0, -0.5), (3.0, -0.5), (0, bt + 0.2)]).close().extrude(bw, both=True))
blade = blade.cut(bevel.translate((0, 0, 0)))
shaft = cq.Workplane("YZ").workplane(offset=bl).center(0, 0).circle(3.0).extrude(25.0)
handle = cq.Workplane("YZ").workplane(offset=bl + 25.0).circle(hd / 2).extrude(v("chisel_len") - bl - 25.0)
chisel = blade.union(shaft).union(handle)

# sleeve: block with three bores
sl, sw, st = v("sleeve_len"), v("sleeve_w"), v("sleeve_t")
blk = cq.Workplane("XY").box(sw, st, sl, centered=(True, True, False))
for i, ang in enumerate((-v("bore_splay_deg"), 0.0, v("bore_splay_deg"))):
    cyl = (cq.Workplane("XY").circle(v("bore_d") / 2).extrude(sl + 10).translate((0, 0, -5))
           .rotate((0, 0, sl / 2), (0, 1, 0 + sl / 2), ang)).translate(((i - 1) * v("bore_pitch"), 0, 0))
    blk = blk.cut(cyl)
sleeve = blk.rotate((0, 0, 0), (0, 1, 0), 90).translate((sl + 10, 25.0, 0)).translate((0, 0, sw / 2))
shape = cq.Workplane("XY").add(cq.Compound.makeCompound([chisel.val(), sleeve.val()]))
assert chisel.val().isValid() and sleeve.val().isValid()

part = Part(
    slug="one-click-metal-curved-bone-chisel-and-triple-drill-sleeve",
    name="LPBF curved bone-cutting chisel and triple drill sleeve (One Click Metal, 2026 showcase)",
    catalog_id="one-click-metal-curved-bone-chisel-and-triple-drill-sleeve", material="316L", process="LPBF",
    grade="D",
    grade_reason="The press item states only the two instrument types and their function; no dimension, alloy or drawing is "
                 "published and the photos were not viewed. Every size is estimated from typical osteotomes and drill "
                 "guides. The alloy is also assumed (316L).",
    sources=S, dims=d,
    plausible=["every dimension", "316L as the alloy", "a gouge-shaped blade with a 3 mm bevel", "three bores splayed by 8 deg",
               "the two instruments are drawn 25 mm apart side by side in one file for convenience; they are separate parts"],
    pins_down=["a curved chisel and a three-bore drill sleeve are LPBF instruments of one maker (S1)",
               "printed on a 200 W fiber-laser LPBF system (S2)"],
    still_guessed=["all dimensions", "alloy", "whether the sleeve bores are parallel or splayed", "handle shape"],
    min_wall=bt, min_hole=v("bore_d"), section_axis="y", section_at=25.0, view=(1, -1.1, 0.8),
    role="Patient-specific orthopedic instruments printed in a hospital: the chisel cuts bone along a planned curved line and "
         "the sleeve holds three drill paths for screw placement.",
    method="""
1. S1 names the two tools; no numbers are published, so both are drawn as typical instruments (est.).
2. Chisel: a 35 mm long blade cut from a thin cylindrical shell (30 mm radius, 15 mm chord), a 3 mm bevel at the edge, a 6 mm
   round shaft and a 12 mm handle, 110 mm in all.
3. Sleeve: a 26 x 9 x 30 mm block with three 3 mm bores 8 mm apart, outer two splayed 8 deg. Laid on its side beside the chisel.
""",
    section_suggestion="the whole triple drill sleeve (about 30 x 26 x 9 mm) at full size, and the chisel blade end (35 mm)",
    print_note="""
The sleeve (30 x 26 x 9 mm) fits the D40 plate whole; the chisel is 110 mm long, just over the T3 plate (108 mm usable), so print
its 35 mm blade and shaft only. The 1.5 mm blade is above FT-1's 0.40 mm wall line; the 3 mm bores are well above the
0.8 mm hole line, so the sleeve checks bore roundness over 30 mm of depth. Print the sleeve with its bores vertical.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.1)
