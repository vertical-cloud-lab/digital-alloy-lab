"""F-35 BALD (bleed air leak detect) bracket, electron-beam-melted (EBM) titanium (Lockheed Martin with Oak Ridge
National Laboratory, 2013). Reconstruction for issue 430 from the ORNL photo of the bracket, scaled from an assumed
#10 fastener hole. Every number is a Dim with its source. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Analysis of business models for the use of additive manufacturing for maintenance and sustainment "
           "(thesis)", "(Edison reference)", "2017", "", "copyrighted, cited only",
           "the catalog row: buy-to-fly 33:1 to about 1:1, properties consistent with conventional"),
    Source("S2", "Laser-based additive manufacturing technologies for aerospace applications",
           "Advanced Engineering Materials", "2019", "https://doi.org/10.1002/adem.201900617", "copyrighted, cited only",
           "the catalog row"),
    Source("S3", "Case study: additive manufacturing of aerospace brackets (R. R. Dehoff, C. Tallman, C. E. Duty, "
           "W. H. Peter, Y. Yamamoto, W. Chen, C. A. Blue)", "Advanced Materials & Processes 171(3):19-22 (ASM); "
           "OSTI 1069333", "2013-03", "https://www.osti.gov/biblio/1069333-case-study-additive-manufacturing-aerospace-brackets",
           "copyrighted, cited only",
           "the BALD bracket on the hot side of the engine of the F-35, a tertiary structure under light loading, "
           "chosen to show AM cutting cost and scrap (abstract via search summary; full text not read)"),
    Source("S4", "Electron beam melting technology improvements, CRADA final report NFE-12-04045 (R. R. Dehoff)",
           "Oak Ridge National Laboratory, ORNL/TM-2019/1092", "2019-01-18",
           "https://info.ornl.gov/sites/publications/Files/Pub122196.pdf",
           "approved for public release; copyrighted, cited only",
           "fig. 1 (right): photo of the BALD bracket, listed among ORNL/Arcam EBM applications (process EBM)"),
]
PX = 0.192  # mm/px in S4 fig. 1 (814 px image), from the assumed #10 (5.0 mm) foot hole of 26 px; +-30 %
PH = f"S4 fig. 1 photo, scaled at {PX} mm/px from the assumed 5.0 mm foot hole"
d = {
    "foot_hole": Dim(5.0, "est.: #10 fastener clearance; 26 px in S4 fig. 1", "+-30 %", note="sets the photo scale"),
    "plate_len": Dim(520 * PX, PH + "; 520 px between the two bends", "+-30 %"),
    "plate_h": Dim(230 * PX, PH + "; 230 px tall", "+-30 %"),
    "t": Dim(2.0, PH + "; edge about 10 px", "+-0.8"),
    "big_hole": Dim(120 * PX, PH + "; 120 px across (the round openings)", "+-30 %"),
    "ring_od": Dim(185 * PX, PH + "; raised ring around each opening", "+-30 %"),
    "ring_h": Dim(1.0, "est.: the spot-faced ring stands about half the plate thickness proud", "+-0.5"),
    "hole_pitch": Dim(200 * PX, PH + "; 200 px between opening centers", "+-30 %"),
    "foot_len": Dim(200 * PX, PH + "; bent foot about 200 px long", "+-35 %"),
    "foot_w": Dim(120 * PX, PH, "+-35 %"),
    "tab_len": Dim(70 * PX, PH + "; small bent tab at the far end", "+-40 %"),
    "tab_w": Dim(55 * PX, PH, "+-40 %"),
    "tab_hole": Dim(4.2, "est.: #8 fastener clearance (a screw is visible in the tab)", "+-1"),
    "bend_r": Dim(2.0, "est.: inside bend radius, about 1 t (the shape copies the formed/machined original)", "+-1"),
}
v = lambda k: float(d[k].value)

L, H, t = v("plate_len"), v("plate_h"), v("t")
# main plate in the XZ plane, thickness toward +y; top-left corner chamfered and the right end notched (S4 photo)
plate_pts = [(0, 0), (L, 0), (L, H * 0.55), (L - 6, H * 0.62), (L - 6, H), (16, H), (0, H * 0.70)]
plate = cq.Workplane("XZ").polyline(plate_pts).close().extrude(-t)
# raised rings and openings
x1 = L / 2 - v("hole_pitch") / 2
x2 = L / 2 + v("hole_pitch") / 2
zc = H * 0.48
for x in (x1, x2):
    ring = cq.Workplane("XZ", origin=(0, 0, 0)).center(x, zc).circle(v("ring_od") / 2).extrude(v("ring_h"))
    plate = plate.union(ring)
for x in (x1, x2):
    plate = plate.cut(cq.Workplane("XZ").center(x, zc).circle(v("big_hole") / 2).extrude(20, both=True))
# bent foot at the left end: turns 90 deg toward -y along the plate's lower left edge, rounded tip with a hole
fl, fw = v("foot_len"), v("foot_w")
foot = (cq.Workplane("YZ").moveTo(t, 2).lineTo(-fl + fw / 2, 2).threePointArc((-fl, 2 + fw / 2), (-fl + fw / 2, 2 + fw))
        .lineTo(0, 2 + fw * 1.25).lineTo(t, 2 + fw * 1.25).close().extrude(t))  # root overlaps the plate by t
foot = foot.cut(cq.Workplane("YZ").center(-fl + fw / 2, 2 + fw / 2).circle(v("foot_hole") / 2).extrude(t * 3, both=True))
# small tab at the right end, bent 90 deg toward -y, with a screw hole
tl, tw = v("tab_len"), v("tab_w")
# the tab rises from the notched upper end of the plate (x = L - 6) and its root overlaps the plate by t
tab = (cq.Workplane("YZ", origin=(L - 6 - t, 0, 0)).moveTo(t, H - tw).lineTo(-tl + tw / 2, H - tw)
       .threePointArc((-tl, H - tw / 2), (-tl + tw / 2, H)).lineTo(t, H).close().extrude(t))
tab = tab.cut(cq.Workplane("YZ", origin=(L - 6 - t, 0, 0)).center(-tl + tw / 2, H - tw / 2).circle(v("tab_hole") / 2)
              .extrude(t * 3, both=True))
body = plate.union(foot).union(tab)
# bend fillets on the inside of the two 90 deg bends
try:
    body = body.edges(cq.selectors.BoxSelector((-0.5, -0.5, 1), (0.5, 0.5, H))).fillet(v("bend_r"))
except Exception:
    pass

part = Part(
    slug="lockheed-f35-bald-bleed-air-leak-detect-bracket",
    name="F-35 BALD (bleed air leak detect) bracket, EBM titanium (Lockheed Martin / ORNL, 2013)",
    catalog_id="lockheed-f35-bald-bleed-air-leak-detect-bracket",
    material="Ti-6Al-4V",
    process="EBM",
    grade="C",
    grade_reason="shape from the ORNL photo of the bracket (S4 fig. 1): a thin plate with two ringed round openings, a "
                 "bent foot with one hole and a small bent tab; the scale rests on assuming the foot hole is a #10 "
                 "clearance (5 mm, 26 px), so sizes are +-30 %.",
    sources=S,
    dims=d,
    plausible=["Ti-6Al-4V: the alloy is not stated in what I read; Arcam EBM's standard titanium grade is assumed",
               "the hidden back face and the exact bend geometry", "the opening size (23 mm) as a grommet or "
               "sensing-element passage"],
    pins_down=["the shape: one flat plate, two round openings with raised rings, a 90-degree foot with a fastener "
               "hole, a small 90-degree tab with a screw (S4 fig. 1)", "process EBM (S4); a lightly loaded tertiary "
               "structure on the hot side of the engine (S3)"],
    still_guessed=["absolute scale (+-30 %)", "what passes through the openings", "alloy grade"],
    min_wall=v("t"), min_hole=v("tab_hole"),
    section_axis="x", section_at=0.0 + 1.0 * 0 + L / 2 - v("hole_pitch") / 2, view=(0.6, -1.2, 0.7),
    role="A small bracket in the F-35's bleed air leak detection (BALD) system, on the hot side of the F135 engine "
         "installation: it holds the leak-detect sensing elements or their fittings along the bleed ducts (the two "
         "round openings). Lockheed Martin and Oak Ridge National Laboratory made it by electron beam melting as a "
         "case study in cutting cost and scrap: the machined original had a buy-to-fly ratio of about 33:1, the "
         "printed one about 1:1, and as a lightly loaded tertiary structure it was easier to certify (S1, S3).",
    method="""
1. Shape from S4 fig. 1 (a photo of the bracket over an F-35): a flat plate with a chamfered corner and a notched
   end, two round openings each in a raised spot-faced ring, a 90-degree foot at one end with a fastener hole near
   its rounded tip, and a small 90-degree tab with a screw at the other.
2. Scale: assuming the foot hole is a #10 clearance (5.0 mm, 26 px) gives 0.192 mm/px: the plate is about 100 x 44 mm,
   2 mm thick, with 23 mm openings 38 mm apart (+-30 %).
3. Ring height, bend radius and the tab-hole size are estimates.
""",
    section_suggestion="the plate with both ringed openings, full size, lying flat (about 100 x 44 x 3 mm) fits the T3 "
                       "plate; the foot and tab are bent up out of plane and would print as short walls",
    print_note="""
Lying on its back face the bracket is about 100 x 44 mm with the foot and tab standing up 38 and 13 mm; the plate
and rings fit the T3 plate full size if the foot is trimmed to the 11 mm build height, or the whole bracket fits at
the scale the wrapper reports. The 2 mm plate and 1 mm rings are well above FT-1's resolution.
""",
)

if __name__ == "__main__":
    print("solids in body:", len(body.solids().vals()))
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.02, angtol=0.2)
