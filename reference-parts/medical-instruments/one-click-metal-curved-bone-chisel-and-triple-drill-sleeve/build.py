"""One Click Metal's LPBF curved bone chisel and triple drill sleeve (Metal AM magazine, Jan 2026), drawn as one file with
both instruments side by side. The article and its photos were read in the Wayback copy (metal-am.com refuses the runner).
The shapes follow the photos; nothing in the article gives a size, so every dimension is estimated (grade D).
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
           "text and photos read on 2026-12-18 in the Wayback copy of 2026-01-09: hospitals such as Lerdsin Hospital in "
           "Bangkok use metal AM to prototype surgical instruments, among them a curved chisel that cuts, shapes or removes "
           "bone and a triple drill sleeve that keeps drilling aligned when placing screws; photos of both (no scale). "
           "Names 316L and Ti6Al4V as the usual alloys for reusable instruments, not which one these are"),
    Source("S2", "One Click Metal enables patient-specific implants at Lerdsin Hospital", "Metal AM magazine", "2026-01-29",
           "https://www.metal-am.com/one-click-metal-enables-patient-specific-implants-at-lerdsin-hospital/",
           "copyrighted, cited only", "read on 2026-12-18 in the Wayback copy of 2026-01-30: the hospital's on-site PBF-LB "
           "machine from One Click Metal, with 200 W fiber lasers"),
]
# Proportions read from S1's two photos (580 x 350 px, oblique views, foreshortening ignored):
#  sleeve: outer tube about 288 px long and 40 px across; collar 55 px across and 15 px wide at its end; a second collar
#          48 px across, 14 px wide, 30 px further back; a 22 px rod 55 px long ending in a 30 px knob 12 px thick; an 18 px
#          handle: a 50 px stub out from the second collar, then about 190 px at roughly 60 deg to the axis toward the knob.
#  chisel: a knob, a 140 px handle 25 px wide with two long slots, then an 18 px blade, straight for 125 px and curving
#          through about 50 deg over 230 px.
# Scales assumed: outer tube 10 mm (4 px/mm); chisel handle 10 mm (2.5 px/mm).
d = {
    "tube_od": Dim(10.0, "est.: outer sleeve diameter (assumed; it sets the sleeve photo's scale at 4 px/mm)", "+-3 mm"),
    "tube_id": Dim(7.2, "est.: outer sleeve bore, open at the tip in S1's photo", "+-2 mm"),
    "tube_len": Dim(72.0, "S1 photo, est. scale: outer tube 288 px at 4 px/mm", "+-20 mm"),
    "collar_a_d": Dim(13.8, "S1 photo, est. scale: 55 px", "+-4 mm"),
    "collar_b_d": Dim(12.0, "S1 photo, est. scale: 48 px", "+-4 mm"),
    "rod_d": Dim(5.5, "S1 photo, est. scale: inner rod 22 px", "+-2 mm"),
    "knob_d": Dim(7.5, "S1 photo, est. scale: knob 30 px", "+-2 mm"),
    "handle_d": Dim(4.5, "S1 photo, est. scale: handle 18 px", "+-1.5 mm"),
    "handle_len": Dim(47.0, "S1 photo, est. scale: long arm about 190 px after a 12 mm stub", "+-15 mm"),
    "handle_deg": Dim(60.0, "S1 photo: long arm at roughly 60 deg to the sleeve axis, toward the knob end", "+-15 deg", unit="deg"),
    "ch_handle_w": Dim(10.0, "est.: chisel handle width (assumed; it sets the chisel photo's scale at 2.5 px/mm)", "+-3 mm"),
    "ch_handle_t": Dim(8.0, "est.: chisel handle thickness (the photo shows one face)", "+-3 mm"),
    "ch_handle_len": Dim(56.0, "S1 photo, est. scale: handle 140 px", "+-15 mm"),
    "slot_w": Dim(2.0, "S1 photo, est.: two long slots side by side along the handle", "+-0.7 mm"),
    "blade_w": Dim(7.2, "S1 photo, est. scale: blade 18 px", "+-2.5 mm"),
    "blade_t": Dim(2.5, "est.: blade thickness (not visible in the photo)", "+-1 mm"),
    "blade_straight": Dim(50.0, "S1 photo, est. scale: straight blade 125 px", "+-15 mm"),
    "blade_arc_r": Dim(105.0, "S1 photo, est. scale: blade curves through about 50 deg over 230 px", "+-35 mm"),
    "blade_arc_deg": Dim(50.0, "S1 photo: the blade turns through about 50 deg", "+-12 deg", unit="deg"),
}
v = lambda k: float(d[k].value)

# ---- chisel, along +x in the XZ plane: knob (x < 0), slotted handle, tapered neck, straight blade, curved blade (down)
hw, ht, hl = v("ch_handle_w"), v("ch_handle_t"), v("ch_handle_len")
bw, bt = v("blade_w"), v("blade_t")
knob = (cq.Workplane("YZ").workplane(offset=-9.0).circle(6.0).extrude(4.0)
        .union(cq.Workplane("YZ").workplane(offset=-5.0).circle(3.0).extrude(5.5)))
handle = cq.Workplane("XY").box(hl, hw, ht, centered=(False, True, True))
sw, sl = v("slot_w"), hl - 14.0
for yc in (-(sw / 2 + 1.0), sw / 2 + 1.0):  # two through-slots across the thickness, 2 mm web between them
    handle = handle.cut(cq.Workplane("XY").box(sl, sw, ht + 2, centered=(False, True, True)).translate((7.0, yc, 0)))
handle = handle.union(knob)
x1 = hl
neck = (cq.Workplane("YZ").workplane(offset=x1).rect(hw, ht).workplane(offset=10.0).rect(bw, bt).loft(combine=True))
x2 = x1 + 10.0
straight = cq.Workplane("XY").box(v("blade_straight"), bw, bt, centered=(False, True, True)).translate((x2, 0, 0))
x3 = x2 + v("blade_straight")
R, A = v("blade_arc_r"), v("blade_arc_deg")
# revolve the blade section (in the YZ plane at x3) about a y-parallel axis R below it: the blade bends down (-z)
arc = (cq.Workplane("YZ").workplane(offset=x3).rect(bw, bt)
       .revolve(A, (0, -R, 0), (1, -R, 0)))
chisel = handle.union(neck).union(straight).union(arc)

# ---- triple drill sleeve, axis along +x (open tip at x = 0, knob at the far end), set 35 mm off the chisel in +y
r_t, r_b = v("tube_od") / 2, v("tube_id") / 2
L = v("tube_len")
prof = [(0, r_b), (0, r_t), (L, r_t), (L, v("collar_a_d") / 2), (L + 4.0, v("collar_a_d") / 2), (L + 4.0, 4.5),
        (L + 11.0, 4.5), (L + 11.0, v("collar_b_d") / 2), (L + 14.5, v("collar_b_d") / 2), (L + 14.5, v("rod_d") / 2),
        (L + 28.0, v("rod_d") / 2), (L + 28.0, v("knob_d") / 2), (L + 31.0, v("knob_d") / 2), (L + 31.0, 0),
        (L - 2.0, 0), (L - 2.0, r_b)]
body = cq.Workplane("XY").polyline(prof).close().revolve(360, (0, 0, 0), (1, 0, 0))
hx = L + 12.75  # handle leaves the second collar
hr = v("handle_d") / 2
stub_end = cq.Vector(hx, 18.0, 0)
ang = math.radians(v("handle_deg"))
arm_end = stub_end + cq.Vector(math.cos(ang), math.sin(ang), 0) * v("handle_len")
def rod(a, b, r):
    a, b = cq.Vector(*a), cq.Vector(*b)
    n = b - a  # both handle rods lie in the XY plane, so z x n is never zero
    return cq.Workplane(cq.Plane(origin=a, xDir=cq.Vector(0, 0, 1).cross(n), normal=n)).circle(r).extrude(n.Length)
stub = rod((hx, 0, 0), stub_end.toTuple(), hr)
arm = rod(stub_end.toTuple(), arm_end.toTuple(), hr)
elbow = cq.Workplane("XY").sphere(hr).translate(stub_end.toTuple())
tip = cq.Workplane("XY").sphere(hr).translate(arm_end.toTuple())
sleeve = body.union(stub).union(arm).union(elbow).union(tip).translate((0, 35.0, 0))
assert chisel.val().isValid() and sleeve.val().isValid()
shape = cq.Workplane("XY").add(cq.Compound.makeCompound([chisel.val(), sleeve.val()]))

part = Part(
    slug="one-click-metal-curved-bone-chisel-and-triple-drill-sleeve",
    name="LPBF curved bone chisel and triple drill sleeve (One Click Metal, 2026 showcase)",
    catalog_id="one-click-metal-curved-bone-chisel-and-triple-drill-sleeve", material="316L", process="LPBF",
    grade="D",
    grade_reason="S1's text says what the two instruments are and its photos show their shapes, but no dimension, scale or "
                 "alloy is given. The shapes follow the photos; every size comes from an assumed scale (a 10 mm sleeve "
                 "tube and a 10 mm chisel handle) and is an estimate. The alloy is assumed (316L).",
    sources=S, dims=d,
    plausible=["every dimension, from the assumed scales", "316L as the alloy",
               "the sleeve read as three nested parts (outer tube, a collared middle sleeve and a knobbed inner rod), "
               "fused into one body here", "the chisel blade curving in its thickness plane",
               "the two instruments are drawn 35 mm apart in one file; they are separate parts"],
    pins_down=["a curved bone chisel and a triple drill sleeve, LPBF instruments that hospitals such as Lerdsin Hospital "
               "prototype with One Click Metal machines (S1)",
               "their shapes (S1 photos): a knobbed chisel handle with two long slots and a blade that curves along its "
               "length; a long open tube with two collars, a knobbed inner rod and a bent side handle",
               "Lerdsin's on-site PBF-LB machine has 200 W fiber lasers (S2)"],
    still_guessed=["all dimensions", "alloy", "the blade's cutting bevel (not drawn)",
                   "how the sleeve's parts nest inside the outer tube", "the chisel handle's cross-section"],
    min_wall=(v("tube_od") - v("tube_id")) / 2, min_hole=v("slot_w"), section_axis="y", section_at=35.0,
    view=(1, -1.1, 0.8),
    role="Orthopedic instruments that hospitals such as Lerdsin Hospital in Bangkok prototype on their own LPBF machine: "
         "the curved chisel cuts, shapes or removes bone, and the triple drill sleeve keeps the drill aligned when "
         "drilling into bone for fixation screws.",
    method="""
1. S1's text names the two tools and its two photos show their shapes; no number is published. Proportions were read
   from the photos in pixels and scaled by an assumed 10 mm sleeve tube (4 px/mm) and 10 mm chisel handle (2.5 px/mm).
2. Chisel: a 12 mm knob, a 56 x 10 x 8 mm handle with two 2 mm through-slots, a 10 mm neck tapering to a 7.2 x 2.5 mm
   blade, straight for 50 mm and then curving down through 50 deg on a 105 mm radius; about 206 mm long.
3. Sleeve: a 72 mm tube, 10 mm across with a 7.2 mm bore open at the tip, a 13.8 mm collar, a 9 mm middle sleeve with a
   12 mm collar, and a 5.5 mm rod ending in a 7.5 mm knob, 103 mm in all. A 4.5 mm handle leaves the second collar, runs
   18 mm out from the axis and then 47 mm at 60 deg toward the knob end.
""",
    section_suggestion="the chisel's slotted handle (56 x 10 x 8 mm) or the sleeve's first 40 mm of tube, each lying flat "
                       "on the T3 plate",
    print_note="""
Neither instrument fits FT-1 whole: the chisel is about 206 mm long and the sleeve with its handle about 110 x 68 mm.
The chisel's slotted handle (56 x 10 x 8 mm, without its knob) fits the T3 plate lying flat and tests the 2 mm slots and
webs; the sleeve's first 40 mm of tube (10 mm across) fits it too and tests the 1.4 mm tube wall and the 7.2 mm bore.
316L is a stand-in for an alloy S1 does not name.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.1)
