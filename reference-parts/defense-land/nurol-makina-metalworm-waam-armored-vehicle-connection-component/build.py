"""Connection component of a Nurol Makina 4x4 armored vehicle, built by wire arc DED (WAAM) in steel with MetalWorm,
machined, and field trialed on a vehicle for eight months (reported July 2025). Reconstruction for issue 575 from the
Nurol Makina / MetalWorm graphic published with the news (the as-built part on its substrate and the machined part),
sized to the stated 8.5 kg. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Nurol Makina and MetalWorm Validate WAAM for High-Performance Armored Vehicle Part",
           "3D Printing Industry", "2025-07-16",
           "https://3dprintingindustry.com/news/nurol-makina-and-metalworm-validate-waam-for-high-performance-armored-vehicle-part-241890/",
           "copyrighted, cited only",
           "'The component - approximately 8.5 kg - was manufactured using WAAM with steel wire feedstock and then "
           "machined to its final geometry using conventional subtractive techniques. It underwent both destructive "
           "and non-destructive testing and was installed on an armored vehicle for eight months of operational field "
           "trials. Post-test inspections showed no failures or damage'; results presented at the AMC Additive "
           "Manufacturing Conference Turkiye; carries the graphic S3 ('Image via MetalWorm')"),
    Source("S2", "MetalWorm, Nurol make armored vehicle component with WAAM", "3DPrint.com", "2025-07",
           "https://3dprint.com/319455/metalworm-nurol-make-armored-vehicle-component-with-waam/",
           "copyrighted, cited only",
           "the 8.5 kg mass, the steel filler, the destructive and non-destructive tests and the eight-month field "
           "trial on an armored vehicle; lists Nurol Makina's 4x4s (Ejder Yalcin, NMS, NMS Light). It also says the "
           "part 'was post-processed through lasers, not machining', which S1 and the machined part in S3 contradict; "
           "S1 is followed here"),
    Source("S3", "Nurol Makina / MetalWorm graphic 'Next-generation manufacturing in the defense industry: WAAM'",
           "Nurol Makina and MetalWorm (published with S1 and S2)", "2025-07",
           "https://3dprintingindustry.com/app/uploads/2025/07/Screenshot-2025-07-15-at-10.40.14.png",
           "copyrighted, cited only (not copied into the repo)",
           "two insets: the as-built WAAM part clamped on its substrate (an upright block with a rounded top at one "
           "end of a long, low deposit) and the machined part (a stepped base plate with small holes in its top face "
           "and, at one end, an upright ear with a rounded top, a large spot face and a central bore); an arrow runs "
           "from the part to a photo of a 4x4 labeled 'Ejder Yalcin'. About 120 px across the machined part, with no "
           "scale object"),
]
K = 0.722  # overall scale, set so the model in steel (7.85 g/cm3) weighs the stated 8.5 kg (S1, S2)
d = {
    "L": Dim(300.0 * K, "sized so the part in steel weighs the stated 8.5 kg (S1, S2); S3 has no scale object",
             "+-20 %", note="sets the scale; every other length is a ratio read from S3 times the same factor"),
    "W": Dim(130.0 * K, "S3 machined inset: the base and the ear are about 0.43 of the base length wide", "+-30 %"),
    "base_h": Dim(55.0 * K, "S3: the base's side face is about 0.42 of its width deep", "+-30 %"),
    "ear_t": Dim(60.0 * K, "S3: the ear is about 0.2 of the base length thick along it", "+-30 %"),
    "ear_hc": Dim(75.0 * K, "S3: the bore center sits about 0.58 of the width above the base's top face; the ear's "
                            "top is a half circle around the bore, as wide as the ear", "+-30 %"),
    "ledge_w": Dim(6.0 * K, "S3: a step runs along the base's long side face (est. width)", "+-50 %"),
    "ledge_h": Dim(18.0 * K, "S3: the step is about a third of the base depth below its top face", "+-40 %"),
    "bore_d": Dim(45.0 * K, "S3: the central bore is about 0.35 of the ear's width across", "+-30 %"),
    "cbore_d": Dim(60.0 * K, "S3: a stepped ring inside the spot face (read as a bushing counterbore)", "+-35 %"),
    "cbore_t": Dim(12.0 * K, "plausible counterbore depth (est.); S3 shows only the ring", "+-50 %"),
    "spot_d": Dim(110.0 * K, "S3: the machined spot face on the ear's outer face is about 0.85 of its width",
                  "+-25 %"),
    "spot_t": Dim(3.0 * K, "plausible spot-face depth (est.)", "+-60 %"),
    "hole_d": Dim(11.0, "S3: small holes in the base's top face (six assumed, M10 clearance, est.); S3 shows about "
                        "five at low resolution", "+-3 mm"),
    "fillet": Dim(10.0 * K, "plausible fillet where the ear meets the base (est.)", "+-50 %"),
}
v = lambda k: float(d[k].value)
L, W, Hb, T = v("L"), v("W"), v("base_h"), v("ear_t")
R = W / 2
zc = Hb + v("ear_hc")  # bore center height above the base's underside
lw, lh = v("ledge_w"), v("ledge_h")
# base: full width below the ledge, narrower above it (the step runs along both long sides)
lower = cq.Workplane("XY").box(L, W, Hb - lh, centered=(False, True, False))
upper = cq.Workplane("XY").box(L, W - 2 * lw, lh, centered=(False, True, False)).translate((0, 0, Hb - lh))
body = lower.union(upper)
# the ear at x = 0..T, full width down to the step: straight sides up to the bore center, then a half circle of
# radius W/2 (profile in YZ)
ear = (cq.Workplane("YZ").moveTo(-W / 2, Hb - lh).lineTo(W / 2, Hb - lh).lineTo(W / 2, zc)
       .threePointArc((0, zc + R), (-W / 2, zc)).close().extrude(T))
body = body.union(ear)
try:  # fillet the ear's inner face into the base's top face; keep the sharp corner if the fillet fails
    _f = body.edges(cq.selectors.BoxSelector((T - 0.5, -W, Hb - 0.5), (T + 0.5, W, Hb + 0.5))).fillet(v("fillet"))
    if _f.val().isValid():
        body = _f
except Exception:
    pass
# bore along x through the ear, with a bushing counterbore and a spot face on the outer face (x = 0)
body = body.cut(cq.Workplane("YZ").center(0, zc).circle(v("bore_d") / 2).extrude(T + 2).translate((-1, 0, 0)))
body = body.cut(cq.Workplane("YZ").center(0, zc).circle(v("cbore_d") / 2).extrude(v("cbore_t") + 1)
                .translate((-1, 0, 0)))
body = body.cut(cq.Workplane("YZ").center(0, zc).circle(v("spot_d") / 2).extrude(v("spot_t") + 1)
                .translate((-1, 0, 0)))
# six bolt holes through the base, clear of the ear
for x in (T + 0.30 * (L - T), T + 0.62 * (L - T), L - 0.10 * (L - T)):
    for y in (-(W / 2 - lw - 0.16 * W), W / 2 - lw - 0.16 * W):
        body = body.cut(cq.Workplane("XY").center(x, y).circle(v("hole_d") / 2).extrude(Hb + 2).translate((0, 0, -1)))

part = Part(
    slug="nurol-makina-metalworm-waam-armored-vehicle-connection-component",
    name="Connection component of a Nurol Makina 4x4 armored vehicle, WAAM printed in steel with MetalWorm and machined",
    catalog_id="nurol-makina-metalworm-waam-armored-vehicle-connection-component", material="HSLA steel",
    process="Wire arc DED (WAAM, robotic cell) with steel wire, then machined",
    grade="D",
    grade_reason="the layout is read from the small insets of the Nurol Makina / MetalWorm graphic (S3: the as-built "
                 "and the machined part, about 120 px across, no scale object) and no dimension is published, so the "
                 "size is set by the stated 8.5 kg (+-20 %) and every proportion is a reading of S3 (+-30 %). The "
                 "steel grade is not published: a WAAM structural steel (HSLA) is assumed.",
    sources=S, dims=d,
    plausible=["the exact proportions (S3's insets are small and oblique)",
               "the counterbore and spot-face depths, and the number and size of the bolt holes",
               "the step along the base's sides (S3 shows one or two horizontal steps on the side face)",
               "the ear's underside and the base's far end, which S3 does not show"],
    pins_down=["the topology: a stepped base plate with bolt holes in its top face and, at one end, an upright ear "
               "with a rounded top and a spot-faced bore (S3)", "about 8.5 kg, WAAM in steel, machined (S1, S2)",
               "destructive and non-destructive tests, then eight months on an armored vehicle with no failures (S1)"],
    still_guessed=["absolute size (from the mass)", "the steel grade",
                   "the part's function and where it sits on the vehicle (S3's arrow points to an Ejder Yalcin)"],
    min_wall=(W - v("cbore_d")) / 2, min_hole=v("hole_d"), section_axis="y", view=(-1.2, -1.4, 0.9),
    role="A load-carrying connection component of a Nurol Makina 4x4 armored vehicle; S1 calls it a key armored "
         "vehicle component, and the graphic published with it (S3) points the part to an Ejder Yalcin. Its "
         "function is not published. The shape, a bolted base with an upright, bored ear, reads as a pin-joint "
         "mount (for a hinge, a link or a towing point; est.).",
    method="""
1. S3's machined inset shows the part from one end: a base plate with a step along its side face and small holes in
   its top face, and at one end an upright ear as wide as the base, with a rounded top, a machined spot face, a
   stepped ring and a central bore whose axis runs along the base. The as-built inset shows the same layout as
   deposited: the upright block with its rounded top at one end of a long, low deposit, clamped on a substrate.
2. Ratios read from S3 (to the base length): width 0.43, base depth 0.18, ear thickness 0.2, bore center 0.25 above
   the base's top face, bore 0.35 and spot face 0.85 of the width.
3. With no scale object, the base length (about 217 mm) is set so the part in steel weighs the stated 8.5 kg.
4. Six bolt holes (M10 clearance) go through the base, clear of the ear; S3 shows about five small holes.
""",
    section_suggestion="the ear: an 11 mm slab cut parallel to its outer face, through the spot face and the bore",
    print_note="""
At about 217 x 94 x 141 mm and 8.5 kg the part is far beyond FT-1 whole. A full-size 11 mm slab of the ear, cut
parallel to its outer face (the bore with its counterbore, the rounded top, about 47 mm wide when trimmed to T3), fits
T3. The real part is WAAM steel; LPBF 316L or 17-4PH is a stand-in.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.2)
