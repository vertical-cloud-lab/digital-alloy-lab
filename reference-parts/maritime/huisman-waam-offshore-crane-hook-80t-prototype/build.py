"""Huisman's first WAAM offshore crane hook: the prototype that passed its 80 t load test (announced January 2018; made
with RAMLAB). Grade D: no dimension is published. S1's photo shows the hook in its load-test rig: a two-horn (ramshorn)
hook printed as a flat profile, with a round shank. The outline is traced from that photo, and the scale comes from
taking the nut on the shank as M64. Earlier versions of this model drew a four-prong hook of 1 m span, which is the
consortium's hollow hook, a separate row (see the notes). Issue 574.
Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Huisman applies 3D printing technique to crane hook", "Offshore magazine", "2018-01-16",
           "https://offshore-mag.com/articles/2018/01/huisman-applies-3d-printing-technique-to-crane-hook.html", "copyrighted, cited only",
           "'the world's first 3D printed offshore crane hook', which 'has passed its 80-metric ton load test'; its photo "
           "('Huisman 3D printed offshore crane hook', 600 x 800 px) shows the hook upside down in a load-test rig, pulled by two "
           "round-bar slings through its horns, with the shank held by a yoke and a nut: a two-horn hook with a T-shaped body, "
           "printed as a flat profile (its front face shows contour-parallel weld beads). Every proportion is traced from this "
           "photo; the text's 'large four-prong hook, with a printed weight close to 1,000 kg' is a different hook, the consortium's "
           "hollow hook (cataloged separately)"),
    Source("S2", "Huisman installs first 3D printed crane hook on offshore vessel", "3D Printing Industry", "2019-05-09",
           "https://3dprintingindustry.com/news/huisman-installs-first-3d-printed-crane-hook-on-offshore-vessel-155154/", "copyrighted, cited only",
           "'a smaller 10 ton prototype version of its WAAM 3D printed hook, managing to take a load of 80 tons' (January 2018); "
           "photo of a hollow prong's cross-section from 'one of the prototype WAAM hooks' (not this one)"),
    Source("S3", "Huisman and RAMLAB initiate consortium to produce world's heaviest 3D printed steel crane hook", "JPT / SPE", "2018-06-10",
           "https://jpt.spe.org/huisman-and-ramlab-initiate-consortium-produce-worlds-heaviest-3d-printed-steel-crane-hook", "copyrighted, cited only",
           "'successfully load-tested a 3D-printed offshore crane hook with an SWL of 80 metric tons' (S2 says a 10 t hook took "
           "80 t); the rendering there is of the consortium's later hollow hook"),
    Source("S4", "Possible applications of additive manufacturing technologies in shipbuilding: a review (Ziolkowski and Dyl), Machines 8(4):84",
           "MDPI", "2020-11-27", "https://doi.org/10.3390/machines8040084", "CC BY 4.0",
           "section 4.1: a RAMLAB hook for Huisman with 'four arms with a span of 1 m' and a weight of 1 t, hollow inside: the "
           "four-prong consortium hook, not this one (used only to tell the two apart)"),
]
# Photo coordinates: u across the hook from its center line, w from the body's flat edge toward the horn tips (in the
# photo the hook hangs upside down, so w runs down the image; in service it runs up). Read on a 10 px grid at 4x zoom;
# both horns were read and agree within about 3 px.
d = {
    "px": Dim(2.0, "est.: mm per photo pixel, from the nut on the shank taken as M64 (95 mm across flats; it spans about "
                   "50 px seen across two faces), a common thread for hooks of this size", "+-30 %", unit="mm/px"),
    "span": Dim(426.0, "S1 photo: 213 px across the horns, times px", "+-30 %"),
    "tip_rise": Dim(246.0, "S1 photo: 123 px from the body's flat edge to the horn tips, times px", "+-30 %"),
    "saddle": Dim(114.0, "S1 photo: 57 px from the body's flat edge to the saddle (the inner contour's nearest point), times px", "+-30 %"),
    "mouth": Dim(84.0, "S1 photo: about 42 px from a horn's inner edge to the shank, times px (drawn, not set)", "+-30 %"),
    "shank_d": Dim(82.0, "S1 photo: 41 px, times px", "+-30 %"),
    "shank_top": Dim(464.0, "est.: the shank is visible to 179 px from the body's flat edge, where it enters the rig's yoke; it is "
                              "drawn to 232 px, where the washer and nut begin", "+-30 %"),
    "thread_d": Dim(64.0, "est.: M64, the nut assumed for the scale", "+-30 %"),
    "thread_top": Dim(556.0, "S1 photo: the nut's far face, 278 px from the body's flat edge, times px", "+-30 %"),
    "depth": Dim(90.0, "est.: thickness of the flat profile (the photo shows only its front face); a little more than the shank", "+-30 %"),
}
v = lambda k: float(d[k].value)
s = v("px")
P = lambda u, w: (u * s, w * s)
# Right half (u > 0): the outer contour from the end of the flat edge to the horn tip, then the inner contour from the
# tip through the saddle to the shank. The left half mirrors it.
R_OUT = [(52.0, 0.0), (82.25, 9.0), (97.25, 24.5), (104.75, 44.5), (106.5, 54.5), (103.5, 74.5), (97.25, 89.5),
         (87.25, 104.5), (78.5, 115.75), (71.0, 123.0)]
R_IN = [(71.0, 123.0), (66.5, 119.5), (64.25, 107.0), (62.75, 92.0), (60.25, 77.0), (56.0, 65.75), (48.5, 59.0),
        (39.75, 57.0), (32.25, 59.0), (26.75, 65.75), (22.75, 77.0), (21.0, 89.5)]
L_IN = [(-u, w) for (u, w) in reversed(R_IN)]
L_OUT = [(-u, w) for (u, w) in reversed(R_OUT)]
profile = (cq.Workplane("XZ").moveTo(*P(-52.0, 0.0)).lineTo(*P(52.0, 0.0))
           .spline([P(*q) for q in R_OUT[1:]], includeCurrent=True)
           .spline([P(*q) for q in R_IN[1:]], includeCurrent=True)
           .lineTo(*P(-21.0, 89.5))
           .spline([P(*q) for q in L_IN[1:]], includeCurrent=True)
           .spline([P(*q) for q in L_OUT[1:]], includeCurrent=True)
           .close())
body = profile.extrude(v("depth") / 2, both=True)
r1, r2 = v("shank_d") / 2, v("thread_d") / 2
z0 = 80.0 * s  # the round shank starts inside the flat profile
shank = (cq.Workplane("XZ").polyline([(0, z0), (r1, z0), (r1, v("shank_top")), (r2, v("shank_top")), (r2, v("thread_top")),
                                      (0, v("thread_top"))]).close().revolve(360, (0, 0, 0), (0, 1, 0)))
SHAPE = body.union(shank)

part = Part(
    slug="huisman-waam-offshore-crane-hook-80t-prototype", sources=S, dims=d,
    name="Huisman's first WAAM offshore crane hook: a two-horn prototype that passed an 80 t load test (2018)",
    catalog_id="huisman-waam-offshore-crane-hook-80t-prototype",
    material="HSLA steel",
    process="WAAM (wire-arc DED)",
    grade="D",
    grade_reason="the outline (two horns, T-shaped body, round shank) is traced from S1's photo of the hook in its load-test rig, "
                 "but no dimension is published and nothing in the photo has a known size; the scale comes from taking the nut "
                 "on the shank as M64.",
    plausible=["the overall size (about 0.43 m across the horns), from the assumed M64 nut", "the profile's 90 mm thickness, which the photo does not show",
               "the shank above the rig's yoke and its threaded end", "a flat, as-printed profile with square edges (the beads are not modeled)",
               "solid section (S2's hollow prong is from another prototype)"],
    pins_down=["the first WAAM offshore crane hook, which passed an 80 t load test and its quality checks (S1, January 2018; S3)",
               "two horns curling back toward a round shank on a T-shaped body, printed as a flat profile (S1 photo)",
               "every proportion: span, tip rise, saddle height, mouth and shank width (S1 photo)",
               "rating: a 10 t prototype (S2); S3 gives an SWL of 80 t"],
    still_guessed=["the absolute size", "the profile thickness", "the shank's length and thread", "the steel grade (S1: high grade tensile steel)"],
    min_wall=20.0, min_hole=None,
    section_axis="y", section_at=0.0, view=(0.8, -1.0, 0.6),
    role="Load-bearing hook for Huisman's offshore cranes; the first WAAM crane hook, made with RAMLAB and load tested to 80 t "
         "before the 36 t hook installed on OOS Serooskerke in 2019 (S1, S2).",
    method="The outline was read from S1's photo on a 10 px grid at 4x zoom and drawn as splines through 22 points per side "
           "(outer contour, horn tip, inner contour through the saddle), mirrored about the center line. The flat profile is "
           "extruded 90 mm, and a revolved round shank with a threaded end is joined on. Photo pixels become millimeters at "
           "2.0 mm/px, from the nut assumed to be M64.",
    section_suggestion="a slab through the saddle and one horn shows the horn's taper from about 90 mm to its tip",
    print_note="Full size is about 0.43 x 0.09 x 0.56 m. The flat profile prints well lying on its face: on FT-1 print the "
               "whole hook scaled to fit T3 as a shape demonstrator.",
    notes="S1 names the load-tested device 'the world's first 3D printed offshore crane hook' and shows it in the rig; in the "
          "same text Huisman says it also prints 'a large four-prong hook, with a printed weight close to 1,000 kg', which a "
          "2020 review gives as four arms spanning 1 m and 1 t (S4). It matches the consortium's hollow hook (SWL 325 t, over "
          "1 x 1 m, almost 1,000 kg), a separate row; earlier versions of this model merged the two and drew it. The rating differs between sources: 10 t (S2) or an SWL of 80 t (S3). The scale rests on the nut being M64, a size "
          "for a hook of about 10 t; if the SWL was 80 t, the hook is larger than drawn. The later 36 t hook "
          "is a separate row too.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.5, angtol=0.3)
