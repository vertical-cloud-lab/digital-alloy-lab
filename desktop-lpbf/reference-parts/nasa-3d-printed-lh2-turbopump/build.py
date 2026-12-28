"""NASA MSFC additively manufactured liquid hydrogen turbopump (fuel pump for the Additive Manufacturing Demonstrator
Engine, 35,000 lbf upper-stage class), SLM parts from four suppliers, 15 LH2 tests above 90,000 rpm in 2015.
Reconstruction for issue 430: an envelope (grade D) of the housing stack scaled from a NASA test-stand photo, with
a plausible rotor (inducer, shrouded impeller, shaft, turbine disk). Every number is a Dim with its source; run
with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
PX = 4.5 * IN / 311  # mm per px in the full-resolution S3 photo, from the 4.5 in inlet line (311 px), +-25 %
S = [
    Source("S1", "Successful NASA Rocket Fuel Pump Tests Pave Way for 3-D Printed Demonstrator Engine", "NASA MSFC",
           "2015-08-26",
           "https://www.nasa.gov/technology/manufacturing-materials-3-d-printing/successful-nasa-rocket-fuel-pump-tests-pave-way-for-3-d-printed-demonstrator-engine/",
           "US-gov public domain", "90,000 rpm, more than 2,000 hp, 1,200 gal/min LH2, 15 tests, 45 % fewer parts, "
           "selective laser melting at four suppliers"),
    Source("S2", "3-D Printed Turbopump, Heart of An Engine (infographic, pump-infographic3.jpg)", "NASA MSFC", "2015",
           "https://www.nasa.gov/wp-content/uploads/2015/08/pump-infographic3.jpg", "US-gov public domain (committed, "
           "downsized)", "CAD render of the housing stack: axial inlet with flange, bolted drum sections, square turbine "
           "manifold flange; maximum 95,000 rpm"),
    Source("S3", "Engineers prepare a 3-D printed turbopump for a test (photo 06192015-027)", "NASA MSFC (David Olive)",
           "2015-06-19", "https://www.nasa.gov/wp-content/uploads/2015/09/06192015-027.jpg",
           "US-gov public domain (committed, cropped and downsized)",
           "the pump on the stand: drum, end flanges, two bolt rows, a small down pipe and the large line at one end; "
           "all sizes scaled from that line, taken as 4.5 in"),
    Source("S4", "Application of Additively Manufactured Components in Rocket Engine Turbopumps (JANNAF abstract)",
           "NASA MSFC (Calvert, Hanks, Schmauch, Delessio)", "2015-06", "https://ntrs.nasa.gov/citations/20150016257",
           "US-gov public domain", "90,000 rpm LH2 turbopump with 90 % of its parts additively made"),
    Source("S5", "Testing of Selective Laser Melting Turbomachinery Applicable to Exploration Upper Stage", "NASA MSFC",
           "2015", "https://ntrs.nasa.gov/citations/20160008006", "US-gov public domain",
           "an SLM Ti-6Al-4V hydrogen-pump impeller sized for upper-stage needs, spin-tested to 147,600 rpm without failing"),
]
d = {
    "inlet_line_od": Dim(4.5 * IN, "est.: the large line at the pump's end in S3 read as 4.5 in; 1,200 gal/min (S1) "
                                   "at about 10 m/s needs about a 100 mm bore", "+-25 %",
                         note="sets the S3 photo scale (0.367 mm/px)"),
    "drum_od": Dim(591 * PX, "S3, foil-wrapped drum 591 px tall", "+-25 %"),
    "stack_len": Dim(773 * PX, "S3, end flange to end flange 773 px", "+-25 %"),
    "end_flange_od": Dim(0.85 * 591 * PX, "S3, the near end flange about 0.85 x the drum", "+-25 %"),
    "discharge_od": Dim(0.5 * 4.5 * IN, "S3, the small down pipe about half the large line", "+-30 %"),
    "inlet_bore": Dim(100.0, "est.: 1,200 gal/min (S1) at about 10 m/s", "+-15 mm"),
    "impeller_tip": Dim(110.0, "est.: 90,000 rpm (S1) at a 520 m/s tip speed typical of titanium LH2 impellers",
                        "+-20 mm"),
    "turbine_dia": Dim(150.0, "plausible, not published", "unknown"),
    "flange_bolts": Dim(16, "S3, about 8 bolts visible per half ring", "+-4", unit="count"),
    "bolt_hole": Dim(3 / 8 * IN + 0.8, "S3, bolt heads about 14 mm across (3/8 in bolts, est.)", "+-2 mm"),
    "blade_thk": Dim(1.5, "plausible impeller/inducer blade, not published", "unknown"),
}
R = d["drum_od"].value / 2
L = d["stack_len"].value
FE = d["end_flange_od"].value
RB = d["inlet_bore"].value / 2
TIP = d["impeller_tip"].value
TD = d["turbine_dia"].value
NB, BH = int(d["flange_bolts"].value), d["bolt_hole"].value
BT = d["blade_thk"].value

# x stations along the axis (fractions of the stack length, read off S2/S3; plausible split)
x_in, x_pump, x_brg, x_turb, x_exh = 0.0, 0.10 * L, 0.42 * L, 0.62 * L, 0.90 * L


def ring(x0, x1, ro, ri=0.0):
    w = cq.Workplane("YZ").workplane(offset=x0).circle(ro)
    if ri > 0:
        w = w.circle(ri)
    return w.extrude(x1 - x0)


# ---- housing stack (outer shapes), then the internal cavities
H = ring(x_in, x_pump, FE / 2)                      # pump inlet flange and neck
H = H.union(ring(x_pump, x_brg, R))                 # pump housing (inducer, impeller, volute)
H = H.union(ring(x_brg, x_turb, 0.80 * R))          # bearing and seal housing
H = H.union(ring(x_turb, x_exh, R))                 # turbine housing
H = H.union(ring(x_exh, L, FE / 2))                 # turbine exhaust flange
for xf in (x_brg, x_turb):                          # bolted joints: flange rings proud of the drum
    H = H.union(ring(xf - 9, xf + 9, R + 12))
H = H.union(cq.Workplane("XY").workplane(offset=-R - 25).center(0.5 * (x_pump + x_brg), -0.45 * R)
            .circle(d["discharge_od"].value / 2).extrude(R))               # tangential pump discharge (down)
H = H.union(cq.Workplane("XY").workplane(offset=0.5 * R).center(0.5 * (x_turb + x_exh), 0)
            .rect(0.55 * R * 2, 0.55 * R * 2).extrude(0.6 * R))           # square turbine inlet manifold flange (S2)
# cavities
H = H.cut(ring(x_in - 1, x_pump + 20, RB))                                  # inlet bore and inducer housing
H = H.cut(ring(x_pump + 20, x_brg - 15, TIP / 2 + 6))                       # impeller cavity
H = H.cut(cq.Workplane("XY").workplane(offset=-R - 26).center(0.5 * (x_pump + x_brg), -0.45 * R)
          .circle(d["discharge_od"].value / 2 - 5).extrude(R - 0.2 * R))    # discharge passage
H = H.cut(ring(x_brg - 16, x_turb + 1, 22.0))                               # shaft bore
H = H.cut(ring(x_turb, x_exh + 1, TD / 2 + 6))                              # turbine cavity
H = H.cut(ring(x_exh, L + 1, 0.40 * R))                                     # exhaust bore
H = H.cut(cq.Workplane("XY").workplane(offset=0.2 * R).center(0.5 * (x_turb + x_exh), 0)
          .circle(0.28 * R).extrude(R))                                     # turbine inlet passage
bc = R + 4
for xf in (x_brg, x_turb):
    H = H.cut(cq.Workplane("YZ").workplane(offset=xf - 10).polarArray(bc, 11.25, 360, NB).circle(BH / 2).extrude(20))

# ---- rotor (plausible): shaft, inducer, shrouded impeller, turbine disk with a blade ring
rot = ring(x_pump - 5, x_exh - 10, 15.0)                                    # shaft
rot = rot.union(ring(x_pump - 5, x_pump + 18, 18.0))                        # inducer hub
for k in range(3):                                                           # inducer blades (straight, swept)
    b = (cq.Workplane("XY").box(22, BT * 2, RB - 20, centered=(True, True, False)).translate((x_pump + 6, 0, 16))
         .rotate((x_pump + 6, 0, 0), (x_pump + 6, 0, 1), 25).rotate((0, 0, 0), (1, 0, 0), k * 120))
    rot = rot.union(b)
hub = (cq.Workplane("XY").polyline([(x_pump + 22, 15), (x_pump + 22, 30), (x_brg - 40, TIP / 2),
                                    (x_brg - 34, TIP / 2), (x_brg - 28, 15)]).close()
       .revolve(360, (0, 0, 0), (1, 0, 0)))
rot = rot.union(hub)
shroud = (cq.Workplane("XY").polyline([(x_pump + 22, 36), (x_pump + 22, 40), (x_brg - 50, TIP / 2),
                                       (x_brg - 54, TIP / 2), (x_pump + 26, 36)]).close()
          .revolve(360, (0, 0, 0), (1, 0, 0)))
for k in range(8):                                                           # impeller blades between hub and shroud
    b = (cq.Workplane("XY").box(36, TIP / 2 - 26, BT, centered=(True, False, True))
         .translate((x_brg - 52, 26, 0)).rotate((0, 0, 0), (1, 0, 0), k * 45 + 90))
    rot = rot.union(b.intersect(ring(x_pump + 22, x_brg - 30, TIP / 2)))
rot = rot.union(shroud)
rot = rot.union(ring(x_turb + 12, x_turb + 24, TD / 2 - 14))                 # turbine disk
for k in range(24):                                                          # turbine blade ring (representative)
    b = (cq.Workplane("XY").box(10, BT * 1.6, 14, centered=(True, True, False)).translate((x_turb + 18, 0, TD / 2 - 15))
         .rotate((x_turb + 18, 0, TD / 2 - 8), (x_turb + 18, 0, TD / 2 - 8 + 1), 30)
         .rotate((0, 0, 0), (1, 0, 0), k * 15))
    rot = rot.union(b)

assy = cq.Workplane("XY").add(cq.Compound.makeCompound([H.val(), rot.val()]))

part = Part(
    slug="nasa-3d-printed-lh2-turbopump",
    name="NASA MSFC 3-D printed liquid hydrogen turbopump (AMDE fuel pump, 2015)",
    catalog_id="nasa-3d-printed-lh2-turbopump",
    material="IN718",
    process="LPBF (selective laser melting at four suppliers)",
    grade="D",
    grade_reason="envelope and topology only: the housing stack's proportions come from a NASA test-stand photo (S3) "
                 "and render (S2), scaled from an assumed 4.5 in inlet line (+-25 %); the rotor is plausible.",
    sources=S,
    dims=d,
    plausible=["the split of the stack into pump, bearing and turbine sections and their diameters",
               "the rotor: inducer with three straight blades, an 8-blade shrouded impeller of 110 mm tip, a "
               "150 mm turbine disk with 24 blades (no published geometry)",
               "the square turbine-manifold flange and the down-pointing discharge (S2 and S3 show them, positions "
               "simplified)", "IN718 for the housings (S1 names SLM, not the alloys)"],
    pins_down=["operating point: above 90,000 rpm (95,000 maximum in S2), more than 2,000 hp, 1,200 gal/min of "
               "LH2 (S1, S2)", "topology: a single-shaft pump with an axial inlet, a radial discharge, a bolted "
               "bearing section and a turbine with a radial manifold (S2, S3)",
               "size class: a drum about 220 mm across and about 285 mm long between end flanges (S3, +-25 %)"],
    still_guessed=["absolute scale (hinges on the inlet line being 4.5 in)", "all internal geometry",
                   "which printed parts are in which alloy (S5's development impeller was Ti-6Al-4V)"],
    min_wall=BT,
    min_hole=6.0,
    section_axis="y",
    view=(0.9, -1.0, 0.6),
    role="Fuel (LH2) turbopump designed at NASA Marshall for the Additive Manufacturing Demonstrator Engine, a "
         "35,000 lbf-class LOX/LH2 upper-stage demonstrator: a turbine of more than 2,000 hp drives the pump at "
         "above 90,000 rpm to deliver 1,200 gal/min of liquid hydrogen. About 90 % of its parts were printed (S4), "
         "with 45 % fewer parts than a conventional pump; 15 LH2 tests at MSFC in 2015 (S1).",
    method="""
1. The operating point (90,000-95,000 rpm, 2,000 hp, 1,200 gal/min) is stated (S1, S2); no dimension is published.
2. S3 (NASA photo on the test stand) gives the proportions: drum 591 px across, 773 px between end flanges, the
   near end flange 0.85 x the drum, the small down pipe half the large line. Taking the large line as 4.5 in
   (1,200 gal/min at about 10 m/s needs a bore near 100 mm) gives 0.367 mm/px, so a 217 mm drum, 284 mm long
   (+-25 %).
3. S2's render shows the order of features along the shaft (axial inlet flange, pump drum, bolted joint, square
   turbine-manifold flange); the station split is a plausible reading.
4. The rotor is drawn to show the topology only: the impeller tip (110 mm) is an estimate from a 520 m/s tip
   speed at 90,000 rpm.
""",
    section_suggestion="the shrouded impeller alone (110 mm tip) at 0.33x on the D40 plate, or a full-size 11 mm slice of an impeller passage sector on the T3 plate",
    print_note="""
The housing stack is about 285 x 250 x 290 mm (with bosses), far beyond FT-1's beds. The useful prints are the
rotating parts: the shrouded impeller (110 mm tip) at about 0.33x on the D40 plate (blades then 0.5 mm, near
FT-1's limit), or a full-size 11 mm-tall sector of the impeller's hub, blade and shroud on the T3 plate to test
closed-passage powder removal. All internal geometry here is plausible, not NASA's.
""",
    images=[("ref-nasa-msfc-06192015-027-crop.jpg", "S3", "NASA photo, public domain",
             "the printed turbopump on the MSFC test stand (cropped from photo 06192015-027)"),
            ("ref-nasa-msfc-pump-infographic.jpg", "S2", "NASA infographic, public domain",
             "NASA MSFC infographic with a CAD render of the turbopump and its operating numbers")],
)

if __name__ == "__main__":
    finish(part, assy, HERE, tol=0.08, angtol=0.3)
