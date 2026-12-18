"""Saipem / Vallourec first-of-a-kind WAAM subsea flange (OTC 32364-MS, "Wire arc additive manufacturing for subsea
components: the first of a kind 3D printed subsea flange"). Reconstruction for issue 578 (grade B): the paper's abstract
(S1, read from Crossref's public metadata) states the part: an 11 in. API 6A 10,000 psi welding-neck flange in an
ASTM A694 F65 equivalent grade, printed by Vallourec for a Saipem R&D initiative and qualified to DNVGL-ST-B203 AMC 3.
The flange, hub, bolting and ring groove follow API 6A's Type 6BX table for that size and class (S3) and the BX-158
groove (S4); the weld neck beyond the standard hub is plausible. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
S = [
    Source("S1", "Wire arc additive manufacturing for subsea components: the first of a kind 3D printed subsea flange",
           "Offshore Technology Conference, OTC-32364-MS", "2023", "https://doi.org/10.4043/32364-MS", "copyrighted, cited only",
           "abstract, read from Crossref's public metadata for the DOI: Saipem launched an R&D initiative in 2021 to use WAAM for "
           "subsea pipeline components and assigned the first trial, a subsea flange, to Vallourec; ASTM A694 F65 equivalent "
           "grade; a welding neck 11 in. API 6A (10,000 psi) flange, the largest part Vallourec had printed by WAAM; "
           "manufactured, inspected and tested to DNVGL-ST-B203 for AMC 3; a pre-build piece first, then the full-scale flange, "
           "with destructive tests in critical areas after NDT"),
    Source("S2", "Edison literature search: oil and gas", "this repository, edison/oil-gas/answer.md", "2026-12-17",
           "edison/oil-gas/answer.md", "search summary (ours)", "summary"),
    Source("S3", "Dimensions of API 6A Type 6BX integral flanges, 2,000-20,000 psi working pressure", "Wermac", "n.d.",
           "https://wermac.org/flanges/dimensions_api-6a_6bx-integral-flanges_2000-20000-psi.html", "web page, cited only",
           "API Spec 6A's 6BX table, 10,000 psi, 11 in. row: bore 11.03 in., OD 25.75 in., raised face 16.88 in. diameter, total "
           "thickness 5.56 in., hub 17.75 in. at the flange and 15.75 in. at its end, 4.06 in. long with a 0.62 in. radius; "
           "bolt circle 22.25 in., 16 bolts of 1-3/4 in. in 1.88 in. holes; ring BX-158"),
    Source("S4", "Technical data sheet: style BX ring type joint gasket", "TME (gasket maker)", "2012",
           "https://cdn.shopify.com/s/files/1/0881/7528/files/TME_BX.pdf", "data sheet, cited only",
           "BX-158 (11 in., 10,000-20,000 psi): groove outside diameter 14.064 in., width 1.149 in., depth 0.56 in.; ring "
           "outside diameter 13.860 in."),
]
std = "S3 (API 6A 6BX, 10,000 psi, 11 in.)"
d = {
    "bore": Dim(round(11.03 * IN, 1), std + ": 11.03 in. bore", "+-1"),
    "flange_od": Dim(round(25.75 * IN, 1), std + ": 25.75 in. +-0.12 in.", "+-3"),
    "total_thickness": Dim(round(5.56 * IN, 1), std + ": 5.56 in. including the raised face", "+-2"),
    "raised_face_dia": Dim(round(16.88 * IN, 1), std + ": 16.88 in.", "+-2"),
    "raised_face_height": Dim(6.4, "est.: 0.25 in.; the height is not in S3's table", "+-3"),
    "hub_dia_at_flange": Dim(round(17.75 * IN, 1), std + ": 17.75 in.", "+-2"),
    "hub_dia_at_end": Dim(round(15.75 * IN, 1), std + ": 15.75 in.", "+-2"),
    "hub_length": Dim(round(4.06 * IN, 1), std + ": 4.06 in. from the back of the flange", "+-2"),
    "hub_radius": Dim(round(0.62 * IN, 1), std + ": 0.62 in.", "+-1"),
    "bolt_circle": Dim(round(22.25 * IN, 1), std + ": 22.25 in.", "+-0.5"),
    "bolt_holes": Dim(16, std + ": 16 bolts of 1-3/4 in.", "0", unit="count"),
    "bolt_hole_dia": Dim(round(1.88 * IN, 1), std + ": 1.88 in. +0.09 in.", "+2.3/-0"),
    "groove_od": Dim(round(14.064 * IN, 1), "S4: BX-158 groove outside diameter 14.064 in.", "+-0.2"),
    "groove_width": Dim(round(1.149 * IN, 1), "S4: BX-158 groove width 1.149 in. (drawn square-sided; BX grooves have tapered walls)", "+-0.2"),
    "groove_depth": Dim(round(0.56 * IN, 1), "S4: BX-158 groove depth 0.56 in.", "+-0.5"),
    "weld_end_od": Dim(round(12.75 * IN, 1), "est.: NPS 12 line pipe (12.75 in. OD), which with an 11 in. bore needs a 0.875 in. wall; S1 "
                       "does not name the pipe", "+-25"),
    "neck_length": Dim(round(4.0 * IN, 1), "est.: from the end of the standard hub to the weld end", "+-40"),
    "weld_bevel": Dim(37.5, "est.: standard butt-weld bevel (ASME B16.25)", "+-2.5", unit="deg"),
}
v = {k: float(x.value) for k, x in d.items()}
R_b, R_od, T = v["bore"] / 2, v["flange_od"] / 2, v["total_thickness"]
R_rf, h_rf = v["raised_face_dia"] / 2, v["raised_face_height"]
R_h1, R_h2, L_h, r_h = v["hub_dia_at_flange"] / 2, v["hub_dia_at_end"] / 2, v["hub_length"], v["hub_radius"]
R_we, L_n = v["weld_end_od"] / 2, v["neck_length"]
z_back = T                    # face (raised face top) at z = 0, back of the flange at z = T
z_hub = T + L_h               # end of the standard hub
z_end = z_hub + L_n           # weld end
# revolved outside profile with the bore, from the face to the weld end; the hub's fillet at the back of the flange is
# approximated by a 45 deg chamfer of the same size
pts = [(R_b, 0), (R_rf, 0), (R_rf, h_rf), (R_od, h_rf), (R_od, z_back), (R_h1 + r_h, z_back), (R_h1, z_back + r_h),
       (R_h2, z_hub), (R_we, z_hub + 0.5 * L_n), (R_we, z_end), (R_b, z_end)]
body = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
nb, R_bc, r_bh = int(v["bolt_holes"]), v["bolt_circle"] / 2, v["bolt_hole_dia"] / 2
holes = [cq.Solid.makeCylinder(r_bh, T + 2, cq.Vector(R_bc * math.cos(2 * math.pi * (k + 0.5) / nb),
                                                       R_bc * math.sin(2 * math.pi * (k + 0.5) / nb), -1)) for k in range(nb)]
body = body.cut(cq.Workplane().add(cq.Compound.makeCompound(holes)))
G, N, E = v["groove_od"] / 2, v["groove_width"], v["groove_depth"]
body = body.cut(cq.Workplane("XY").workplane(offset=-0.5).circle(G).circle(G - N).extrude(E + 0.5))
# weld bevel at the neck end, down to a 1.6 mm land
t_end = R_we - R_b
bev = (t_end - 1.6) * math.tan(math.radians(v["weld_bevel"]))
body = body.cut(cq.Workplane("XZ").polyline([(R_b + 1.6, z_end + 0.1), (R_we + 0.1, z_end + 0.1), (R_we + 0.1, z_end - bev)])
                .close().revolve(360, (0, 0, 0), (0, 1, 0)))
vol = body.val().Volume()
d["model_mass"] = Dim(round(vol * 7.85e-6), "computed from the model at 7.85 g/cm3", "", unit="kg")

part = Part(
    slug="waam-subsea-flange-otc-32364",
    name="Saipem / Vallourec WAAM subsea flange (OTC 32364): 11 in. API 6A 10,000 psi welding-neck flange in F65-equivalent steel",
    catalog_id="waam-subsea-flange-otc-32364",
    material="Steel A694 F65",
    process="WAAM (wire arc additive manufacturing), machined",
    grade="B",
    grade_reason="The paper's abstract (S1) states the part: an 11 in. API 6A 10,000 psi welding-neck flange in an A694 F65 equivalent "
                 "grade. Its flange, hub, bolting and ring groove follow API 6A's 6BX table for that size and class (S3) and the "
                 "BX-158 groove (S4). The weld neck beyond the standard hub, the raised-face height and the hub fillet's shape are "
                 "plausible, and the paper's own drawing was not read.",
    sources=S,
    dims=d,
    plausible=["the weld neck from the end of the standard hub to an NPS 12 weld end (4 in.)", "the raised-face height (0.25 in.)",
               "square-sided ring groove (BX grooves have tapered walls)", "the hub fillet drawn as a chamfer",
               "as-printed WAAM stock and machining allowance not drawn"],
    pins_down=["the part: a welding-neck 11 in. API 6A 10,000 psi subsea flange, the largest part Vallourec had printed by WAAM, for "
               "a Saipem R&D initiative on WAAM subsea pipeline components (S1)", "ASTM A694 F65 equivalent grade; DNVGL-ST-B203 "
               "AMC 3; a pre-build piece, then the full-scale flange with destructive tests after NDT (S1)", "flange OD, thickness, "
               "raised face, hub, bolt circle, 16 bolt holes and ring BX-158 from API 6A's table (S3) and the groove (S4)"],
    still_guessed=["the neck length and weld-end size", "the paper's own drawing and machining allowances"],
    min_wall=round(R_we - R_b, 1),
    min_hole=round(2 * r_bh, 1),
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.1, 0.7),
    role="Welding-neck flange for a subsea pipeline system, rated 10,000 psi (API 6A, ring joint BX-158): the first trial of Saipem's "
         "2021 R&D initiative to make subsea pipeline components by WAAM, printed by Vallourec and qualified to DNVGL-ST-B203 AMC 3 (S1).",
    method="""
1. S1's abstract (public in Crossref's metadata for the DOI) names the part: a welding-neck 11 in. API 6A 10,000 psi flange in an ASTM A694 F65 equivalent grade, made and tested to DNVGL-ST-B203 AMC 3.
2. API 6A's Type 6BX table for 11 in. at 10,000 psi (as reproduced by S3) gives the 11.03 in. bore, the 25.75 in. OD, the 5.56 in. total thickness, the 16.88 in. raised face, the hub (17.75 in. at the flange, 15.75 in. at 4.06 in., 0.62 in. radius), and 16 holes of 1.88 in. on a 22.25 in. circle (placed off the center lines, as API and ASME drill them); S4 gives the BX-158 groove (14.064 in. outside, 1.149 in. wide, 0.56 in. deep).
3. Beyond the standard hub, a plausible 4 in. neck tapers to an NPS 12 weld end (12.75 in. OD, so a 0.875 in. wall at the 11 in. bore) with a 37.5 deg bevel; the raised-face height (0.25 in.) is plausible. The model weighs about `model_mass` kg in steel.
""",
    section_suggestion="not an FT-1 part (654 mm): print/groove-slab-11mm, a full-size 106 x 11 x 47 mm slab through the ring groove and raised face, fits T3",
    print_note="""
At 654 mm and several hundred kilograms, this flange is a WAAM part far outside FT-1's scale. The full-size slab in
`print/groove-slab-11mm` (106 x 11 x 47 mm, lying flat on T3) crosses the bore edge, the raised face and its step, and the
BX-158 groove: it shows how a small machine holds a ring-joint groove's flat bottom and square corners, nothing about the
WAAM build itself.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.4, angtol=0.3)
