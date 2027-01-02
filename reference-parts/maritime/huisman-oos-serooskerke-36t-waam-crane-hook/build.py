"""Huisman 36 t SWL WAAM crane hook, the first class-certified printed crane hook installed on a vessel (OOS Serooskerke,
2019). Grade D: no dimension is published; the envelope is scaled from Lloyd's Register's statement that the later
170 x 130 cm, 1,700 kg hooks are almost nine times larger, and the proportions follow the S1 photo. Issue 574.
Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402,F401
from refpart import Dim, Part, Source, finish  # noqa: E402
from marine_shapes import crane_hook  # noqa: E402

S = [
    Source("S1", "Huisman installs first 3D printed crane hook on offshore vessel", "3D Printing Industry", "2019-05-09",
           "https://3dprintingindustry.com/news/huisman-installs-first-3d-printed-crane-hook-on-offshore-vessel-155154/",
           "copyrighted, cited only",
           "featured photo (via Huisman) of the 36 t hook as installed, a sling in its seat: proportions of seat, body and tip"),
    Source("S2", "Video: World's First Installed 3D-Printed Crane Hook", "The Maritime Executive", "2019-05-07",
           "https://maritime-executive.com/article/video-world-s-first-installed-3d-printed-crane-hook",
           "copyrighted, cited only", "36 t SWL, ABS certification, load test at more than double SWL, made in Huisman's Czech facility"),
    Source("S3", "Hooked on additive manufacturing", "Lloyd's Register", "2021-09-18",
           "https://www.lr.org/en/knowledge/press-room/press-listing/press-release/2021/hooked-on-additive-manufacturing/",
           "copyrighted, cited only",
           "the 350 t hooks are about 170 x 130 cm and 1,700 kg, 'almost nine times larger than the first Huisman 3D printed crane hook': the envelope here"),
]
# linear scale from the 350 t hook: mass ratio about 9 -> 9 ** (1/3) = 2.08
K = 9.0 ** (1.0 / 3.0)
d = {
    "swl": Dim(36.0, "S2 (stated: 36 tonne SWL)", "exact", unit="t"),
    "mass_target": Dim(round(1700.0 / 9.0), "S3: 1,700 kg / 9 (reading 'nine times larger' as mass)", "+-30 %", unit="kg"),
    "height": Dim(round(1700.0 / K), "S3: 1,700 mm / 9^(1/3) = 1,700 / 2.08 (same reading)", "+-20 %",
                  note="hook body plus the shank visible below the block"),
    "width": Dim(round(1300.0 / K), "S3: 1,300 mm / 2.08", "+-20 %"),
    "seat_d": Dim(270.0, "S1 photo: seat about 0.40 of the hook width; sets the width with h", "+-40 mm"),
    "h": Dim(195.0, "S1 photo: body section at the bottom of the seat about 0.75 of the seat; fitted to the width and the S3 mass", "+-40 mm"),
    "b": Dim(150.0, "est.: lateral thickness about 0.8 h, usual for forged single hooks (trapezoid-like section drawn as an ellipse)", "+-40 mm"),
    "tip_h": Dim(95.0, "S1 photo: the tip is about half the body section", "+-30 mm"),
    "shank_d": Dim(135.0, "est.: shank about 0.6 of the seat diameter, as on DIN 15401-type single hooks", "+-30 mm"),
    "shank_len": Dim(210.0, "est.: exposed shank to the block, set so the height matches S3's ratio", "+-80 mm"),
}
v = lambda k: float(d[k].value)
SHAPE = crane_hook(v("seat_d"), v("h"), v("b"), v("shank_d"), v("shank_len"), tip_h=v("tip_h"))

part = Part(
    slug="huisman-oos-serooskerke-36t-waam-crane-hook", sources=S, dims=d,
    name="Huisman 36 t SWL WAAM crane hook, first class-certified printed crane hook installed on a vessel (OOS Serooskerke)",
    catalog_id="huisman-oos-serooskerke-36t-waam-crane-hook",
    material="HSLA steel",
    process="WAAM (wire-arc DED), machined",
    grade="D",
    grade_reason="no dimension is published; the envelope comes from LR's 'almost nine times larger' remark about the "
                 "170 x 130 cm, 1,700 kg hooks (S3, read as a mass ratio), and the proportions from one photo (S1) without "
                 "a known scale.",
    plausible=["single (one-prong) hook with an elliptical body section on a smooth centerline",
               "plain round shank; the thread, nut and swivel in the block are not drawn"],
    pins_down=["36 t SWL, single hook, high-strength steel, WAAM in Huisman's Czech facility, ABS certified, 2019 (S1, S2)",
               "load tested at more than twice SWL (S2)",
               "seat about 0.4 of the hook width, tip about half the body section (S1 photo, proportions only)"],
    still_guessed=["absolute size (scaled from S3's ratio)", "section shape (trapezoid on a real hook)", "shank length and thread"],
    min_wall=100.0, min_hole=250.0,
    section_axis="x", section_at=v("shank_d") / 2 + 25.0, view=(0.15, -1.0, 0.25),
    role="Main hook of the crane on the semi-submersible crane vessel OOS Serooskerke (and sister OOS Walcheren); "
         "the first class-certified printed crane hook in service (ABS, 2019).",
    method="The `crane_hook()` generator in `_lib/marine_shapes.py` lofts elliptical sections along a spline centerline "
           "from the shank down the back, round the seat and up to the tip, and adds a round shank (kept as a compound of "
           "two overlapping solids, since OCC's fuse of the two fails). No dimension of this hook is published. Lloyd's "
           "Register calls the 2021 350 t hooks (about 170 x 130 cm, 1,700 kg) 'almost nine times larger' than this one "
           "(S3); read as a mass ratio, that gives about 190 kg and a linear scale of 9^(1/3) = 2.08, so about 82 x 63 cm. "
           "In the S1 photo (643 x 361 px) the hook is about 264 px wide; the seat spans roughly 105 px (0.40 of the width) "
           "and the tip about half of the body section. Seat, section and shank were set to those proportions and "
           "adjusted so the extents and mass match the scaled envelope. The half section is cut on the tip side (x = shank "
           "radius + 25 mm), through the bowl and tip, because a cut through the shank fails on the two-solid compound.",
    section_suggestion="a full-size slice of the tip (about 100 x 90 mm section) exceeds T3's 47 mm depth; print the whole hook at 0.05x (about 41 x 31 mm) on T3 or D40",
    notes="S1 calls it 'the 36,000 kg hook', but its own caption and S2 give 36 t as the safe working load, not the mass. "
          "The model's mass (see part.yaml) can be compared with the 190 kg implied by S3.",
    print_note="At full size this is a WAAM part (about 0.8 m, some 190 kg of steel). On FT-1 print the whole hook at about "
               "0.05x on T3 (lying flat, about 41 x 31 x 9 mm) as a shape demonstrator, or a full-size coupon cut from the "
               "body (11 mm slab through the section at the bottom of the seat) to test steel deposition properties.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.3, angtol=0.2)
