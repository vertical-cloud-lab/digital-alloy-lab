"""Exactech (Advita Ortho) Equinoxe Laser Cage Glenoid: the printed metal parts only (Ti-6Al-4V, direct metal printing,
FDA 510(k) K212356).
Reconstruction for issue 579 (grade D): the glenoid is a cemented polyethylene body molded directly onto four printed
porous titanium pieces, one central cage and three peripheral cage pegs (S1, S2). Only those four metal pieces are
modeled, in their places under the polyethylene of a medium glenoid; the polyethylene is left out. No dimensions are
published, so every size is an estimate: a hollow, windowed central cage about 8 mm across and 10 mm long, and three
short 5 mm pegs (one superior, two inferior), each with a head flange that the polyethylene is molded around. No lattice
is solved: no pore size or porosity is published for this product.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402
import cadquery as cq  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "central cage and peripheral pegs made by direct metal printing (DMP); four sizes and four augment options; "
          "porous-structure and peg tests",
    "S2": "one central cage and three peripheral cage pegs, each titanium, porous and 3D printed; polyethylene molded "
          "onto them with no separate locking part",
    "S3": "separate trephine drills for the central cage and the peripheral pegs (both are pegs that go into drilled holes)",
    "S4": "not read; listed only",
})
d = {
    "glenoid_si": Dim(40.0, "est.: superior-inferior height of a medium pear-shaped anatomic glenoid (four sizes, S1); "
                            "sets the peg pattern only", "+-4"),
    "cage_d": Dim(8.0, "est.: central cage diameter (no dimensions published)", "+-2"),
    "cage_len": Dim(10.0, "est.: central cage length below the polyethylene's back face", "+-3"),
    "cage_wall": Dim(1.2, "est.: wall of the hollow cage around its graft chamber", "+-0.4"),
    "cage_window_w": Dim(2.4, "est.: width of the cage's side windows (four around, two rows)", "+-0.8"),
    "peg_n": Dim(3, "S2 (stated: three peripheral cage pegs)", "exact", unit="count"),
    "peg_d": Dim(5.0, "est.: peripheral peg diameter", "+-1"),
    "peg_len": Dim(6.0, "est.: peripheral peg length below the polyethylene", "+-2"),
    "head_extra": Dim(1.5, "est.: each piece's head flange is this much wider (radius) than its peg; the polyethylene is "
                           "molded around it (S2: no separate locking part)", "+-0.5"),
    "head_t": Dim(1.5, "est.: head flange thickness, embedded in the polyethylene", "+-0.5"),
    "sup_peg_y": Dim(11.0, "est.: superior peg distance above the central cage", "+-3"),
    "inf_peg_x": Dim(7.5, "est.: inferior pegs' half spacing, anterior and posterior", "+-2"),
    "inf_peg_y": Dim(-8.5, "est.: inferior pegs' distance below the central cage", "+-3"),
}
D = {k: float(v.value) for k, v in d.items()}


def piece(x, y, peg_r, length, hollow_wall=0.0, windows=0):
    """One printed piece: a head flange at z = 0..head_t (inside the polyethylene) and a peg going +z into the bone
    (the part is drawn with the bone side up), with a chamfered tip; optionally hollow with side windows."""
    head = cq.Workplane("XY").circle(peg_r + D["head_extra"]).extrude(D["head_t"])
    peg = (cq.Workplane("XY").workplane(offset=D["head_t"] - 0.01).circle(peg_r).extrude(length + 0.01)
           .faces(">Z").edges().chamfer(0.5 if hollow_wall else min(1.0, peg_r * 0.3)))
    p = head.union(peg)
    if hollow_wall:
        ri = peg_r - hollow_wall
        p = p.cut(cq.Workplane("XY").workplane(offset=D["head_t"] * 0.5).circle(ri).extrude(length + D["head_t"]))
        zs = [D["head_t"] + length * f for f in (0.33, 0.72)]
        for zc in zs[:windows]:
            for a in (0, 90):
                w = (cq.Workplane("XY").box(peg_r * 3, D["cage_window_w"], length * 0.26)
                     .edges("|X").fillet(D["cage_window_w"] / 2 - 0.05).translate((0, 0, zc))
                     .rotate((0, 0, 0), (0, 0, 1), a + (45 if zc == zs[-1] else 0)))
                p = p.cut(w)
    return p.translate((x, y, 0))


body = piece(0, 0, D["cage_d"] / 2, D["cage_len"], hollow_wall=D["cage_wall"], windows=2)
pegs = [(0.0, D["sup_peg_y"]), (D["inf_peg_x"], D["inf_peg_y"]), (-D["inf_peg_x"], D["inf_peg_y"])]
assert len(pegs) == int(D["peg_n"])
for (x, y) in pegs:
    body = body.union(piece(x, y, D["peg_d"] / 2, D["peg_len"]))
# heads must stay separate pieces with metal clear of each other (they sit in the polyethylene)
rh_c, rh_p = D["cage_d"] / 2 + D["head_extra"], D["peg_d"] / 2 + D["head_extra"]
gaps = [math.hypot(x, y) - rh_c - rh_p for x, y in pegs] + [2 * D["inf_peg_x"] - 2 * rh_p]
assert min(gaps) >= 1.5, gaps
part = Part(
    slug=SLUG,
    name="Exactech Equinoxe Laser Cage Glenoid, printed central cage and three peripheral pegs of a medium glenoid (DMP "
         "Ti-6Al-4V, K212356; polyethylene not modeled)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="direct metal printing (DMP, a laser powder bed fusion family; S1)",
    grade="D",
    grade_reason="the summaries give the build (one central cage, three peripheral pegs, all printed porous titanium) but "
                 "no dimensions; every size and position is an estimate",
    sources=S, dims=d,
    plausible=["a hollow central cage about 8 x 10 mm with two rows of side windows", "three 5 x 6 mm peripheral pegs, one "
               "superior and two inferior, as on Exactech's pegged glenoids", "a head flange on each piece that the "
               "polyethylene is molded around", "the porous structure is drawn solid"],
    pins_down=["four separate printed titanium pieces: one central cage and three peripheral cage pegs (S2)",
               "made by direct metal printing (S1)", "polyethylene molded straight onto them (S2)"],
    still_guessed=["every dimension and peg position", "the porous structure (not published)", "the head shape inside "
                   "the polyethylene", "augmented versions (posterior wedge, S1) are not modeled"],
    min_wall=1.2, min_hole=2.4, section_axis="x",
    method="Four separate solids placed as they sit in a medium glenoid, drawn bone side up: the central cage is a "
           "chamfered hollow cylinder with two rows of side windows on a head flange, and each peripheral peg a "
           "chamfered cylinder on a head flange (plain CadQuery). The polyethylene body is not modeled; the build checks "
           "that the heads keep at least 1.5 mm apart.",
    print_note="{fit} Print the four pieces head down, as laid out here, so each peg grows straight up; the central "
               "cage's windows then print as short bridges.",
    section_suggestion="the whole part (four pieces) is small enough to print at full size",
    role="The bone-fixation part of a cemented anatomic total-shoulder glenoid: the polyethylene face articulates with "
         "the humeral head, the peripheral pegs are cemented, and bone grows into the porous central cage.",
    view=(1, -1.2, 0.8),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
