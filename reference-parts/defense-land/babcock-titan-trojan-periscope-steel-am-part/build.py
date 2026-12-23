"""Periscope clamp for the British Army's Titan and Trojan armored engineer vehicles, additively manufactured in steel
by Babcock (fitted January 2023), the first metal-printed parts on in-service British Army armored fleets.
Reconstruction for issue 575 from Babcock's photo of two engineers holding the printed parts in gloved hands (the
gloves for scale). Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Babcock produces first 3D metal parts for UK's armoured fleets", "Army Technology", "2023-01-13",
           "https://www.army-technology.com/news/babcock-produces-first-3d-metal-parts-for-uks-armoured-fleets/",
           "copyrighted text; photo MOD/Defence Imagery via Flickr, CC BY-SA 2.0",
           "'the steel components have been fitted onto in-service Titan and Trojan vehicle fleets'; 'used on the "
           "vehicles' periscope system'; obsolete parts printable 'in just days'. Its photo, captioned 'The 3D metal "
           "part featured on the Titan armoured vehicle's periscope system', is a stock MOD image of a Titan "
           "carrying its bridge: the part itself is not visible in it"),
    Source("S2", "Babcock installs first AM parts in active British Army vehicles", "Metal AM magazine", "2023-01-17",
           "https://www.metal-am.com/babcock-installs-first-3d-printed-parts-in-active-british-army-vehicles/",
           "copyrighted, cited only", "second account, read through a browser on a university network on 2026-12-18 "
           "(the site refuses the runner): steel components, the first AM parts supplied to the MOD, fitted to "
           "in-service Titan and Trojan vehicles as part of a periscope system; it names the part: 'parts that are "
           "obsolete or required in low quantity (such as the periscope clamp)'"),
    Source("S3", "Babcock produces first 3D metal parts for British Army Titan and Trojan vehicle fleets",
           "Military Leak", "2023-01-14",
           "https://militaryleak.com/2023/01/14/babcock-produces-first-3d-metal-parts-for-british-army-titan-and-trojan-vehicle-fleets",
           "copyrighted, cited only (photo kept out of the repo)",
           "Babcock's photo 'Babcock engineers first 3D metal parts for British Army to tackle obsolescence. (Photo by "
           "Babcock)' (800 x 548 px): two engineers each hold one small printed steel part, a stepped L-shaped block "
           "with a part number marked on its face, in gloved hands; shape and size are read from it"),
    Source("S4", "British Army tackles obsolescence with their first metal 3D printed parts", "3D ADEPT Media",
           "2023-01", "https://3dadept.com/british-army-tackles-obsolescence-with-their-first-metal-3d-printed-parts/",
           "copyrighted, cited only", "the same Babcock photo (465 x 350 px) and account"),
]
# Scale: in S3 a gloved finger (about 22 mm across, est.) spans about 15 px at the parts, so about 1.45 mm/px. Each
# part spans only about 30-33 by 23-24 px, so the outline is coarse and the depth (into the palm) is not seen.
d = {
    "length": Dim(47.0, "S3 photo, each part spans about 30-33 px at about 1.45 mm/px (gloved fingers for scale)",
                  "+-25 %", note="sets the scale of the rest"),
    "height": Dim(34.0, "S3, about 23-24 px tall", "+-25 %"),
    "step_len": Dim(0.4 * 47, "S3, the lower step takes about 0.4 of the length", "+-25 %"),
    "step_h": Dim(0.46 * 34, "S3, the lower step stands about 0.46 of the full height", "+-25 %"),
    "depth": Dim(18.0, "est.: not visible (the parts lie in the palm); a block about 0.4 of its length deep",
                 "+-50 %"),
    "hole": Dim(6.6, "est.: an M6 clearance hole through the lower step (no hole visible at this resolution)",
                "+-2 mm"),
    "edge_r": Dim(1.0, "est.: edge break", "+-1 mm"),
}
v = lambda k: float(d[k].value)
L, H, Ls, Hs, D = v("length"), v("height"), v("step_len"), v("step_h"), v("depth")

# x along the length, y the depth, z up; the tall end at x = 0..L-Ls, the lower step at x = L-Ls..L
prof = (cq.Workplane("XZ").moveTo(0, 0).lineTo(L, 0).lineTo(L, Hs).lineTo(L - Ls, Hs).lineTo(L - Ls, H)
        .lineTo(0, H).close())
body = prof.extrude(-D / 2, both=True)
body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(L - Ls / 2, 0).circle(v("hole") / 2).extrude(Hs + 2))
try:
    body = body.edges().fillet(v("edge_r"))
except Exception:
    pass

part = Part(
    slug="babcock-titan-trojan-periscope-steel-am-part",
    name="Titan / Trojan periscope clamp, additively manufactured in steel (Babcock, 2023)",
    catalog_id="babcock-titan-trojan-periscope-steel-am-part", material="316L",
    process="Metal AM ('Additive Layer Manufacturing'; LPBF est.), steel",
    grade="D",
    grade_reason="outline read from Babcock's photo of the printed parts held in gloved hands (S3): a small stepped "
                 "L-shaped block with a part number marked on its face, about 47 x 34 mm scaled from the gloved "
                 "fingers (+-25 %). Each part spans only about 30 px and its depth and any holes are not visible "
                 "(S1's photo is a stock image of the vehicle, not the part), so the model is an envelope. S1 says steel; the grade is not given, so 316L is assumed for the mass estimate.",
    sources=S, dims=d,
    plausible=["the through hole in the lower step", "the depth", "edge breaks"],
    pins_down=["a small stepped (L-profile) steel block, about 47 x 34 mm, marked with a part number (S3)",
               "steel, fitted to the periscope system of in-service Titan and Trojan vehicles in January 2023 (S1)",
               "the part is the periscope clamp (S2)"],
    still_guessed=["the depth and every hole, slot or thread", "how the clamp holds the periscope",
                   "the steel grade and the printing process"],
    min_wall=v("step_h"), min_hole=v("hole"), section_axis="y", view=(1.0, -1.3, 0.9),
    role="Small steel clamp (S2: 'the periscope clamp') in the periscope system on the British Army's Titan bridge-layer and Trojan "
         "armored engineer vehicles (both on the Challenger 2 hull), which gives the crews sight of their "
         "surroundings when closed down. The original was obsolete or needed only in small numbers; Babcock printed "
         "replacements at its additive manufacturing center with Plymouth Science Park and fitted them to "
         "in-service vehicles in January 2023, the first metal-printed parts on the Army's armored fleets (S1, S2, S3).",
    method="""
1. Babcock's photo (S3, also in S4) shows two printed parts in gloved hands: each a stepped L-shaped block, its tall
   end about 0.6 of the length and its lower step about 0.46 of the height, with a part number marked on the face.
2. A gloved finger (about 22 mm) spans about 15 px, so about 1.45 mm/px: the part is about 47 x 34 mm.
3. The depth (18 mm) and the hole in the lower step are assumed. S1's photo shows only a Titan carrying its
   bridge, so no published view shows the part fitted or its depth.
""",
    section_suggestion="the whole part fits the T3 plate at full size lying on its side (47 x 34 mm footprint) if its 18 mm depth is sliced into two 9 mm builds, or at 0.6x whole",
    print_note="""
At about 47 x 18 x 34 mm the part is small: lying on its L-profile face it covers 47 x 34 mm of the T3 plate but
stands 18 mm tall, over the 11 mm build height, so print it at about 0.6x whole, or full size in two slices along its
depth. It would make a good full-size, like-for-like LPBF print in 316L once its depth and holes are known.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.02, angtol=0.15)
