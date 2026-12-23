"""WIN-vSL lingual bracket (DW Lingual Systems): a flat lingual bracket whose body is built by selective laser melting,
with a vertical (occlusally opening) 0.018 in slot, curved occlusal wings and a gingival hook, welded to a
prefabricated custom base. Reconstruction for digital-alloy-lab issue 580. The slot, the archwires, the SLM body, the
re-milled slot and the welded base are stated; the body and base sizes are not, so the bracket is a typical flat
lingual bracket on a mean upper canine (grade D).
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
import ortho  # noqa: E402

S = [
    Source("S1", "Angulationskontrolle pur: das neue selbstligierende WIN-Bracket (KN Kieferorthopaedie Nachrichten "
           "09/22)", "ZWP online; figures by DW Lingual Systems and an orthodontic practice", "2022-09-12",
           "https://www.zwp-online.info/fachgebiete/kieferorthopaedie/multibandtechnik/"
           "angulationskontrolle-pur-das-neue-selbstligierende-win-bracket", "copyrighted, cited only",
           "the WIN-vSL bracket: a vertical slot of exactly 0.018 in held closed by a c-shaped superelastic NiTi clip; "
           "bracket bodies made by selective laser melting; about 20 pre-individualized versions differing mainly in "
           "width and in the inclination of the wings and hooks; the individual bracket information is programmed "
           "in by a subtractive process, so the bracket stays as flat as the original WIN; curved occlusal wings "
           "behind which a thin round wire can be laid, and gingival hooks; archwires from 0.012 in round to "
           "0.016 x 0.024 in steel"),
    Source("S2", "WIN lingual brackets (orthodontic practice information page)", "madsen.de (German orthodontic "
           "practice)", "", "https://www.madsen.de/en/wp-json/wp/v2/pages/12743", "copyrighted, cited only",
           "the bracket body is laser-melted from metal powder, not cast; the slot is re-milled; the bodies are "
           "welded to prefabricated bracket bases"),
    Source("S3", "Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)", "Nelson SJ",
           "2015", "https://doi.org/10.1016/C2012-0-01325-2", "copyrighted, cited only",
           "mean maxillary canine crown: 7.5 mm mesiodistal, 8.0 mm labiolingual, 10.0 mm tall"),
]
d = {
    "slot_w": Dim(0.457, "S1 (stated): the slot is exactly 0.018 in", "exact (design)"),
    "slot_d": Dim(0.635, "est.: 0.025 in slot depth, the usual partner of a 0.018 in slot; S1's largest wire is "
                         "0.016 x 0.024 in", "+-0.05 mm"),
    "pad_w": Dim(5.5, "est.: base covers most of the canine's lingual surface mesiodistally (7.5 mm crown, S3)",
                 "+-1 mm"),
    "pad_h": Dim(5.0, "est.: base height from the cingulum toward the incisal third", "+-1 mm"),
    "pad_t": Dim(0.4, "est.: prefabricated custom base thickness", "+-0.15 mm"),
    "pad_r": Dim(6.0, "est.: radius of the lingual surface's mesiodistal curvature the base follows", "+-2 mm"),
    "body_w": Dim(3.0, "est.: body width mesiodistally (S1: widths are pre-individualized)", "+-1 mm"),
    "body_h": Dim(2.8, "est.: body height, gingival to occlusal", "+-0.5 mm"),
    "body_y": Dim(1.5, "est.: body projection lingually from the base ('flat', S1)", "+-0.5 mm"),
    "slot_y": Dim(0.45, "est.: slot's inner wall 0.45 mm from the base", "+-0.2 mm"),
    "wing_h": Dim(0.7, "est.: curved occlusal wings stand 0.7 mm above the body and curl toward the tooth", "+-0.3 mm"),
    "hook_d": Dim(0.7, "est.: gingival hook wire diameter", "+-0.2 mm"),
    "hook_l": Dim(1.4, "est.: gingival hook length", "+-0.5 mm"),
}
v = lambda k: float(d[k].value)

# local frame: x mesiodistal, y lingual (away from the tooth), z toward the incisal edge (occlusal)
R, pt = v("pad_r"), v("pad_t")
pad = (cq.Workplane("XY").circle(R + pt).circle(R).extrude(v("pad_h")).translate((0, -R, -v("pad_h") / 2))
       .intersect(cq.Workplane("XY").box(v("pad_w"), 4.0, v("pad_h"))))
pad = pad.edges("|Y").fillet(0.8)
y0 = pt - 0.08
bw, bh, by = v("body_w"), v("body_h"), v("body_y")
body = cq.Workplane("XY").box(bw, by, bh).translate((0, y0 + by / 2, 0))
body = body.edges("|X").fillet(0.25)
# curved occlusal wings: a lip on the lingual wall above the slot, rounded toward the tooth
wing = (cq.Workplane("XY").box(bw, 0.55, v("wing_h") + 0.3)
        .translate((0, y0 + by - 0.275, bh / 2 + (v("wing_h") + 0.3) / 2 - 0.3)))
wing = wing.edges("|X and >Z").fillet(0.25)
body = body.union(wing)
# vertical slot: opens toward the occlusal edge (+z), runs mesiodistally through the body
sw, sd = v("slot_w"), v("slot_d")
slot = cq.Workplane("XY").box(bw + 1, sw, sd + 1.5).translate(
    (0, y0 + v("slot_y") + sw / 2, bh / 2 - sd + (sd + 1.5) / 2))
# gingival hook: a short round wire leaving the lingual face's gingival edge, pointing gingivally and lingually
h0 = (0.0, y0 + by - 0.35, -bh / 2 + 0.35)
h1 = (0.0, h0[1] + 0.55, h0[2] - v("hook_l"))
hook = ortho.wire3d([h0, h1], v("hook_d"))
bracket = pad.union(body).union(hook).cut(slot)
sols = bracket.solids().vals()
assert len(sols) == 1, len(sols)
shape = cq.Workplane("XY").add(sols[0])

part = Part(
    slug="dw-lingual-systems-win-slm-custom-lingual-bracket",
    name="WIN-vSL lingual bracket with an SLM-built body, upper canine (DW Lingual Systems)",
    catalog_id="dw-lingual-systems-win-slm-custom-lingual-bracket", material="316L", process="SLM (LPBF) body",
    grade="D",
    grade_reason="S1 states the 0.018 in vertical slot and the features (curved occlusal wings, gingival hooks, a "
                 "NiTi clip, a flat build), S2 the laser-melted body, the re-milled slot and the welded base; no "
                 "body or base size is published. The bracket is drawn as a typical flat lingual bracket on a mean "
                 "upper canine (S3), so D with a stated slot. The material is drawn as 316L: S2 says only 'metal "
                 "powder', and the catalog row records a steel alloy.",
    sources=S, dims=d,
    plausible=["which tooth: an upper canine, where S1's cases show the vertical slot's angulation control",
               "the base as a 5.5 x 5 x 0.4 mm shell curved to a 6 mm radius",
               "the body (3.0 x 1.5 x 2.8 mm), the wing lip and the hook",
               "the 0.025 in slot depth (S1 states only the 0.018 in width)"],
    pins_down=["a vertical slot of 0.018 in, opening occlusally, closed by a c-shaped superelastic NiTi clip (S1)",
               "the body is laser-melted, the slot re-milled and the body welded to a prefabricated base (S1, S2)",
               "curved occlusal wings and gingival hooks, and a flat overall build (S1)"],
    still_guessed=["the real body, wing and hook shapes (S1's fig. 1 shows the design without a scale)",
                   "the base outline, which follows each tooth", "the clip (a separate NiTi part, not drawn)",
                   "the steel grade"],
    min_wall=pt, min_hole=sw, section_axis="x", section_at=0.0, view=(1.0, 1.0, 0.6),
    role="One of a full set of lingual brackets bonded to the inner surfaces of the teeth, so the appliance is not seen. "
         "DW Lingual Systems laser-melts the bracket bodies from about 20 pre-individualized versions, mills each "
         "patient's slot position into them, and welds them to custom bases; the WIN-vSL adds a NiTi clip that holds "
         "the wire in the vertical slot without ligatures.",
    method="""
1. S1 states the slot (0.018 in, vertical, i.e. opening toward the occlusal edge) and the features: curved occlusal
   wings, gingival hooks, a c-shaped NiTi clip and a body as flat as the original WIN. S2 states the laser-melted body,
   the re-milled slot and the weld to a prefabricated base. No sizes are published for the body or base.
2. The base is a 0.4 mm shell, 5.5 x 5 mm, curved to a 6 mm radius, on a mean upper canine (S3: 7.5 mm wide).
3. The body is 3.0 x 1.5 x 2.8 mm. The slot is 0.457 mm wide and 0.635 mm deep, opening occlusally, with its inner
   wall 0.45 mm from the base. A 0.55 mm lip stands 0.7 mm above the body on the lingual side (the curved occlusal
   wings), and a 0.7 mm round hook leaves the gingival edge.
""",
    section_suggestion="the whole bracket at full size (about 5.5 x 2.5 x 6 mm)",
    print_note="""
The bracket is about 5.5 x 2.5 x 6 mm and fits any FT-1 bed many times over. Its 0.457 mm slot is under FT-1's 0.80 mm
line for open channels, so as printed it would need the same re-milling the maker does (S2); printed on FT-1 it tests
how much of the slot survives as built. Steel is the real material; 316L is one of FT-1's powders.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.005, angtol=0.1)
