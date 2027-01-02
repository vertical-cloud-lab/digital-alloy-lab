"""DMLS Ti-6Al-4V planar twice-folded front mass of a miniature ultrasonic bone cutter (Cleary, Li and Lucas 2021,
J Acoust Soc Am, University of Glasgow). A flat plate on the piezo stack's flange is slotted into five pillars so the
vibration runs forward along the outer pillars, back along the middle ones and forward again along the central pillar,
which tapers into a chisel blade. Reconstruction for digital-alloy-lab issue 580 (medical instruments).
Stated: the device envelope (10 mm diameter, 55 mm long), the front mass's length (26.5 mm), the 0.5 mm gaps between
the pillars and the piezo rings. The plate, pillar and blade sizes are scaled from the paper's Fig. 4 photo, with the
piezo stack (four 2 mm rings) as the known size: grade C.
Run with the CadQuery env: python build.py
"""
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
           "Fig. 4 photos of MA and DMLS folded devices; Fig. 8 surface; Fig. 11 cracks; Tables II-III. Text: a cutting "
           "device 10 mm in diameter and 55 mm long; four 10 mm x 2 mm PIC-181 rings; back and front masses 19.5 and "
           "26.5 mm long; 0.5 mm gaps between the pillars of the planar, twice-folded front mass; the central pillar "
           "tapers to a chisel-shaped tip; DMLS on an EOS M280 (Protolabs, UK), axial build direction, 30 um layers; "
           "L1 mode close to 20 kHz; the DMLS front mass cracked at the curved gap surfaces"),
]
d = {
    "env_dia": Dim(10.0, "S1 (stated): a cutting device of 10 mm in diameter", "exact"),
    "front_len": Dim(26.5, "S1 (stated): front mass 26.5 mm long", "+-0.2 mm"),
    "gap": Dim(0.5, "S1 (stated): 0.5 mm gaps between the pillars", "+-0.05 mm"),
    "flange_len": Dim(4.0, "S1 fig. 4 (scaled from the four 2 mm rings): round flange between the stack and the plate",
                      "+-1 mm"),
    "plate_len": Dim(13.0, "S1 fig. 4 (scaled): slotted plate length", "+-2 mm"),
    "plate_w": Dim(9.0, "est.: plate width, kept inside the 10 mm envelope with its thickness (S1 fig. 4 shows it "
                        "about as wide as the flange)", "+-0.5 mm"),
    "plate_t": Dim(4.0, "est.: plate thickness (S1 fig. 4: a thick flat plate); 9 x 4 mm fits the 10 mm circle",
                   "+-1 mm"),
    "outer_w": Dim(1.0, "est.: outer and middle pillar width (five pillars and four 0.5 mm gaps across 9 mm)",
                   "+-0.3 mm"),
    "central_w": Dim(3.0, "S1 fig. 4 (scaled): the central pillar is about as wide as the blade it becomes", "+-0.7 mm"),
    "cross_len": Dim(1.5, "est.: length of the cross-members joining the pillars at each fold", "+-0.5 mm"),
    "blade_t": Dim(1.5, "est.: blade thickness (S1 fig. 4: much thinner than the plate)", "+-0.5 mm"),
    "taper_len": Dim(2.0, "est.: the central pillar tapers from the plate's thickness to the blade's over 2 mm",
                     "+-1 mm"),
    "bevel_len": Dim(2.5, "est.: chisel bevel length at the tip", "+-1 mm"),
    "edge_t": Dim(0.2, "est.: thickness left at the chisel's edge", "+-0.1 mm"),
    "bolt_hole": Dim(2.5, "est.: tapped hole for an M3 pre-stress bolt (M3 tap drill); bolt size not stated for this "
                          "device (the needle used M5 with 20 mm rings)", "+-0.5 mm"),
    "bolt_depth": Dim(3.5, "est.: depth of the tapped hole, kept inside the flange", "+-1 mm"),
}
v = lambda k: float(d[k].value)

R = v("env_dia") / 2
fl, pl, pw, pt = v("flange_len"), v("plate_len"), v("plate_w"), v("plate_t")
g, ow, cw, xl = v("gap"), v("outer_w"), v("central_w"), v("cross_len")
x_pe = fl + pl  # front face of the plate
# y layout across the plate, from the center out: central pillar, gap B, middle pillar, gap A, outer pillar
yB0, yB1 = cw / 2, cw / 2 + g
yA0, yA1 = yB1 + ow, yB1 + ow + g
assert abs(yA1 + ow - pw / 2) < 1e-6, "pillars and gaps must fill the plate width"

flange = cq.Workplane("YZ").circle(R).extrude(fl)
plate = cq.Workplane("XY").box(pl + 0.2, pw, pt).translate((fl - 0.2 + (pl + 0.2) / 2, 0, 0))
body = flange.union(plate)


def cut_box(b, x0, x1, y0, y1):
    return b.cut(cq.Workplane("XY").box(x1 - x0, y1 - y0, pt + 2).translate(((x0 + x1) / 2, (y0 + y1) / 2, 0)))


# gap A: a slot shaped like a C opening forward. Its back leg (just in front of the flange) frees the rear
# cross-member from the base; its two long legs separate the outer pillars (fixed to the flange) from the middle ones,
# and stop short of the front cross-members that join each outer pillar to its middle pillar (the first fold).
xa0 = fl + 0.5
body = cut_box(body, xa0, xa0 + g, -yA1, yA1)
for s in (1, -1):
    y0, y1 = sorted((s * yA0, s * yA1))
    body = cut_box(body, xa0, x_pe - xl, y0, y1)
# gap B: two straight slots from the rear cross-member out through the front face, so the central pillar (joined to
# the middle pillars only at the rear cross-member, the second fold) runs forward and out between the front
# cross-members
for s in (1, -1):
    y0, y1 = sorted((s * yB0, s * yB1))
    body = cut_box(body, xa0 + g + xl, x_pe + 1.0, y0, y1)

# blade: the central pillar tapers to the blade, which ends in a single-bevel chisel at the front mass's length.
# Drawn as a side profile (x, z) extruded across the blade's width, 0.05 mm narrower than the pillar each side so no
# faces coincide, and starting 0.5 mm inside the plate.
bt, tl, bl, et = v("blade_t"), v("taper_len"), v("bevel_len"), v("edge_t")
x_tip = v("front_len")  # the front mass's length runs from the stack face (x = 0) to the tip
zt = pt / 2 - 0.1
prof = [(x_pe - 0.5, -zt), (x_pe, -zt), (x_pe + tl, -bt / 2), (x_tip, -bt / 2), (x_tip, -bt / 2 + et),
        (x_tip - bl, bt / 2), (x_pe + tl, bt / 2), (x_pe, zt), (x_pe - 0.5, zt)]
blade = (cq.Workplane("XZ").polyline(prof).close().extrude(cw / 2 - 0.05, both=True))
body = body.union(blade)
# tapped hole for the pre-stress bolt, from the stack face
body = body.cut(cq.Workplane("YZ").circle(v("bolt_hole") / 2).extrude(v("bolt_depth")))
sols = body.solids().vals()
assert len(sols) == 1, f"{len(sols)} separate solids"
shape = cq.Workplane("XY").add(sols[0])

part = Part(
    slug="glasgow-dmls-ti64-planar-twice-folded-ultrasonic-bone-cutter",
    name="DMLS Ti-6Al-4V planar twice-folded front mass of a miniature ultrasonic bone cutter (Cleary et al. 2021)",
    catalog_id="glasgow-dmls-ti64-planar-twice-folded-ultrasonic-bone-cutter", material="Ti-6Al-4V",
    process="DMLS (LPBF), EOS M280",
    grade="C",
    grade_reason="S1 states the device's envelope (10 mm diameter, 55 mm long), the front mass's length (26.5 mm), the "
                 "0.5 mm gaps between the pillars and the ring sizes, and its Fig. 4 photo shows the layout: a round "
                 "flange, a flat plate cut by nested slots into folded pillars, and a chisel blade out of the central "
                 "pillar. The flange, plate and blade lengths are scaled from that photo using the four 2 mm rings; "
                 "the plate's thickness and the pillar widths are estimates: C.",
    sources=S, dims=d,
    plausible=["five pillars (outer, middle, central) with the 0.5 mm gaps between them, joined at the two folds by "
               "1.5 mm cross-members", "a 9 x 4 mm plate inside the 10 mm envelope",
               "a single-bevel chisel with a 0.2 mm edge", "an M3 tapped hole for the pre-stress bolt"],
    pins_down=["the 10 mm x 55 mm device and the 26.5 mm front mass (S1)",
               "0.5 mm gaps between the pillars, the feature that cracked in the DMLS part (S1)",
               "the layout: flange, slotted plate, chisel blade from the central pillar (S1 fig. 4)"],
    still_guessed=["the plate's thickness and the pillars' widths", "the exact slot path at the folds and its corner "
                   "radii (the cracks started at the curved gap surfaces)", "the blade's thickness and bevel",
                   "the bolt size"],
    min_wall=ow, min_hole=g, section_axis="z", section_at=0.0, view=(0.55, -0.9, 0.75),
    role="The front mass of a pencil-sized ultrasonic bone cutter for minimally invasive and robot-held surgery. The "
         "piezo stack drives it at about 20 kHz; folding the acoustic path into the flat slotted plate lets a 55 mm "
         "device work at a low frequency (more power for its size) and still deliver a large amplitude at the chisel. "
         "The DMLS version matched the machined one's gain (11.09 against 11.41) but had a lower Q, and it cracked "
         "at the curved surfaces of the 0.5 mm gaps after high-excitation runs (S1).",
    method="""
1. S1 gives the envelope (10 mm by 55 mm), the front mass's length (26.5 mm), the 0.5 mm gaps and the four 10 mm x
   2 mm rings. Its Fig. 4 shows the machined and DMLS devices side by side.
2. Scaled from Fig. 4 with the 9 mm ring stack: a 4 mm round flange, a 13 mm slotted plate and a blade running to the
   26.5 mm length.
3. The plate (9 x 4 mm, inside the 10 mm circle) is cut into an outer, a middle and a central pillar each side of the
   center line: outer and middle 1.0 mm wide, central 3.0 mm, with 0.5 mm gaps. A C-shaped gap frees the rear
   cross-member from the flange, so the path runs forward along the outer pillars, back along the middle ones and
   forward along the central pillar (twice folded).
4. The central pillar tapers over 2 mm to a 1.5 mm blade that ends in a 2.5 mm single bevel with a 0.2 mm edge.
5. A 2.5 mm tapped hole (M3, estimated) takes the pre-stress bolt.
""",
    section_suggestion="the whole front mass (26.5 x 10 x 10 mm) at full size on the T3 plate, lying on its side; or "
                       "the slotted plate alone on the D25 sleeve, standing as built (axial)",
    print_note="""
The whole front mass fits FT-1's T3 plate at full size. S1 built it axially (standing up) in 30 um layers; on FT-1 it
is 26.5 mm tall standing, so it has to lie on its side on T3 or be cut down to the plate for D40 or D25. The 0.5 mm
gaps are at FT-1's limit for open channels, and the 1.0 mm pillars are slender, which is the point: the printed part
cracked at the gaps' curved surfaces, so the as-built gap surface is what a test should look at.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.15)
