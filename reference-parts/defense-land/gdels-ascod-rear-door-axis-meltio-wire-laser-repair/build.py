"""Rear access door axis (hinge shaft) of a GDELS armored vehicle (an ASCOD, per Meltio's FAQ), whose damaged thread
was cut away and rebuilt in 316LSi by wire-laser DED at the European Defence Agency's AM Village (Albacete). Repair
reconstruction for issue 575: no photo or dimension of the axis is published (the page's image is an illustration
of the vehicle), so the axis is drawn as a turned hinge shaft with a threaded end, sized so the rebuilt end matches
the stated 22 minutes of laser-on time. Every dimension is an estimate (grade D). Run with the CadQuery env:
python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Point of need manufacturing: Metal Additive Manufacturing in Defense", "Meltio", "2026-05",
           "https://meltio3d.com/point-of-need-manufacturing-metal-additive-manufacturing-in-defense/",
           "copyrighted, cited only",
           "'Combat damage repair: GDELS vehicle door axis': an axis supporting the rear access door, under constant "
           "wear from the heavy door; 'the thread was damaged, making assembly impossible'; 'Traditionally, this is "
           "manufactured by turning an oversized bar stock'; 'Meltio eliminated the damaged area entirely and the "
           "geometry was rebuilt with 316LSi Stainless Steel'; total print time 41 min 12 s, 21 min 57 s of active "
           "laser; the image placed with it (AM_village_5) is an illustration of a GDELS tracked vehicle, not the "
           "part; the FAQ names 'ASCOD door axes' (the catalog's meltio3d.com/?p=92136 redirects here)"),
    Source("S2", "On-demand repair and manufacturing (Meltio defense)", "Meltio", "unknown",
           "https://meltio3d.com/meltio-defense", "copyrighted, cited only",
           "mentions ASCOD door axes among Spanish armored-vehicle spare parts; no dimensions"),
]
d = {
    "pin_d": Dim(40.0, "est.: hinge-pin diameter for a heavy armored rear door (ASCOD's rear door is a large "
                       "single door)", "+-30 %"),
    "length": Dim(260.0, "est.: through two or three hinge knuckles", "+-35 %"),
    "head_d": Dim(56.0, "est.: head collar at the unthreaded end", "+-25 %"),
    "head_l": Dim(12.0, "est.: head collar length", "+-30 %"),
    "thread_d": Dim(30.0, "est.: M30 x 3.5 thread for the retaining nut; with the rebuilt length below, the deposit "
                          "(as built about 32 mm across) is about 24 cm3, 0.19 kg of 316LSi, which a wire-laser head "
                          "lays in about 22 min at about 0.5 kg/h, matching S1's laser-on time", "+-25 %"),
    "thread_l": Dim(30.0, "est.: threaded length (see thread_d)", "+-30 %"),
    "pitch": Dim(3.5, "M30 coarse pitch (drawn as rings, not a helix)", "+-0.5 mm"),
    "undercut_l": Dim(6.0, "est.: thread run-out groove at the shoulder", "+-3 mm"),
    "deposit_extra": Dim(1.0, "est.: radial machining allowance on the as-deposited end (not modeled; the model shows "
                              "the machined thread)", "+-1 mm"),
    "grease_d": Dim(6.0, "est.: cross hole for a cotter pin through the threaded end", "+-2 mm"),
}
v = lambda k: float(d[k].value)
R, L, Rh, Lh = v("pin_d") / 2, v("length"), v("head_d") / 2, v("head_l")
rt, Lt, p, uc = v("thread_d") / 2, v("thread_l"), v("pitch"), v("undercut_l")
h = 0.6 * p  # drawn thread depth

# axis along z while building (head at z = 0, threaded end at z = L), then laid along x
x_sh = L - Lt - uc  # shoulder where the thread section starts (the repair's cut plane)
base_pts = [(0, 0), (Rh, 0), (Rh, Lh), (R, Lh), (R, x_sh), (0, x_sh)]
base = cq.Workplane("XZ").polyline(base_pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
try:
    base = base.faces("<Z").edges().chamfer(1.5)
except Exception:
    pass
# the deposit: undercut, threaded length and end chamfer, rebuilt by wire-laser DED on the cut stub, then machined
dep = [(0, x_sh), (rt - h, x_sh), (rt - h, x_sh + uc)]
z = x_sh + uc
n = int(Lt // p)
for _ in range(n):
    dep += [(rt, z + p / 2), (rt - h, z + p)]
    z += p
dep += [(rt - h, L), (0, L)]
deposit = cq.Workplane("XZ").polyline(dep).close().revolve(360, (0, 0, 0), (0, 1, 0))
body = base.union(deposit)
body = body.cut(cq.Workplane("YZ").center(0, L - 6.0).circle(v("grease_d") / 2).extrude(R, both=True))
body = body.rotate((0, 0, 0), (0, 1, 0), 90)  # lay the axis along x for the render

part = Part(
    slug="gdels-ascod-rear-door-axis-meltio-wire-laser-repair",
    name="ASCOD rear access door axis (hinge shaft), thread rebuilt by wire-laser DED in 316LSi at the EDA AM Village",
    catalog_id="gdels-ascod-rear-door-axis-meltio-wire-laser-repair", material="316L",
    process="Wire-laser DED repair (Meltio): damaged thread cut away, end rebuilt in 316LSi, machined (est.)",
    grade="D",
    grade_reason="no photo, drawing or dimension of the axis is published; S1's image is an illustration of the "
                 "vehicle. The axis is drawn as a turned hinge shaft (a 40 mm pin with a head collar and an M30 "
                 "threaded end), with the threaded end as the rebuilt deposit, sized so its volume matches the stated "
                 "22 minutes of laser-on time at a typical wire-laser rate (a loose check). The deposit is 316LSi "
                 "(S1); the shaft's own steel is not stated, and 316L is used for the whole mass.",
    sources=S, dims=d,
    plausible=["the whole shape: head collar, plain shank, undercut, threaded end, cotter-pin hole",
               "threads drawn as rings", "every dimension"],
    pins_down=["the part: the axis carrying the heavy rear access door of a GDELS vehicle (ASCOD in S1's FAQ), "
               "normally turned from oversized bar (S1)", "the repair: damaged thread removed entirely, geometry "
               "rebuilt in 316LSi by wire-laser DED in 41 min 12 s, 21 min 57 s with the laser on (S1)"],
    still_guessed=["every dimension (the rebuilt volume is a loose check)", "the base steel",
                   "post-machining and thread size"],
    min_wall=h, min_hole=v("grease_d"), section_axis="y", view=(0.8, -1.4, 0.9),
    role="Hinge axis of the heavy rear access door of a GDELS ASCOD tracked vehicle (Spanish Army Pizarro, est.). Its "
         "thread was damaged in maintenance so the door could not be reassembled; at the EDA AM Village in Albacete, "
         "Meltio cut the damaged end away and rebuilt it in 316LSi by wire-laser DED (41 minutes) instead of turning "
         "a new axis from oversized bar (S1).",
    method="""
1. S1 gives the part, the damage (the thread), the usual manufacture (turned from oversized bar), the repair (damaged
   area removed, rebuilt in 316LSi) and its times; no dimensions or photo.
2. The axis is drawn as a turned hinge shaft: a 56 x 12 mm head collar, a 40 mm shank and an M30 x 3.5 threaded
   end 30 mm long behind a 6 mm undercut, with a 6 mm cotter-pin hole.
3. The rebuilt end (from the shoulder to the tip) is a separate revolved body unioned to the shank. Its as-built
   volume, about 24 cm3 (0.19 kg of 316LSi), matches about 22 minutes of laser-on time at about 0.5 kg/h, which
   supports the size class but not the exact numbers.
""",
    section_suggestion="the rebuilt threaded end with the shoulder: a 40 mm diameter x 50 mm piece, cut lengthwise to an 11 mm slab on T3",
    print_note="""
At about 56 x 56 x 260 mm the axis needs about 0.2x to fit FT-1 whole. The useful full-size piece is the repaired
end: the shoulder, undercut and threaded length (about 40 mm across, 45 mm long), which fits the D40 plate upright
only if shortened to 15 mm; lying down, an 11 mm slab through the axis fits the T3 plate. A DED repair is a bead
build-up on a bar, so an LPBF piece shows the geometry, not the bond.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.15)
