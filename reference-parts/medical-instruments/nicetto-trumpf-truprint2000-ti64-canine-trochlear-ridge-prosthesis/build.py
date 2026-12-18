"""Patient-specific canine trochlear ridge prosthesis (Nicetto and Longo, Vet Comp Orthop Traumatol 2024;
DMLS Grade 5 titanium). Reconstruction for digital-alloy-lab issue 580. The abstract gives no dimensions and the
two-part shape rests on a search snippet, so this is a medium-dog placeholder: a curved ridge wedge and a thin press-fit
plate. Grade D.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source('S1', 'Trochlear Ridge Prostheses for Reshaping Femoral Trochlear Ridges in Dogs with Patellar Luxation',
           'Vet Comp Orthop Traumatol 37(02):98-106 (Nicetto T, Longo F), DOI 10.1055/s-0043-1776331', '2024',
           'https://doi.org/10.1055/s-0043-1776331', 'CC BY-NC-ND 4.0',
           'abstract (read through NCBI E-utilities): workflow, case counts and outcomes; printer, alloy and shape from search snippets of the full text (pages blocked by bot checks); the use, the counts and the two-part idea'),
]
d = {
    "len": Dim(20.0, "est.: ridge prosthesis length for a medium dog (S1 gives none; patient-specific)", "+-8 mm"),
    "curv_r": Dim(45.0, "est.: radius of curvature of the ridge along its length", "+-15 mm"),
    "base_w": Dim(8.0, "est.: ridge wedge base width", "+-2 mm"),
    "top_w": Dim(2.2, "est.: ridge crest width", "+-0.8 mm"),
    "height": Dim(5.0, "est.: ridge wedge height above the bone surface", "+-2 mm"),
    "plate_t": Dim(0.8, "est.: press-fit plate thickness (research note: intraosseous plate thickness)", "+-0.3 mm"),
    "plate_l": Dim(14.0, "est.: press-fit plate length along the ridge", "+-4 mm"),
    "plate_d": Dim(10.0, "est.: press-fit plate depth into the bone", "+-3 mm"),
}
v = lambda k: float(d[k].value)

R = v("curv_r")
bw, tw, h = v("base_w"), v("top_w"), v("height")
# profile of the ridge in the XZ plane at angle 0: steeper on the groove side (+X), gentler on the outside
prof = (cq.Workplane("XZ").polyline([(R - bw / 2, 0), (R + bw / 2, 0), (R + tw / 2 + 0.4, h), (R - tw / 2 - 0.9, h)]).close())
ang = math.degrees(v("len") / R)
wedge = prof.revolve(ang, (0, 0, 0), (0, 1, 0))
plate = (cq.Workplane("XY").box(v("plate_t"), v("plate_l"), v("plate_d") + 0.4, centered=(True, True, False))
         .translate((R, 0, -v("plate_d")))
         .rotate((0, 0, 0), (0, 0, 1), ang / 2))
shape = wedge.union(plate)
assert len(shape.solids().vals()) == 1, len(shape.solids().vals())

part = Part(
    slug="nicetto-trumpf-truprint2000-ti64-canine-trochlear-ridge-prosthesis",
    name="Canine trochlear ridge prosthesis (TRP), DMLS Grade 5 titanium, medium-dog size (Nicetto and Longo)",
    catalog_id="nicetto-trumpf-truprint2000-ti64-canine-trochlear-ridge-prosthesis", material="Ti-6Al-4V",
    process="DMLS (LPBF)",
    grade="D",
    grade_reason="S1 (abstract) gives the use (dogs with patellar luxation, 60 trochleae), Grade 5 titanium on a TRUMPF "
                 "TruPrint 2000 (search snippets), and a two-part shape (a ridge part and a rectangular press-fit part "
                 "in the bone; also a search snippet). No dimensions: the 20 mm length, 45 mm curvature, 8 x 5 mm "
                 "section and the 0.8 mm plate are estimates for a medium dog: D.",
    sources=S, dims=d,
    plausible=["a curved ridge wedge 20 mm long, 8 mm wide at the base and 5 mm high, with an asymmetric crest",
               "a straight rectangular press-fit plate 14 x 10 mm and 0.8 mm thick, centered under the wedge",
               "a medium-dog size (each real implant is patient-specific)"],
    pins_down=["a two-part implant: a ridge part and a rectangular press-fit part in the bone (S1, from a search snippet)",
               "Grade 5 titanium on a TruPrint 2000 (S1, from search snippets)"],
    still_guessed=["every dimension", "the ridge's curvature and profile", "whether the plate has holes, ribs or a porous "
                   "surface"],
    min_wall=v("plate_t"), min_hole=None, section_axis="x", section_at=None, view=(1.0, -1.0, 0.8),
    role="Raises a deficient femoral trochlear ridge so the kneecap stays in its groove in a dog with patellar luxation, "
         "as an alternative to deepening the groove (S1).",
    method="""
1. S1's abstract gives the clinical use and counts; the two-part shape comes from a search snippet of the full text.
2. The ridge part is a trapezoid profile (8 mm base, 2.2 mm crest, 5 mm high) revolved about a 45 mm radius through the
   angle that gives a 20 mm length.
3. The plate is a 14 x 10 x 0.8 mm box centered under the ridge's mid point, reaching 0.4 mm into the wedge.
""",
    section_suggestion="the whole implant, about 12 x 21 x 15 mm, at full size on the D25 sleeve",
    print_note="""
At full size it fits the D25 sleeve. The 0.8 mm plate is above FT-1's 0.40 mm wall limit; print the ridge down with
the plate pointing up, or the plate flat if the thin face needs a test.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.15)
