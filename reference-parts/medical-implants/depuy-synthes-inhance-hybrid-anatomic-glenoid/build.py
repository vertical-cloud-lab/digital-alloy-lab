"""DePuy Synthes INHANCE Hybrid Anatomic Glenoid (Hybrid Uniti Glenoid): the printed porous Ti-6Al-4V central post only
(additive manufacturing, FDA 510(k) K212933).
Reconstruction for issue 579 (grade D): the glenoid is a round crosslinked vitamin E polyethylene body with a fixation
ring, compression molded onto one additively manufactured Ti-6Al-4V central post (S1). Only the post is printed, so only
the post is modeled, for the Medium (26.5 mm) glenoid. The glenoid sizes are stated (S1, S2) but the post's are not: a
post about 9 mm across standing 12 mm proud of the polyethylene, with four shallow anti-rotation flutes and a rounded
tip, on a head flange and neck that the polyethylene is molded around, is a plausible shape with estimated sizes. No
lattice is solved: S1 says the porous structure is the one cleared in K202716 and K203108 but gives no pore size or
porosity.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402
import cadquery as cq  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "the additively manufactured Ti-6Al-4V central fixation post, the polyethylene compression molded onto it, the "
          "five glenoid sizes (Medium 26.5 mm), the post disassembly test",
    "S2": "GUDID 5100-26-522: Hybrid Uniti Glenoid Medium, 26.5 mm, cemented",
})
d = {
    "glenoid_d": Dim(26.5, "S1 and S2 (stated: Medium glenoid diameter); sets the scale of the post only", "exact"),
    "post_d": Dim(9.0, "est.: central post diameter, about a third of the glenoid's", "+-2"),
    "post_len": Dim(12.0, "est.: post length proud of the polyethylene's back face", "+-3"),
    "tip_r": Dim(2.5, "est.: rounded tip", "+-1"),
    "flute_n": Dim(4, "est.: shallow anti-rotation flutes", "+-2", unit="count"),
    "flute_w": Dim(1.6, "est.: flute width", "+-0.5"),
    "flute_depth": Dim(0.8, "est.: flute depth", "+-0.3"),
    "neck_d": Dim(6.0, "est.: neck inside the polyethylene, under the head flange (the undercut the molding locks on; "
                       "S1 reports a post disassembly test)", "+-1.5"),
    "neck_len": Dim(2.5, "est.", "+-1"),
    "head_d": Dim(12.0, "est.: head flange molded into the polyethylene", "+-2"),
    "head_t": Dim(1.8, "est.", "+-0.5"),
}
D = {k: float(v.value) for k, v in d.items()}
# drawn bone side up: head flange at z = 0, neck, then the post from the polyethylene's back face (z = z0) upward
z0 = D["head_t"] + D["neck_len"]
head = cq.Workplane("XY").circle(D["head_d"] / 2).extrude(D["head_t"]).edges().chamfer(0.3)
neck = cq.Workplane("XY").workplane(offset=D["head_t"] - 0.01).circle(D["neck_d"] / 2).extrude(D["neck_len"] + 0.02)
post = (cq.Workplane("XY").workplane(offset=z0).circle(D["post_d"] / 2).extrude(D["post_len"])
        .faces(">Z").edges().fillet(D["tip_r"]))
body = head.union(neck).union(post)
for k in range(int(D["flute_n"])):
    cut = (cq.Workplane("XY").box(D["flute_w"], 2 * D["flute_depth"], D["post_len"] - D["tip_r"] - 1.0, centered=(True, True, False))
           .translate((0, D["post_d"] / 2, z0 + 1.0)).rotate((0, 0, 0), (0, 0, 1), 360.0 * k / D["flute_n"]))
    body = body.cut(cut)
part = Part(
    slug=SLUG,
    name="DePuy Synthes INHANCE Hybrid Anatomic Glenoid, printed porous central post of the Medium (26.5 mm) glenoid "
         "(AM Ti-6Al-4V, K212933; polyethylene not modeled)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="additive manufacturing (S1; process not named)", grade="D",
    grade_reason="the glenoid sizes are stated (S1, S2) but nothing about the printed post is; its size and shape are "
                 "estimates",
    sources=S, dims=d,
    plausible=["a 9 mm post standing 12 mm proud, rounded tip, four shallow flutes", "a 12 mm head flange and 6 mm neck "
               "inside the polyethylene", "the porous structure is drawn solid"],
    pins_down=["one additively manufactured Ti-6Al-4V central fixation post per glenoid (S1)", "polyethylene "
               "compression molded onto it (S1)", "Medium glenoid 26.5 mm (S1, S2)"],
    still_guessed=["every dimension of the post", "the porous structure (S1 only says it matches K202716 and K203108)",
                   "how the post locks into the polyethylene"],
    min_wall=0.8, min_hole=1.6, section_axis="x",
    method="Revolved-style post from cylinders: a chamfered head flange, a narrower neck (the undercut the polyethylene "
           "is molded around) and a post with a filleted tip, with four flutes cut along it (plain CadQuery). The "
           "polyethylene body and its fixation ring are not modeled.",
    print_note="{fit} Print it head down so the post grows straight up and the flutes stay open.",
    section_suggestion="the whole post is small enough to print at full size",
    role="The ingrowth anchor of a cemented anatomic glenoid: the polyethylene face articulates with the humeral head, "
         "and the post sits in a drilled hole in the glenoid vault so bone grows into its porous surface.",
    view=(1, -1, 0.7),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
