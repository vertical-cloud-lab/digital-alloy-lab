"""CV90 final-gear hub (about 25 kg), printed by wire arc additive manufacturing in BAE Systems Hagglunds' Microfactory
and machined; one runs on a Swedish Army CV90 beside a conventionally made hub for comparison (EDR, May 2026).
Reconstruction for issue 575 from EDR's photo of a sectioned printed hub (a cut-away display piece), with the scale
set by the stated 25 kg and checked against the flange's tapped holes. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "BAE Systems Hagglunds Microfactory: a new way to fully support customers on the battlefield",
           "EDR Magazine", "2026-05-04",
           "https://www.edrmagazine.eu/bae-systems-hagglunds-microfactory-a-new-way-to-fully-support-customers-on-the-battlefield",
           "copyrighted, cited only (photos kept out of the repo)",
           "the hub ('the hub to the final gear of a CV90, an around 25 kg piece that was printed and post-produced "
           "and is now running on a Swedish Army vehicle', beside a conventionally made one); the process (Wire Arc "
           "Additive Manufacturing on a six-axis robot with a two-axis turntable, then a five-axis machine brings the "
           "piece to tolerance; 2.5-5 kg/h; items about 1 m and 300 kg); and the photo placed with that paragraph "
           "(BSH_AM_04): a printed hub cut in half, from which the proportions are read"),
    Source("S2", "Additive Manufacturing: The future of spare parts", "BAE Systems", "2024-11-06",
           "https://www.baesystems.com/en/story/additive-manufacturing-the-future-of-spare-parts",
           "copyrighted, cited only", "the BAE/Saab Microfactory programme and its lead-time aim (about 30 to 4 weeks)"),
]
# S1 photo BSH_AM_04 (800 x 534 px): the cut plane faces the camera, which looks down at about 27 deg (the flange's
# top face reads as an ellipse with a 0.46 axis ratio), so vertical lengths on the cut face are scaled by 1/cos(27).
# All lengths below are ratios of the flange diameter (634 px), then scaled by the mass.
d = {
    "flange_d": Dim(320.0, "set so the finished solid weighs the stated 'around 25 kg' in steel (3180 cm3); M12 "
                           "tapped holes, which read 0.041 of the flange diameter, give 290-340 mm and agree",
                    "+-10 %", note="sets the scale; every other length is a ratio read from S1's photo"),
    "flange_t": Dim(0.088 * 320, "S1 photo, flange 0.088 of its diameter thick (foreshortening corrected)", "+-20 %"),
    "wall_top_r": Dim(0.437 * 320, "S1, the outer wall meets the flange underside at 0.437 of the flange diameter "
                                   "from the axis", "+-8 %"),
    "bottom_od": Dim(0.458 * 320, "S1, the hub's bottom is 0.46 of the flange diameter across", "+-10 %"),
    "height": Dim(0.42 * 320, "S1, flange top to bottom 0.42 of the flange diameter (foreshortening corrected)",
                  "+-12 %"),
    "steps": Dim(5, "S1, the outer wall's section is a staircase of about five steps (left near-net, est.)", "+-2",
                 unit="count"),
    "recess_r": Dim(0.36 * 320, "S1, the flange's machined top ring ends at a shoulder about 0.36 of the diameter "
                                "from the axis", "+-10 %"),
    "groove_or": Dim(0.326 * 320, "S1, the annular groove between wall and sleeve: outer radius", "+-10 %"),
    "groove_ir": Dim(0.237 * 320, "S1, groove inner radius (the sleeve's outside)", "+-10 %"),
    "groove_depth": Dim(0.186 * 320, "S1, the groove bottom sits 0.19 of the diameter below the flange top", "+-15 %"),
    "sleeve_top": Dim(0.11 * 320, "S1, the splined sleeve's top lip sits 0.11 of the diameter below the flange top",
                      "+-20 %"),
    "bore_r": Dim(0.173 * 320, "S1, bore radius (spline roots) 0.173 of the flange diameter", "+-10 %"),
    "spline_n": Dim(48, "S1, about 24-26 internal spline teeth across the visible half", "+-6", unit="count"),
    "spline_h": Dim(4.0, "est.: tooth height for a spline of this pitch", "+-1.5 mm"),
    "spline_len": Dim(0.19 * 320, "S1, the splined band is about 0.19 of the diameter long", "+-20 %"),
    "lip_r": Dim(0.15 * 320, "S1, a lip at the bottom of the bore, slightly inside the spline roots", "+-15 %"),
    "bolt_n": Dim(18, "S1, nine tapped holes across the visible half of the flange", "+-2", unit="count"),
    "bolt_pcd": Dim(0.89 * 320, "S1, holes on a circle 0.89 of the flange diameter", "+-5 %"),
    "tap_drill": Dim(10.2, "M12 tapping drill (the holes read 13 mm across at their chamfers)", "+-2 mm"),
}
v = lambda k: float(d[k].value)
Df = v("flange_d")
R, ft, rw, rb, Hh = Df / 2, v("flange_t"), v("wall_top_r"), v("bottom_od") / 2, v("height")
n = int(v("steps"))
rr, rgo, rgi, gd, st = v("recess_r"), v("groove_or"), v("groove_ir"), v("groove_depth"), v("sleeve_top")
rbore, rlip = v("bore_r"), v("lip_r")

# half-section in (r, z), z = 0 at the flange top, the hub hanging below; revolved about z
pts = [(R, 0.0), (rr, 0.0), (rr, -0.035 * Df), (rgo, -0.035 * Df), (rgo, -gd), (rgi, -gd), (rgi, -st),
       (rbore, -st), (rbore, -0.38 * Df), (rlip, -0.38 * Df), (rlip, -Hh), (rb, -Hh)]
r, z = rb, -Hh
dr, dz = (rw - rb) / n, (Hh - ft) / n
for _ in range(n):  # stepped outer wall up to the flange underside
    z += dz
    pts.append((r, z))
    r += dr
    pts.append((r, z))
pts.append((R, -ft))
body = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
# internal spline teeth, standing in from the bore
zs0 = -st - 0.04 * Df - v("spline_len")
teeth = (cq.Workplane("XY").workplane(offset=zs0).polarArray(rbore - v("spline_h") / 2 + 0.3, 0, 360, int(v("spline_n")))
         .rect(v("spline_h") + 0.6, 3.4).extrude(v("spline_len")))
body = body.union(teeth)
holes = (cq.Workplane("XY").workplane(offset=1.0).polarArray(v("bolt_pcd") / 2, 0, 360, int(v("bolt_n")))
         .circle(v("tap_drill") / 2).extrude(-(ft - 4 + 1.0)))
body = body.cut(holes)

part = Part(
    slug="bae-hagglunds-cv90-final-gear-hub-am",
    name="CV90 final-gear hub, wire arc additive manufactured and machined in BAE Systems Hagglunds' Microfactory",
    catalog_id="bae-hagglunds-cv90-final-gear-hub-am", material="HSLA steel",
    process="Wire arc DED (WAAM, six-axis robot and two-axis turntable), then five-axis machining",
    grade="C",
    grade_reason="proportions read from S1's photo of a printed hub cut in half (a display piece: flanged cup with a "
                 "stepped outer wall, an annular groove and a splined sleeve), with the scale set by the stated "
                 "'around 25 kg' and checked against the flange's tapped holes, which read as M12 at that scale. The "
                 "photo's caption does not name the part; it is the one placed with the hub paragraph. The steel is "
                 "not published; a high-strength low-alloy WAAM steel is assumed for the mass.",
    sources=S, dims=d,
    plausible=["the stepped outer wall as an exact staircase (S1's cut face shows about five steps)",
               "spline tooth form and length; flat-bottomed tapped holes", "an axisymmetric hub (the photo shows one "
               "half)"],
    pins_down=["the hub's topology: a bolted flange ring (about 18 tapped holes), a conical stepped wall, an annular "
               "groove and an internally splined sleeve (S1 photo)", "about 25 kg, WAAM-printed and machined on the "
               "Microfactory's machines, in service on one Swedish Army CV90 in a side-by-side trial (S1)"],
    still_guessed=["absolute size (from the mass and the thread size)", "the steel", "how the hub sits in the final "
                   "drive (spline to the final gear's shaft, flange to the sprocket or carrier, est.)"],
    min_wall=3.4, min_hole=v("tap_drill"),  # min wall: a spline tooth
    section_axis="y", view=(1.0, -1.3, 0.9),
    role="Hub of the final gear in the CV90's final drive, between the reduction gearing and the track sprocket (its "
         "internal spline takes a shaft, its bolted flange the mating part). BAE Systems Hagglunds printed one by "
         "wire arc DED in its Microfactory, the containerized print-and-machine cell built with Saab for making "
         "certified spares near the front; it runs on a Swedish Army CV90 beside a conventional hub (S1).",
    method="""
1. S1's photo BSH_AM_04, placed with the hub paragraph, shows a printed and machined hub cut in half. Ratios of the
   flange diameter are read off the cut face (the camera looks down about 27 deg, read from the flange's ellipse):
   flange 0.088 thick, wall meeting the flange at 0.437 radius, bottom 0.46 across, height 0.42, groove radii 0.326
   and 0.237 down to 0.19, sleeve top at 0.11, bore 0.173 radius with about 48 spline teeth.
2. The profile is revolved, and the scale is set so the solid weighs the stated 25 kg in steel: a 320 mm flange.
   The 18 flange holes then read as M12 tapped holes, which agrees.
""",
    section_suggestion="a 47 mm wide, 11 mm thick radial slice of the wall, groove and splined sleeve, full size on T3",
    print_note="""
At about 320 x 320 x 134 mm the hub is far beyond FT-1's beds (about 0.15x whole on the T3 plate). The useful
full-size piece is a radial slice of the cut face, 11 mm thick, about 108 x 47 mm: the flange, the stepped wall,
the groove and a few spline teeth, which is what S1's sectioned display piece shows. The real hub is WAAM steel,
machined; an LPBF slice tests the geometry, not the bead structure.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.08, angtol=0.2)
