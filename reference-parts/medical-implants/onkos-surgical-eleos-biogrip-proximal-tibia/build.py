"""Onkos Surgical ELEOS Limb Salvage System with BIOGRIP: the BIOGRIP Proximal Tibia, additively manufactured from
Ti6Al4V with an additive porous surface (in place of titanium plasma spray) and added suture holes (FDA 510(k)
K203090, 2020-12-11; the K203815 line extension, 2021-06-09, added printed porous modular collars).
Reconstruction for issue 579 (grade C). The BIOGRIP proximal tibia's GUDID record (S3) gives no size. S1 says it
differs from the plasma-sprayed predicate only in process, porous surface and suture holes, and the predicate's record
(S4) is for an 87 mm resection, so the reconstruction replaces 87 mm of tibia: the metal body is that length less an
estimated bearing (tibial hinge component and poly spacer) above it. Shape: an oval proximal plateau with a central
bore for the hinge post, a body that tapers to a round shaft with a female taper for the stem at its distal end, and
an anterior ridge where the patellar tendon is sutured, with a row of suture holes through it. The porous surface is
drawn solid (no pore size published), so no lattice is solved.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py <slug>)
"""
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "printed Ti6Al4V proximal tibia, additive porous surface in place of plasma spray, added suture holes; otherwise the predicate design",
    "S3": "the BIOGRIP proximal tibia record (no size)",
    "S4": "87 mm resection of the plasma-sprayed predicate proximal tibia, taken as the modeled size",
})
d = {
    "resection": Dim(87.0, "S4 (stated): resection length of the predicate proximal tibia 25002200E", "exact for the predicate"),
    "bearing": Dim(14.0, "est.: height of the tibial hinge component and poly spacer above the metal body, inside the resection", "+-4"),
    "ML": Dim(66.0, "est.: mediolateral width of the proximal plateau, a mid adult tibia", "+-6"),
    "AP": Dim(44.0, "est.: anteroposterior depth of the plateau", "+-5"),
    "t_plate": Dim(8.0, "est.: straight-walled plateau block under the bearing", "+-2"),
    "taper_len": Dim(30.0, "est.: length over which the body narrows from the plateau to the shaft", "+-8"),
    "shaft_d": Dim(30.0, "est.: shaft diameter at the distal end, near the 28-32 mm collars of S5", "+-4"),
    "post_bore_d": Dim(16.0, "est.: central bore for the hinge component post", "+-3"),
    "post_bore_depth": Dim(30.0, "est.", "+-8"),
    "stem_bore_d": Dim(14.0, "est.: female taper for the stem extension at the distal end", "+-2"),
    "stem_bore_depth": Dim(24.0, "est.", "+-6"),
    "ridge_w": Dim(18.0, "est.: width of the anterior suture ridge (tibial tubercle region)", "+-4"),
    "ridge_proj": Dim(5.0, "est.: how far the ridge stands off the body", "+-2"),
    "ridge_h": Dim(28.0, "est.: height of the ridge", "+-6"),
    "suture_d": Dim(2.5, "est.: suture hole diameter", "+-0.5"),
    "n_sutures": Dim(4, "est.: number of suture holes through the ridge", "+-2"),
}
D = {k: float(v.value) for k, v in d.items()}
L = D["resection"] - D["bearing"]          # metal body length, plateau top at z = 0, distal end at z = -L
a, b = D["ML"] / 2, D["AP"] / 2
tp, tl, rs = D["t_plate"], D["taper_len"], D["shaft_d"] / 2
plate = cq.Workplane("XY").ellipse(a, b).extrude(-tp)
taper = (cq.Workplane("XY", origin=(0, 0, -tp)).ellipse(a, b).workplane(offset=-tl).center(0, 4.0).circle(rs).loft())
shaft = cq.Workplane("XY", origin=(0, 4.0, -tp - tl)).circle(rs).extrude(-(L - tp - tl))
body = plate.union(taper).union(shaft)
# anterior suture ridge (y anterior) on the upper body, with suture holes running side to side
rw, rp, rh = D["ridge_w"], D["ridge_proj"], D["ridge_h"]
z_top = -tp - 2.0
ridge = cq.Workplane("XY").box(rw, 14.0 + rp, rh).translate((0, b - 7.0 + rp / 2 - 4.0, z_top - rh / 2))
ridge = ridge.edges("|X").fillet(2.0)
body = body.union(ridge)
n = int(D["n_sutures"])
for i in range(n):
    z = z_top - 4.0 - i * (rh - 8.0) / max(n - 1, 1)
    yb = b + 1.0 - 3.5          # just behind the ridge front
    hole = cq.Workplane("YZ", origin=(-rw, yb, z)).circle(D["suture_d"] / 2).extrude(2 * rw)
    body = body.cut(hole)
# central bore for the hinge post and the distal female taper for the stem
body = body.cut(cq.Workplane("XY").circle(D["post_bore_d"] / 2).extrude(-D["post_bore_depth"]))
body = body.cut(cq.Workplane("XY", origin=(0, 4.0, -L)).circle(D["stem_bore_d"] / 2).extrude(D["stem_bore_depth"]))

part = Part(
    slug=SLUG,
    name="Onkos ELEOS BIOGRIP proximal tibia, 87 mm resection (AM Ti6Al4V, porous surface)",
    catalog_id=SLUG, material="Ti6Al4V", process="additive manufacturing (S1: printed Ti6Al4V; laser or electron beam not named)",
    grade="C",
    grade_reason="the 87 mm resection is stated for the plasma-sprayed predicate (S4), which S1 says differs only in process, porous surface and suture holes; the plateau, body, bores and suture ridge are estimated",
    sources=S, dims=d,
    plausible=["66 x 44 mm oval plateau", "body tapering to a 30 mm shaft", "anterior suture ridge with four holes",
               "porous surface drawn solid"],
    pins_down=["printed Ti6Al4V proximal tibia with an additive porous surface and added suture holes (S1)",
               "87 mm resection for the predicate (S4)"],
    still_guessed=["plateau outline and size", "bearing height inside the resection", "shaft and bore sizes",
                   "number and layout of suture holes", "extent of the porous surface"],
    min_wall=3.0, min_hole=2.5, section_axis="x",
    method="Oval plateau extruded, lofted to a round shaft and extruded to the distal end; an anterior ridge with side-to-side suture holes added; hinge post bore and distal stem taper bore cut (plain CadQuery).",
    print_note="{fit} Print the full-size plateau-slab-11mm piece in `print/` on T3: the top 10.9 mm of the body, the oval plateau with the hinge-post bore, cut flat.",
    section_suggestion="the top 10.9 mm (plateau with the hinge-post bore), cut flat, fits T3 at full size",
    role="A proximal tibial replacement for limb salvage: after a tumor or failed implant is resected with the top of the tibia, it fills the gap between the hinged knee above and the stem in the tibial canal below, and the patellar tendon is sutured to its porous anterior ridge to restore knee extension.",
    view=(1, 1.2, 0.6),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
