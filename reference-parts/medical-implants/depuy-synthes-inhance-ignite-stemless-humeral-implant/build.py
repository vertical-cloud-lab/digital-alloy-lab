"""DePuy Synthes INHANCE (Ignite) Stemless Anatomic Shoulder: the Medium (36 mm) stemless humeral implant, GUDID
5200-00-036 (additively manufactured Ti-6Al-4V, FDA 510(k) K203108).
Reconstruction for issue 579 (grade B: the modeled size's diameter is stated in its GUDID record, S3; the depth and the
shape are estimates): S1 says the stemless humeral implant is additively manufactured Ti-6Al-4V with a
porous structure and carries a wrought CoCr head through a wrought Ti-6Al-4V offset taper adapter; GUDID states the five
diameters, X-Small 28 mm to X-Large 44 mm (S2), and the Medium record 5200-00-036 states 36 mm (S3). Only the
diameter is stated, so the depth and shape are a typical
stemless anchor of this kind (S1's primary predicate is a stem-free open-cage design): a collar that sits on the humeral
cut, a hollow, windowed porous crown below it that is impacted into the metaphysis, and a central hub with a female
taper for the adapter. No lattice is solved: no pore size or porosity is published.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part, Source  # noqa: E402
import medlib  # noqa: E402
import cadquery as cq  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "additively manufactured Ti-6Al-4V stemless humeral implant with a porous structure (tests per ASTM F1854, "
          "F1044, F1147); wrought Ti-6Al-4V offset taper adapter and CoCr heads 38-57 mm; predicate Zimmer Sidus",
    "S2": "GUDID 5200-00-028: INHANCE stemless X-Small, diameter 28 mm, cementless (sizes 28 to 44 mm)",
}, extra=(
    Source("S3", "GUDID record 5200-00-036: INHANCE SHOULDER SYSTEM STEMLESS MEDIUM DIAMETER 36mm CEMENTLESS",
           "US FDA (GUDID, via openFDA)", "2026-12",
           "https://api.fda.gov/device/udi.json?search=version_or_model_number:%225200-00-036%22",
           "US-gov public record", "diameter (36 mm) of the modeled Medium stemless implant"),
))
d = {
    "collar_d": Dim(36.0, "S3 GUDID 5200-00-036 (stated: MEDIUM DIAMETER 36mm), taken as the collar's diameter", "exact"),
    "collar_t": Dim(2.5, "est.: collar thickness", "+-1"),
    "depth": Dim(14.0, "est.: depth of the anchor below the collar (typical stemless anchor; not scaled with the "
                       "collar, since the metaphysis sets it)", "+-4"),
    "crown_top_d": Dim(29.5, "est.: outer diameter of the porous crown under the collar (about 0.82 of the collar)", "+-3"),
    "crown_bot_d": Dim(22.0, "est.: outer diameter at the crown's tip (about 0.61 of the collar)", "+-3"),
    "crown_wall": Dim(2.8, "est.: crown wall thickness", "+-0.8"),
    "window_n": Dim(8, "est.: windows around the crown that let bone through", "+-4", unit="count"),
    "window_w": Dim(4.4, "est.: window width (scaled with the crown)", "+-1"),
    "hub_d": Dim(13.0, "est.: central hub outer diameter", "+-2"),
    "hub_len": Dim(9.0, "est.: hub length below the collar", "+-3"),
    "taper_d": Dim(9.0, "est.: mouth of the female taper for the offset taper adapter (S1)", "+-1.5"),
    "taper_depth": Dim(8.0, "est.", "+-2"),
}
D = {k: float(v.value) for k, v in d.items()}
# z = 0 is the collar's top (head side), the anchor goes down (-z) into the metaphysis
collar = (cq.Workplane("XY").circle(D["collar_d"] / 2).extrude(-D["collar_t"]).faces(">Z").edges().chamfer(0.6))
z0 = -D["collar_t"]
crown = medlib.frustum_shell(D["crown_bot_d"] / 2, D["crown_bot_d"] / 2, D["crown_top_d"] / 2, D["crown_top_d"] / 2,
                             D["depth"] + 0.01, D["crown_wall"])
crown = crown.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, z0 + 0.01))  # wide end up, under the collar
for k in range(int(D["window_n"])):
    a = 360.0 * k / D["window_n"]
    # the cutter runs radially from just outside the hub to past the crown, so it cuts the crown only
    r0, r1 = D["hub_d"] / 2 + 0.5, D["crown_top_d"] / 2 + 2.0
    w = (cq.Workplane("XY").box(r1 - r0, D["window_w"], D["depth"] * 0.5)
         .edges("|X").fillet(D["window_w"] / 2 - 0.05)
         .translate(((r0 + r1) / 2, 0, z0 - D["depth"] * 0.48)).rotate((0, 0, 0), (0, 0, 1), a))
    crown = crown.cut(w)
hub = medlib.wp(cq.Solid.makeCone(D["hub_d"] / 2, D["hub_d"] / 2 - 1.0, D["hub_len"], cq.Vector(0, 0, z0 + 0.01),
                                  cq.Vector(0, 0, -1)))
body = collar.union(crown).union(hub)
r_bot = D["taper_d"] / 2 - D["taper_depth"] * math.tan(math.radians(3.0))
body = body.cut(medlib.wp(cq.Solid.makeCone(r_bot, D["taper_d"] / 2, D["taper_depth"] + 0.01,
                                            cq.Vector(0, 0, -D["taper_depth"]), cq.Vector(0, 0, 1))))
assert D["hub_d"] / 2 - D["taper_d"] / 2 >= 1.5
part = Part(
    slug=SLUG,
    name="DePuy Synthes INHANCE (Ignite) stemless humeral implant 5200-00-036, Medium 36 mm (AM Ti-6Al-4V, K203108)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="additive manufacturing (S1; process not named)", grade="B",
    grade_reason="the modeled size's diameter, the main envelope of a stemless humeral implant, is stated in its GUDID "
                 "record (S3, 5200-00-036: 36 mm); the depth and the shape are those of a typical open-cage stemless "
                 "anchor",
    sources=S, dims=d,
    plausible=["a 2.5 mm collar", "a hollow porous crown 29.5 to 22 mm across and 14 mm deep with eight windows", "a central "
               "hub with a 3 deg female taper for the adapter", "the porous structure is drawn solid"],
    pins_down=["additively manufactured Ti-6Al-4V stemless implant with a porous structure (S1)", "36 mm Medium "
               "diameter (S3 GUDID 5200-00-036); sizes 28 to 44 mm (S2)", "head fixed through a separate offset taper "
               "adapter (S1)"],
    still_guessed=["the anchor's depth and its body shape (crown, fins or cage)", "the crown's and windows' sizes "
                   "(scaled from the X-Small estimate)", "the taper's size", "the porous structure (not published)"],
    min_wall=1.5, min_hole=3.4, section_axis="x",
    method="A chamfered collar disc; under it a hollow conical crown (medlib.frustum_shell, semi-axes) with eight "
           "round-ended windows, and a central hub with a 3 deg female taper bored from the collar's top (plain CadQuery).",
    print_note="{fit} At full size, trim the last 2 mm of the crown's tip and print it collar down, crown up: the crown "
               "and hub then grow straight up and the windows print as short arches.",
    section_suggestion="the collar with the crown trimmed 2 mm short at its tip (36 mm across, 14.5 mm tall) fits D40 at "
                       "full size",
    role="The humeral half of a stemless anatomic total shoulder: impacted into the metaphysis of the cut humerus, held "
         "by bone growing into its porous body, it carries the CoCr humeral head through a taper adapter.",
    view=(1, -1, 0.75),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
