"""Exactech (Advita Ortho) Equinoxe Stemless Shoulder humeral component: the size 1 caged anchor, 17 mm long
(additively manufactured Ti-6Al-4V with porous regions, FDA 510(k) K173388, K192097).
Reconstruction for issue 579 (grade D): S1 states that the stemless humeral components are additively manufactured
Ti-6Al-4V with porous regions, come as Caged and Non-Caged types in three sizes each, and are 17 to 24 mm long; the CoCr
heads are 38 to 53 mm. Only the length is stated, so the shortest (17 mm) caged anchor is modeled on a typical shape: a
collar on the humeral cut with a central hub holding the female taper for the head, a hollow windowed cage below the hub
(the "caged" part), and four tapered fins from the collar's rim down to the cage. Diameter and shape are estimates. No
lattice is solved: no pore size or porosity is published.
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
    "S1": "additively manufactured Ti-6Al-4V with porous regions; Caged and Non-Caged types, three sizes each, lengths "
          "17 to 24 mm; CoCr heads 38 to 53 mm",
    "S2": "the same anchors in the later clearance, with porous structure characterization",
    "S3": "GUDID: stemless punches and drills in sizes 1-3 and head trials 38-53 mm (no anchor dimensions)",
})
d = {
    "length": Dim(17.0, "S1 (stated: lengths between 17 and 24 mm); the shortest, taken as size 1, measured from the "
                        "collar's top to the tip", "exact"),
    "collar_d": Dim(30.0, "est.: collar diameter, inside the smallest (38 mm) head (S1)", "+-4"),
    "collar_t": Dim(2.5, "est.", "+-1"),
    "cage_d": Dim(13.0, "est.: central cage outer diameter", "+-3"),
    "cage_wall": Dim(1.6, "est.: cage wall", "+-0.5"),
    "cage_window_w": Dim(3.0, "est.: cage window width", "+-1"),
    "fin_n": Dim(4, "est.: four fins", "+-2", unit="count"),
    "fin_t": Dim(2.0, "est.: fin thickness", "+-0.6"),
    "hub_len": Dim(7.0, "est.: solid hub under the collar holding the female taper", "+-2"),
    "taper_d": Dim(9.0, "est.: female taper mouth for the head's male taper", "+-1.5"),
    "taper_depth": Dim(7.0, "est.", "+-2"),
}
D = {k: float(v.value) for k, v in d.items()}
L, Rc, rc = D["length"], D["collar_d"] / 2, D["cage_d"] / 2
# z = 0 is the collar's top (head side); the anchor goes down to z = -length
collar = cq.Workplane("XY").circle(Rc).extrude(-D["collar_t"]).faces(">Z").edges().chamfer(0.6)
cage = (cq.Workplane("XY").workplane(offset=-D["collar_t"] + 0.01).circle(rc).extrude(-(L - D["collar_t"]) + 0.01)
        .faces("<Z").edges().chamfer(1.0))
# hollow chamber below the hub, open at the tip
z_hub = -D["collar_t"] - D["hub_len"]
cage = cage.cut(cq.Workplane("XY").workplane(offset=z_hub).circle(rc - D["cage_wall"]).extrude(-(L + 2)))
for zc, a in ((z_hub - 1.9, 0.0), (z_hub - 5.0, 90.0)):  # two rows, each through both walls, midway between fins
    w = (cq.Workplane("XY").box(D["cage_d"] + 2, D["cage_window_w"], 2.8).edges("|X").fillet(1.35)
         .translate((0, 0, zc)).rotate((0, 0, 0), (0, 0, 1), a))
    cage = cage.cut(w)
body = collar.union(cage)
# fins: a quadrilateral in the radial plane from the collar's underside (out to the rim) down to the cage near the tip
fin_pts = [(rc - 0.5, -D["collar_t"] + 0.01), (Rc - 1.0, -D["collar_t"] + 0.01), (rc + 1.0, -L + 2.5), (rc - 0.5, -L + 2.5)]
for k in range(int(D["fin_n"])):
    fin = (cq.Workplane("XZ").polyline(fin_pts).close().extrude(D["fin_t"] / 2, both=True)
           .rotate((0, 0, 0), (0, 0, 1), 45.0 + 360.0 * k / D["fin_n"]))
    body = body.union(fin)
r_bot = D["taper_d"] / 2 - D["taper_depth"] * math.tan(math.radians(3.0))
body = body.cut(medlib.wp(cq.Solid.makeCone(r_bot, D["taper_d"] / 2, D["taper_depth"] + 0.01,
                                            cq.Vector(0, 0, -D["taper_depth"]), cq.Vector(0, 0, 1))))
assert rc - D["taper_d"] / 2 >= 1.5 and D["taper_depth"] < D["collar_t"] + D["hub_len"] - 1.5
part = Part(
    slug=SLUG,
    name="Exactech Equinoxe Stemless humeral component, size 1 caged anchor, 17 mm long (AM Ti-6Al-4V, K173388)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="additive manufacturing (S1; process not named)", grade="D",
    grade_reason="only the length (17 mm, the shortest) is stated (S1); the collar diameter and the shape are typical "
                 "of caged stemless anchors",
    sources=S, dims=d,
    plausible=["a 30 mm collar", "a 13 mm hollow central cage with two staggered rows of windows", "four tapered fins "
               "from the collar's rim to the cage", "a hub with a 3 deg female taper for the head", "porous regions drawn "
               "solid"],
    pins_down=["additively manufactured Ti-6Al-4V with porous regions (S1)", "caged and non-caged types, three sizes "
               "each, 17 to 24 mm long (S1)", "CoCr heads 38 to 53 mm (S1)"],
    still_guessed=["collar diameter, fin count and shape", "the cage's size and windows", "the taper's size", "where the "
                   "porous regions are (not published)"],
    min_wall=1.6, min_hole=3.0, section_axis="x",
    method="A chamfered collar disc; a central cylinder with a chamfered tip, hollow below a solid hub, with two "
           "staggered rows of round-ended windows (the cage); four quadrilateral fins in radial planes from the collar's "
           "rim to the cage; a 3 deg female taper bored into the hub (plain CadQuery).",
    print_note="{fit} At full size, cut it 12 mm below the collar's top and print that piece collar down, cage and fins "
               "up: the fins then grow as sloping walls and the cage's windows as short arches.",
    section_suggestion="the collar with the top 12 mm of the anchor (30 mm across) fits D40 at full size",
    role="The humeral half of a stemless anatomic total shoulder: impacted into the metaphysis of the cut humerus, held "
         "by bone growing into its porous regions and cage, it carries the CoCr humeral head on its taper.",
    view=(1, -1, 0.75),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
