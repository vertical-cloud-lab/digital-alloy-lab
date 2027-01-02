"""Beijing AK Medical metal 3D printing pelvic defect matching prosthesis: a typical periacetabular (hemipelvic) case
(metal 3D printed titanium alloy; NMPA Class III, 2020-03-30, changed 2024-01-24).
Reconstruction for issue 579 (grade D): the implant is patient matched and the filing (S1) gives no dimensions, only that
it is a metal 3D printed titanium alloy prosthesis for pelvic defects. This models a typical reconstruction after a
periacetabular (Enneking type II) resection: a 52 mm cup that carries the liner, a solid body above it standing in for
the resected supra-acetabular bone and ending at a flat iliac cut face with two long screws into the remaining ilium,
an iliac flange on the outer table above the cut, and a pubic peg toward the pubic remnant. Every size is an estimate.
The flanges, body and peg are kept outside the liner seat (the cup's cavity and its taper band are cut last). No
lattice is solved: no pore size or porosity is published.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402
import cadquery as cq  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "NMPA Class III registration of a metal 3D printed, patient-matched titanium alloy prosthesis for pelvic "
          "defects (2020), extended to acetabular-side products (2024); no dimensions",
})
d = {
    "cup_od": Dim(52.0, "est.: cup outer diameter for an adult (patient specific)", "+-6"),
    "cup_wall": Dim(4.0, "est.: cup wall", "+-1"),
    "rim_band": Dim(5.0, "est.: liner taper seat at the rim", "+-2"),
    "rim_taper": Dim(9.0, "est.: liner taper half-angle", "+-3", unit="deg"),
    "body_len": Dim(65.0, "est.: from the cup's center up to the iliac cut (the resected supra-acetabular bone)", "+-20"),
    "body_base_a": Dim(20.0, "est.: body semi-width (anterior-posterior) over the cup", "+-5"),
    "body_base_b": Dim(13.0, "est.: body semi-depth (medial-lateral) over the cup", "+-4"),
    "body_top_a": Dim(24.0, "est.: semi-width of the iliac cut face", "+-6"),
    "body_top_b": Dim(8.0, "est.: semi-depth of the iliac cut face (the ilium is thin)", "+-3"),
    "ilium_screw_d": Dim(6.5, "est.: two long screws from the cut face into the remaining ilium", "+-1"),
    "flange_len": Dim(35.0, "est.: iliac flange length above the cut", "+-10"),
    "flange_w": Dim(30.0, "est.: iliac flange width", "+-8"),
    "flange_t": Dim(3.0, "est.: iliac flange thickness", "+-1"),
    "flange_hole_d": Dim(4.5, "est.: flange screws, 3.5-4.5 mm class", "+-0.5"),
    "pubic_peg_d": Dim(14.0, "est.: pubic peg diameter", "+-4"),
    "pubic_peg_len": Dim(25.0, "est.: pubic peg length beyond the cup", "+-8"),
    "dome_hole_d": Dim(6.5, "est.: two dome screw holes", "+-0.5"),
}
D = {k: float(v.value) for k, v in d.items()}
R, Ri = D["cup_od"] / 2, D["cup_od"] / 2 - D["cup_wall"]
# opening plane z = 0 faces the joint (lateral), the dome goes medial (-z); +y superior (ilium), +x anterior
cup = medlib.acetabular_shell(D["cup_od"], D["cup_wall"], n_holes=0, apex_hole_d=0, rim_band=D["rim_band"],
                              rim_taper_deg=D["rim_taper"])
# body: a loft built along +z and turned so +z -> +y (and local +y -> -z, i.e. medial)
body = (cq.Workplane("XY").center(0, D["body_base_b"]).ellipse(D["body_base_a"], D["body_base_b"])
        .workplane(offset=D["body_len"]).center(0, D["body_top_b"] + 2.0 - D["body_base_b"])
        .ellipse(D["body_top_a"], D["body_top_b"]).loft(combine=True)
        .rotate((0, 0, 0), (1, 0, 0), -90))
shape = cup.union(body)
# iliac flange: a plate on the outer (lateral) table, from inside the body up past the cut face
z_lat = -2.0  # the body's lateral face at the cut
y0, y1 = D["body_len"] - 20.0, D["body_len"] + D["flange_len"]
w = D["flange_w"]
flange = (cq.Workplane("XY").workplane(offset=z_lat - D["flange_t"]).center(0, (y0 + y1 - w / 2) / 2)
          .rect(w, y1 - w / 2 - y0).extrude(D["flange_t"])
          .union(cq.Workplane("XY").workplane(offset=z_lat - D["flange_t"]).center(0, y1 - w / 2).circle(w / 2)
                 .extrude(D["flange_t"])))
FL_HOLES = [(-7.0, D["body_len"] + 8.0), (7.0, D["body_len"] + 8.0), (-7.0, D["body_len"] + 18.0),
            (7.0, D["body_len"] + 18.0), (0.0, D["body_len"] + 28.0)]
for (x, y) in FL_HOLES:
    flange = flange.cut(cq.Workplane("XY").workplane(offset=z_lat - D["flange_t"] - 1).center(x, y)
                        .circle(D["flange_hole_d"] / 2).extrude(D["flange_t"] + 2))
shape = shape.union(flange)
# pubic peg toward the pubic remnant (anterior-inferior), 20 deg below the rim plane
pol, az = math.radians(70.0), math.radians(300.0)
u = np.array([math.sin(pol) * math.cos(az), math.sin(pol) * math.sin(az), -math.cos(pol)])
shape = shape.union(medlib.wp(medlib.cyl_between(u * (R - 4.0), u * (R + D["pubic_peg_len"]), D["pubic_peg_d"] / 2)))
# two long screw holes from inside the body out through the iliac cut face, and two dome holes
for x in (-9.0, 9.0):
    shape = shape.cut(medlib.wp(medlib.cyl_between((x, R + 6.0, -10.0), (x, D["body_len"] + 2.0, -10.0),
                                                   D["ilium_screw_d"] / 2)))
for pol_d, az_d in ((35.0, 200.0), (35.0, 250.0)):  # posterior-inferior, clear of the body
    p, a = math.radians(pol_d), math.radians(az_d)
    v = np.array([math.sin(p) * math.cos(a), math.sin(p) * math.sin(a), -math.cos(p)])
    shape = shape.cut(medlib.wp(medlib.cyl_between(v * (Ri - 3), v * (R + 3), D["dome_hole_d"] / 2)))
# keep everything outside the liner seat: re-cut the cup's cavity and taper band, and nothing above the opening plane
# inside the rim
r_seat = Ri + D["rim_band"] * math.tan(math.radians(D["rim_taper"]))
cavity = cq.Workplane("XY").sphere(Ri).union(medlib.wp(cq.Solid.makeCone(
    Ri - 0.4, r_seat, D["rim_band"] + 0.01, cq.Vector(0, 0, -D["rim_band"]), cq.Vector(0, 0, 1))))
cavity = cavity.union(cq.Workplane("XY").circle(r_seat).extrude(30.0))
shape = shape.cut(cavity)
# metal between the two ilium screws and to the dome holes
assert 18.0 - D["ilium_screw_d"] >= 1.5
part = Part(
    slug=SLUG,
    name="AK Medical metal 3D printed pelvic defect matching prosthesis, typical periacetabular case with a 52 mm cup "
         "(titanium alloy, NMPA Class III)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="metal 3D printing (S1; process not named)", grade="D",
    grade_reason="the implant is patient matched and no dimensions are published (S1); this is a typical "
                 "periacetabular reconstruction of its class",
    sources=S, dims=d,
    plausible=["a 52 mm cup with a liner taper seat", "a solid body 65 mm from the cup's center to a flat iliac cut "
               "face, with two 6.5 mm screws into the remaining ilium", "an iliac flange 30 mm wide on the outer table "
               "with five screw holes", "a 14 mm pubic peg", "two dome screw holes", "porous bone faces drawn solid",
               "the alloy is taken as Ti-6Al-4V (S1 says titanium alloy)"],
    pins_down=["metal 3D printed titanium alloy, patient matched, for pelvic and acetabular defects (S1)"],
    still_guessed=["every dimension and the resection's shape (patient specific)", "screw count and trajectories",
                   "the porous surfaces (not described)"],
    min_wall=3.0, min_hole=4.5, section_axis="x",
    method="medlib.acetabular_shell cup; a body lofted from an ellipse over the cup to a thinner, wider ellipse at the "
           "iliac cut; a flat iliac flange with a rounded end and five screw holes on the body's lateral face; a "
           "cylindrical pubic peg; long screw holes through the cut face and two dome holes. The cup's cavity, its taper "
           "band and the space above it are cut last, so nothing intrudes into the liner seat (plain CadQuery).",
    print_note="{fit} A full-size piece worth printing is the iliac flange cut off just above the body (30 mm wide, "
               "3 mm thick), laid flat on T3; the cup and body need a scaled print.",
    section_suggestion="the iliac flange above the cut face (about 30 x 35 mm, 3 mm thick) fits T3 at full size",
    role="Replaces the resected acetabulum and supra-acetabular bone after a pelvic tumor resection or in a severe "
         "revision: fixed to the remaining ilium and pubis with screws, it carries the hip's liner and femoral head.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
