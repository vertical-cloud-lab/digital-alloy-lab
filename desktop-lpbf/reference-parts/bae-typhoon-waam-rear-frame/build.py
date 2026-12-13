"""Eurofighter Typhoon rear (engine) frame, wire-arc additive manufactured Ti-6Al-4V (BAE Systems with Cranfield
University, WAAMMat; shown 2019). Reconstruction for issue 430: grade D, an envelope with the right topology, built
from the stated planar size. Coarse by design (> 1 m). Every number is a Dim with its source.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Laser-based additive manufacturing technologies for aerospace applications",
           "Advanced Engineering Materials", "2019", "https://doi.org/10.1002/adem.201900617", "copyrighted, cited only",
           "the catalog row (WAAM titanium Typhoon rear frame, 2019)"),
    Source("S2", "Cranfield unveils highest profile WAAM parts to date for BAE Systems and Thales Alenia Space",
           "3D Printing Industry", "2019",
           "https://3dprintingindustry.com/news/cranfield-unveils-highest-profile-waam-parts-to-date-for-bae-systems-and-thales-alenia-space-150215/",
           "copyrighted, cited only",
           "Ti-6Al-4V; 2.5 m x 1.5 m planar area; 200 layers of 7,000 tool-path points each; the frame supports the two "
           "EJ200 engines; fatigue 'equal to or better than current forgings'; no distortion, local shielding only; "
           "photo of the frame (via BAE Systems)"),
    Source("S3", "How do you produce aircraft parts more efficiently? (story)", "BAE Systems", "c. 2023",
           "https://www.baesystems.com/en-uk/story/ai-tactics0", "copyrighted, cited only",
           "WAAM development programme with Cranfield 'culminating in a Typhoon Rear Frame on display in Samlesbury' "
           "(search summary)"),
]
EST = "est.: plausible, no published value"
d = {
    "plan_w": Dim(2500.0, "S2 (stated): 2.5 m x 1.5 m planar area", "+-5 %"),
    "plan_h": Dim(1500.0, "S2 (stated)", "+-5 %"),
    "layers": Dim(200, "S2 (stated): 200 layers", "", unit="-"),
    "depth": Dim(150.0, "est.: 200 layers at about 0.75 mm each for Ti-6Al-4V WAAM walls; also a typical frame depth",
                 "+-50 %"),
    "engine_dia": Dim(737.0, "EJ200 maximum diameter, about 0.74 m (public engine data, est. reference)", "+-5 %",
                      note="sets the aperture size with clearance"),
    "aperture_dia": Dim(900.0, "est.: engine diameter plus about 80 mm radial clearance for the engine bay", "+-10 %"),
    "engine_pitch": Dim(1050.0, "est.: side-by-side engines with a keel between them", "+-15 %"),
    "web_t": Dim(8.0, "est.: machined frame web", "+-50 %"),
    "flange_t": Dim(8.0, "est.: WAAM wall, machined (Ti-6Al-4V WAAM walls are about 6 to 10 mm wide)", "+-50 %"),
    "corner_r": Dim(400.0, EST, "+-50 %"),
}
v = lambda k: float(d[k].value)

W, Hh, dep = v("plan_w"), v("plan_h"), v("depth")
wt, ft = v("web_t"), v("flange_t")
ra, pitch = v("aperture_dia") / 2, v("engine_pitch") / 2
# outline in the XZ plane (frame plane), depth along Y; the frame stands like it does in the fuselage
outer = cq.Workplane("XZ").rect(W, Hh).extrude(dep / 2, both=True).edges("|Y").fillet(v("corner_r"))
inner = cq.Workplane("XZ").rect(W - 2 * ft, Hh - 2 * ft).extrude(dep, both=True).edges("|Y").fillet(v("corner_r") - ft)
frame = outer.cut(inner)  # outer flange ring
web = cq.Workplane("XZ").rect(W - ft, Hh - ft).extrude(wt / 2, both=True).edges("|Y").fillet(v("corner_r") - ft / 2)
body = frame.union(web)
for sx in (-1, 1):
    ring = (cq.Workplane("XZ").center(sx * pitch, 0).circle(ra + ft).circle(ra).extrude(dep / 2, both=True))
    body = body.union(ring)
    body = body.cut(cq.Workplane("XZ").center(sx * pitch, 0).circle(ra).extrude(dep, both=True))
# central keel stiffener between the engines and two lightening cut-outs above and below it (est.)
keel = cq.Workplane("XZ").rect(ft, Hh - 2 * ft).extrude(dep / 2, both=True)
body = body.union(keel.cut(cq.Workplane("XZ").center(-pitch, 0).circle(ra).extrude(dep, both=True))
                  .cut(cq.Workplane("XZ").center(pitch, 0).circle(ra).extrude(dep, both=True)))
for sz in (-1, 1):
    for sx in (-1, 1):
        cut = (cq.Workplane("XZ").center(sx * (W / 2 - 260), sz * (Hh / 2 - 260)).circle(90).extrude(wt, both=True))
        body = body.cut(cut)

part = Part(
    slug="bae-typhoon-waam-rear-frame",
    name="Eurofighter Typhoon rear (engine) frame, WAAM Ti-6Al-4V (BAE Systems / Cranfield WAAMMat, 2019)",
    catalog_id="bae-typhoon-waam-rear-frame",
    material="Ti-6Al-4V",
    process="WAAM",
    grade="D",
    grade_reason="only the planar size (2.5 x 1.5 m), the alloy and the layer count are stated (S2); the "
                 "spectacle-frame layout around the two engines, the depth, web and flange sizes are estimates.",
    sources=S,
    dims=d,
    plausible=["the layout: a web with two engine apertures, an outer flange, aperture flanges and a keel stiffener",
               "depth 150 mm from 200 layers at about 0.75 mm (est.)", "corner lightening holes"],
    pins_down=["Ti-6Al-4V WAAM, 2.5 m x 1.5 m planar area, 200 layers (S2)",
               "the frame's job: it supports the two EJ200 engines (S2)"],
    still_guessed=["the frame's real outline, cut-outs, stiffeners and attachment lugs", "depth and wall thicknesses",
                   "whether the displayed part is a full frame or a frame segment"],
    min_wall=v("web_t"), min_hole=180.0,
    section_axis="x", section_at=0.0, view=(0.4, -1.0, 0.5),
    role="A large titanium frame in the Typhoon's rear fuselage that carries the two Eurojet EJ200 engines. BAE "
         "Systems and Cranfield University's WAAMMat programme built it by wire-arc additive manufacturing (200 "
         "layers over a 2.5 x 1.5 m planar area) as an alternative to large forgings with multi-year lead times; it was "
         "shown at the 2019 Additive Manufacturing in Space and Aerospace Conference and is displayed at Samlesbury "
         "(S2, S3). No installation on an aircraft is reported.",
    method="""
1. S2 states the planar area (2.5 m x 1.5 m), the alloy (Ti-6Al-4V), the layer count (200) and that the frame
   supports the two engines. Nothing else is published.
2. The model is a spectacle frame of that outline: a web with two 0.90 m engine apertures (EJ200 about 0.74 m plus
   clearance), an outer flange, aperture flanges and a keel stiffener, 150 mm deep (200 layers at about 0.75 mm).
3. Drawn coarse on purpose (a > 1 m part): no lugs, pads or pocketing.
""",
    section_suggestion="a full-size 11 mm-tall slice of a WAAM flange-and-web corner (about 100 x 40 mm) on the T3 "
                       "plate, as a wall-on-web coupon",
    print_note="""
The frame is 2.5 m across, about 25 times larger than FT-1's plates; a scaled print would make every wall sub-
resolution. Print instead a full-size coupon of the flange-to-web junction (8 mm wall on an 8 mm web, 11 mm tall) on
the T3 plate. WAAM surfaces are machined after deposition, so an LPBF coupon only stands in for the final machined
geometry.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.5, angtol=0.3)
