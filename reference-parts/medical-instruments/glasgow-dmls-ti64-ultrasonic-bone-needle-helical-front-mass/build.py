"""DMLS Ti-6Al-4V front mass with helical slots and an integral bone-penetrating needle, for a longitudinal-torsional
ultrasonic surgical device (Cleary, Li and Lucas 2021, J Acoust Soc Am, University of Glasgow). The front mass of a
bolted Langevin transducer: a round flange against two 20 mm piezo rings, a conical taper with helical slots that turn
the stack's axial motion into combined longitudinal-torsional vibration, and a slender needle with a four-point,
Franseen-style tip, printed as one part. Reconstruction for digital-alloy-lab issue 580 (medical instruments).
Stated: the front mass's length (91 mm), the 20 mm rings, the M5 bolt and the build. The flange, taper and needle
sizes are scaled from the paper's Fig. 3 photo with the 20 mm rings as the known size: grade C.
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
    Source("S1", "Incorporating direct metal laser sintered complex shaped Ti-6Al-4V components in ultrasonic surgical "
           "devices", "J Acoust Soc Am 150(3):2163-2173 (Cleary R, Li X, Lucas M), DOI 10.1121/10.0006379", "2021-09",
           "https://eprints.gla.ac.uk/245439/2/245439.pdf", "CC BY 4.0",
           "Fig. 3 photo of MA and DMLS needles; text gives mass lengths, piezo ring sizes, bolt, layer thickness; "
           "Tables II-III frequencies, gain, Q. Text: two 20 mm, 4 mm thick PZT-26 rings; front and back masses 91 "
           "and 12 mm long; a conical taper with helical slots; the tapered front mass and the needle are one part; "
           "a symmetrical four-point tip inspired by a Franseen needle; tuned to the L-T2 mode at a nominal 45 kHz; "
           "DMLS on an EOS M280 (Protolabs, UK), axial build direction, 60 um layers; M5 pre-stress bolt hole "
           "machined in the front mass"),
]
d = {
    "front_len": Dim(91.0, "S1 (stated): front mass 91 mm long, needle included", "+-0.5 mm"),
    "ring_od": Dim(20.0, "S1 (stated): two 20 mm diameter PZT-26 rings; the flange matches them", "exact"),
    "flange_len": Dim(8.0, "S1 fig. 3 (scaled from the 20 mm rings): round flange before the taper", "+-2 mm"),
    "taper_len": Dim(22.0, "S1 fig. 3 (scaled): conical taper with the helical slots", "+-4 mm"),
    "taper_end": Dim(5.0, "S1 fig. 3 (scaled): diameter at the taper's small end", "+-1.5 mm"),
    "neck_len": Dim(2.0, "est.: short cone from the taper's end down to the needle", "+-1 mm"),
    "needle_dia": Dim(3.0, "S1 fig. 3 (scaled): needle diameter (the photo is small and the two needles look "
                           "different widths)", "+-1 mm"),
    "n_slots": Dim(4, "est.: four helical slots (S1 fig. 3 shows two or three on the near side)", "+-1", unit="-"),
    "slot_r": Dim(0.9, "est.: round-bottomed helical slot, 0.9 mm radius, centered 0.4 mm below the surface (about "
                       "1.6 mm wide and 1.3 mm deep)", "+-0.4 mm"),
    "slot_sink": Dim(0.4, "est.: depth of the slot's centerline below the taper's surface", "+-0.3 mm"),
    "slot_pitch": Dim(40.0, "S1 fig. 3 (scaled): the slots run at about 45 degrees to the axis on the taper", "+-10 mm"),
    "slot_z0": Dim(9.0, "est.: slots start 1 mm along the taper", "+-1 mm"),
    "slot_len": Dim(15.0, "est.: slots run over the wide two-thirds of the taper", "+-4 mm"),
    "bolt_hole": Dim(4.2, "S1 (stated): an M5 pre-stress bolt, drawn as the M5 tap drill (4.2 mm)", "exact"),
    "bolt_depth": Dim(10.0, "est.: depth of the M5 tapped hole", "+-3 mm"),
    "tip_bore": Dim(1.4, "est.: bore inside the four-point crown at the needle's end", "+-0.4 mm"),
    "tip_bore_len": Dim(5.0, "est.: depth of that bore", "+-2 mm"),
    "notch_depth": Dim(1.5, "est.: depth of the four V-notches that leave the four points", "+-0.5 mm"),
    "notch_w": Dim(1.6, "est.: width of each V-notch at the tip", "+-0.5 mm"),
}
v = lambda k: float(d[k].value)

# built along +z from the stack face (z = 0); one revolved profile, so flange, taper and needle have no seams
L, R = v("front_len"), v("ring_od") / 2
zf, zt = v("flange_len"), v("flange_len") + v("taper_len")
rt, rn = v("taper_end") / 2, v("needle_dia") / 2
zn = zt + v("neck_len")
prof = [(0, 0), (R, 0), (R, zf), (rt, zt), (rn, zn), (rn, L), (0, L)]
body = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))

# helical slots: round grooves swept along conical helices that follow the taper's surface
alpha = math.degrees(math.atan((R - rt) / (zt - zf)))
z0 = v("slot_z0")
r_c = R - (R - rt) * (z0 - zf) / (zt - zf) - v("slot_sink")
n = int(v("n_slots"))
for k in range(n):
    h = cq.Wire.makeHelix(v("slot_pitch"), v("slot_len"), r_c, center=cq.Vector(0, 0, z0), dir=cq.Vector(0, 0, 1),
                          angle=-alpha)
    h = h.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 360.0 / n * k)
    tg = h.tangentAt(0)
    pl = cq.Plane(origin=h.startPoint(), xDir=cq.Vector(0, 0, 1).cross(tg).normalized(), normal=tg)
    body = body.cut(cq.Workplane(pl).circle(v("slot_r")).sweep(cq.Workplane().add(h), isFrenet=True))

# four-point crown at the needle's end: a short bore and two V-notches across the end at 90 degrees
tb = v("tip_bore_len")
body = body.cut(cq.Workplane("XY").circle(v("tip_bore") / 2).extrude(tb + 1).translate((0, 0, L - tb)))
nd, nw = v("notch_depth"), v("notch_w")
for ang in (0, 90):
    xw = nw / 2 * (nd + 0.5) / nd  # the V runs on 0.5 mm past the end, so it is nw wide at the end itself
    wedge = (cq.Workplane("XZ").polyline([(0, L - nd), (xw, L + 0.5), (-xw, L + 0.5)]).close()
             .extrude(2 * rn + 1, both=True).rotate((0, 0, 0), (0, 0, 1), ang))
    body = body.cut(wedge)
# M5 tapped hole for the pre-stress bolt, from the stack face
body = body.cut(cq.Workplane("XY").circle(v("bolt_hole") / 2).extrude(v("bolt_depth")).translate((0, 0, -0.01)))
sols = body.solids().vals()
assert len(sols) == 1, f"{len(sols)} separate solids"
# laid along +x (stack face at x = 0) so the long, thin part reads well in the render
shape = cq.Workplane("XY").add(sols[0]).rotate((0, 0, 0), (0, 1, 0), 90)

part = Part(
    slug="glasgow-dmls-ti64-ultrasonic-bone-needle-helical-front-mass",
    name="DMLS Ti-6Al-4V helical-slot front mass and integral needle of an ultrasonic bone needle (Cleary et al. 2021)",
    catalog_id="glasgow-dmls-ti64-ultrasonic-bone-needle-helical-front-mass", material="Ti-6Al-4V",
    process="DMLS (LPBF), EOS M280",
    grade="C",
    grade_reason="S1 states the front mass's length (91 mm, needle included), the 20 mm rings it bolts to, the M5 bolt "
                 "and that the taper carries helical slots and the needle has a four-point Franseen-style tip; its "
                 "Fig. 3 photo shows the shape. The flange, taper and needle sizes and the slots' angle are scaled "
                 "from that photo using the 20 mm rings; the slots' count and section and the tip's details are "
                 "estimates: C.",
    sources=S, dims=d,
    plausible=["four round-bottomed helical slots about 1.6 mm wide and 1.3 mm deep at about 45 degrees",
               "a solid needle with a short bore at the end so the four points form a crown",
               "an 8 mm flange and a 22 mm taper from 20 to 5 mm"],
    pins_down=["the 91 mm front mass with the needle printed in one piece (S1)",
               "the 20 mm flange set by the rings and the M5 bolt (S1)",
               "a conical taper with helical slots and a four-point tip (S1)"],
    still_guessed=["the needle's diameter (the photo is small)", "the slots' number, width, depth and pitch",
                   "whether the needle is hollow along its length", "the tip's exact form"],
    min_wall=(v("needle_dia") - v("tip_bore")) / 2, min_hole=v("tip_bore"), section_axis="y", section_at=0.0,
    view=(0.35, -1.0, 0.55),
    role="The front mass and needle of an ultrasonic device for reaching the petrous apex, deep in the skull, to take "
         "biopsies that today rely on CT and MRI alone. Two 20 mm piezo rings drive it at about 45 kHz; the helical "
         "slots in the taper turn part of the axial motion into twist, so the needle's tip moves in combined "
         "longitudinal-torsional vibration, which cuts bone faster and with less heating than axial vibration alone. "
         "The printed and machined needles performed alike (gain 8.22 against 8.25), so printing can make such "
         "slotted, one-piece front masses without machining (S1).",
    method="""
1. S1 gives the 91 mm front mass (needle included), the two 20 mm, 4 mm thick rings, the M5 bolt and the helical
   slots and four-point tip; its Fig. 3 shows machined and DMLS needles.
2. Scaled from Fig. 3 with the 20 mm rings: an 8 mm round flange, a 22 mm taper from 20 to 5 mm, a 2 mm neck to a
   3 mm needle running to 91 mm. Drawn as one revolved profile.
3. Four round-bottomed slots (0.9 mm radius, centerline 0.4 mm under the surface) are swept along conical helices
   that follow the taper, 40 mm pitch, over 15 mm of it.
4. The tip is a crown: a 1.4 mm bore 5 mm deep and two V-notches across the end at 90 degrees leave four points.
5. A 4.2 mm hole 10 mm deep (M5 tap drill) takes the pre-stress bolt.
""",
    section_suggestion="the flange and the helical-slot taper (the first 30 mm, 20 mm across) at full size on the D40 "
                       "plate, standing as S1 built it (axially); or the whole part at about 0.5 scale on T3",
    print_note="""
At 91 x 20 mm the whole front mass is too tall for FT-1 standing up and too thick lying down (20 mm against T3's
11 mm), so it fits only scaled down. The useful FT-1 piece is the flange and taper with the helical slots, which fits
the D40 plate standing up as S1 built it (axially, 60 um layers). The slots' downward-facing flanks are overhangs at
about 45 degrees, a fair test of a printed helix; the slender needle is the part to leave out.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.15)
