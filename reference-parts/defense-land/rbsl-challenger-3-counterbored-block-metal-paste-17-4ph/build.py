"""Challenger 3 prototype production part: a block with a central counterbored hole between two side bars, printed by
Rheinmetall BAE Systems Land (RBSL) by Metal Paste Deposition in 17-4PH stainless steel on a ceramic-paste raft, and
photographed mid print in a lightweighted (lattice infill) and a full-infill version (S1). Reconstruction for issue
575 from that one photo. No dimension, drawing or scale object is published, so every size is an estimate.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Huge opportunities but no hype (fonmag, Formnext magazine)",
           "Mesago Messe Frankfurt (Formnext); images from Rheinmetall BAE Systems Land", "2026-09-09",
           "https://formnext.mesago.com/frankfurt/en/industry-insights/fonmag/fonmag_articles_new/"
           "huge-opportunities-but-no-hype.html",
           "copyrighted, cited only (photos kept out of the repo)",
           "photo Media-04, captioned 'Challenger 3 prototype production part mid print - manufactured by Metal Paste "
           "Deposition using 17-4PH Stainless Steel and Ceramic Paste. Lightweighted on left and full infill on "
           "right.': two copies side by side on white ceramic-paste rafts under the nozzle, each a center block with "
           "a counterbored hole between two side bars; the material and the process"),
    Source("S2", "3D printing bolsters tank production amid new UK investments", "3D Printing Industry",
           "2025-01-15",
           "https://3dprintingindustry.com/news/3d-printing-bolsters-tank-production-amid-new-uk-investments-235670/",
           "copyrighted, cited only",
           "RBSL uses design for AM to print several production parts on Challenger 3, and as design authority leads "
           "the qualification of its printed parts"),
]

d = {
    "center_w": Dim(50.0, "est.: no dimension or scale object is published. Paste layers on the photographed faces, "
                          "at an assumed 0.3 mm each, put the height printed so far near 10 mm, and the center "
                          "block's front face is about 4.8 times as wide as that", "+-40 %",
                    note="sets the scale of the rest"),
    "length": Dim(56.0, "S1, the counterbore's ellipse gives the view's foreshortening: the block is about 1.1 times "
                        "as long as it is wide", "+-30 %"),
    "height": Dim(14.0, "est.: the photo is mid print, so the finished part is taller than the ~10 mm shown",
                  "+-40 %"),
    "bar_w": Dim(21.0, "S1, each side bar about 0.42 of the center block's width", "+-25 %"),
    "gap": Dim(2.5, "S1, a narrow gap between each bar and the block, running down to the raft", "+-50 %"),
    "hole": Dim(15.5, "S1, the through hole about 0.31 of the block's width (an M14 clearance hole, est.)",
                "+-25 %"),
    "cbore_d": Dim(27.5, "S1, the counterbore about 0.55 of the block's width", "+-20 %"),
    "cbore_depth": Dim(3.0, "S1, a shallow step at the top of the hole", "+-50 %"),
    "edge_r": Dim(1.0, "est.: small vertical edge radius of a paste-extruded outline", "+-1 mm"),
}
v = lambda k: float(d[k].value)
cw, L, H, bw, g = v("center_w"), v("length"), v("height"), v("bar_w"), v("gap")

center = cq.Workplane("XY").rect(cw, L).extrude(H).edges("|Z").fillet(v("edge_r"))
center = center.cut(cq.Workplane("XY").workplane(offset=-1).circle(v("hole") / 2).extrude(H + 2))
center = center.cut(cq.Workplane("XY").workplane(offset=H - v("cbore_depth")).circle(v("cbore_d") / 2)
                    .extrude(v("cbore_depth") + 1))
bars = []
for sx in (-1, 1):
    xc = sx * (cw / 2 + g + bw / 2)
    bars.append(cq.Workplane("XY").center(xc, 0).rect(bw, L).extrude(H).edges("|Z").fillet(v("edge_r")))
body = cq.Compound.makeCompound([center.val(), bars[0].val(), bars[1].val()])

part = Part(
    slug="rbsl-challenger-3-counterbored-block-metal-paste-17-4ph",
    name="Challenger 3 prototype production part (block with a counterbored hole between two side bars), printed by "
         "RBSL by Metal Paste Deposition in 17-4PH (2026)",
    catalog_id="rbsl-challenger-3-counterbored-block-metal-paste-17-4ph", material="17-4PH",
    process="Metal Paste Deposition (paste extrusion on a ceramic-paste raft, then sintering)",
    grade="D",
    grade_reason="the layout is read from one oblique photo of the part mid print (S1), with no dimension, drawing or "
                 "scale object; the 50 mm block width comes from an assumed layer height (+-40 %) and every other "
                 "length is a ratio of it.",
    sources=S, dims=d,
    plausible=["the overall size", "the finished height (the photo is mid print)", "a plain through hole under the "
               "counterbore", "solid infill throughout (the full-infill version; the lightweighted one has a "
               "diamond lattice inside)", "three separate bodies, as photographed: whether the bars join the block "
               "above the layers shown is not known"],
    pins_down=["a rectangular center block with a central through hole and a wider, shallow counterbore on top (S1)",
               "a full-length bar on each side, separated from the block by a narrow gap that runs down to the raft "
               "(S1)", "printed flat by Metal Paste Deposition in 17-4PH on a ceramic-paste raft, in a lightweighted "
               "(lattice) and a full-infill version (S1)"],
    still_guessed=["every absolute size", "what the part does and where it fits on Challenger 3", "the fastener",
                   "the finished height and top surface"],
    min_wall=(v("cbore_d") - v("hole")) / 2, min_hole=v("hole"), section_axis="x", view=(1.2, -1.5, 1.1),
    role="Not stated. RBSL calls it a Challenger 3 prototype production part (S1); a block with a counterbored bolt "
         "hole between two bars reads as a spacer, mounting block or bracket (est.). It is one of the several "
         "Challenger 3 production parts RBSL prints with design for AM (S2).",
    method="""
1. S1's photo (Media-04) shows two copies side by side on white ceramic-paste rafts under the nozzle: a lightweighted
   one (open lattice infill) and a full-infill one. Each is a center block with a counterbored hole between two
   full-length bars, with narrow gaps that run down to the raft.
2. The counterbore's ellipse gives the view's foreshortening, so the block is about 1.1 times as long as wide; the
   through hole is about 0.31 and the counterbore about 0.55 of the block's width, and each bar about 0.42.
3. With no scale object, the width comes from the paste layers: at an assumed 0.3 mm each the height printed so
   far is near 10 mm, and the block's front face is about 4.8 times that, so 50 mm (+-40 %). The finished height
   is set at 14 mm.
4. The model is the full-infill version, kept as three bodies as photographed.
""",
    section_suggestion="the center block's middle at full size, 47 x 47 x 11 mm from the top: the counterbore and "
                       "the through hole, on the T3 plate",
    print_note="""
At about 97 x 56 x 14 mm the part is a little too wide and too tall for the T3 plate whole. A full-size piece is the
middle of the center block, cut 11 mm down from the top (47 x 47 x 11 mm, T3): the counterbore and the through hole
at full size. The real part is sintered 17-4PH paste, so an LPBF 316L copy (FT-1's second powder) compares two
processes on one geometry. The side bars are plain blocks and need no piece of their own.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body), HERE, tol=0.05, angtol=0.2)
