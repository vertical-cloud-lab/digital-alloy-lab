"""Dutch Maxillary Expansion Device (D-MED), a laser-melted CoCrW MARPE frame on four palatal mini-screws, from
Kapetanovic et al. 2022. Reconstruction for digital-alloy-lab issue 580 (medical instruments, dental and other devices).
The paper states the connector rings, the mini-screws, the screw capacity and the cohort's mean intermolar width; its
fig. 2 (a lateral view with a millimeter ruler) and fig. 1 (the occlusal view, scaled by the stated rings) give the
frame layout, so grade C. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Efficacy of miniscrew-assisted rapid palatal expansion (MARPE) in late adolescents and adults with "
           "the Dutch Maxillary Expansion Device: a prospective clinical cohort study (Clin Oral Investig "
           "26(10):6253-6263)", "Kapetanovic A, Odrosslij BMMJ, Baan F, Berge SJ, Noverraz RRM, Schols JGJH, Xi T",
           "2022", "https://doi.org/10.1007/s00784-022-04577-9", "CC BY 4.0 (text read through PMC9525423; figs. 1 "
           "and 2 measured from the publisher's image files, not reproduced)",
           "Methods: individualized 3D-designed appliance from an intraoral scan, printed on a Concept Laser SLM "
           "machine in a Co 60.5 / Cr 28 / W 9 % alloy; supported by 4 palatal mini-screws 2.0 mm x 11 or 13 mm; "
           "connector rings ID 2.2, OD 3.6, 1.8 mm tall; Forestadent expansion screw (10 or 12 mm) soldered on, "
           "parallel to the palate at the level of the upper first molars; two bands around the upper first molars; "
           "connectors follow the palatal shelves with 3 mm clearance, screw holes 2 mm from the mucosa. Table 3: "
           "mean intermolar width 43.50 mm and palatal alveolar width 30.96 mm at M1 before expansion. Fig. 2 (lateral "
           "view with a millimeter ruler): mini-screws 19.2 mm apart, arms 10.3 mm apart rising from the band to the "
           "frame about 18.7 mm above the occlusal plane. Fig. 1 (occlusal view of the design): rings, arms and screw "
           "body, scaled at 10.45 px/mm (the rings then read 3.42 mm across against 3.6 mm stated)"),
    Source("S2", "CAD-CAM design and 3-dimensional printing of mini-implant retained orthodontic appliances (Am J "
           "Orthod Dentofacial Orthop 154(6):877-882)", "Graf S, Vasudavan S, Wilmes B", "2018",
           "https://doi.org/10.1016/j.ajodo.2018.07.013", "copyrighted, cited only",
           "analog for a laser-melted CoCr frame of the same kind: 1.2 mm wires, a 0.7 mm molar ring, 0.05 mm "
           "bonding space"),
    Source("S3", "Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)",
           "Nelson SJ", "2015", "https://doi.org/10.1016/C2012-0-01325-2", "copyrighted, cited only",
           "mean maxillary first molar crown, 10.0 x 11.0 mm (as in _lib/dental.py), used to size the bands"),
]
d = {
    "wire_dia": Dim(1.6, "S1 fig. 1 and 2, scaled: the arms read about 1.6 mm across in both views", "+-0.2 mm"),
    "band_t": Dim(0.6, "est.: between S2's 0.7 mm ring and the 0.5 mm shell of other printed bands", "+-0.15 mm"),
    "bond_gap": Dim(0.05, "est.: usual cement space of the design software, as in S2", "+-0.02 mm"),
    "band_h": Dim(4.0, "est.: occluso-gingival height of a molar band", "+-1.0 mm"),
    "band_z0": Dim(2.0, "est.: band's occlusal edge 2 mm above the occlusal plane; S1 fig. 2 shows the arms joining "
                        "the band about 2-3 mm up", "+-1.0 mm"),
    "imw": Dim(43.5, "S1 Table 3 (stated): mean intermolar width at M1 before expansion, 43.50 +- 3.08 mm (between "
                     "the first molars' mesiocentral fossae); sets the band centers", "+-3.1 mm (cohort SD)"),
    "m1_md": Dim(10.0, "S3: mean maxillary first molar crown, mesiodistal", "+-0.7 mm"),
    "m1_bl": Dim(11.0, "S3: mean maxillary first molar crown, buccolingual", "+-0.7 mm"),
    "m1_rot": Dim(15.0, "est.: first molar's mesiodistal axis turned 15 deg from straight ahead along the arch",
                  "+-8 deg"),
    "ring_id": Dim(2.2, "S1 text (stated): connector ring internal diameter 2.2 mm", "exact"),
    "ring_od": Dim(3.6, "S1 text (stated): connector ring external diameter 3.6 mm", "exact"),
    "ring_h": Dim(1.8, "S1 text (stated): connector ring height 1.8 mm", "exact"),
    "ring_x": Dim(2.5, "S1 fig. 1, scaled: ring centers 52 px (5.0 mm) apart across the midline (S1 plans the "
                       "mini-screws about 2 mm paramedian)", "+-0.3 mm"),
    "ring_y": Dim(9.7, "S1 fig. 2 ruler: the mini-screws 19.2 mm apart front to back; fig. 1 reads 19.7 mm",
                  "+-0.4 mm"),
    "frame_z": Dim(19.2, "S1 fig. 2 ruler: rings, connectors and screw at 17.7-20.7 mm above the occlusal plane "
                         "(center 19.2)", "+-0.8 mm"),
    "arm_y": Dim(5.35, "S1 fig. 2 ruler: the two arms 10.3 mm apart front to back; fig. 1 reads 11.1 mm",
                 "+-0.4 mm"),
    "arm_att_y": Dim(2.75, "S1 fig. 2 ruler: the arms' feet turn in to join the band about 5.5 mm apart",
                     "+-0.5 mm"),
    "arm_z0": Dim(3.5, "S1 fig. 2 ruler: the arms leave the band about 2-3.5 mm above the occlusal plane",
                  "+-0.8 mm"),
    "screw_capacity": Dim(12.0, "S1 text (stated): expansion screw capacity 10 or 12 mm (12 mm drawn)", "exact"),
    "screw_w": Dim(11.9, "S1 fig. 1, scaled: closed screw body 124 px across (guide pins not drawn)", "+-0.5 mm"),
    "screw_l": Dim(9.3, "S1 fig. 1, scaled: 89 px front to back (8.9 mm), drawn 0.4 mm longer so the arms that are "
                        "soldered to it touch it", "+-0.5 mm"),
    "screw_t": Dim(3.0, "S1 fig. 2 ruler: the blocks where the arms meet the frame are 3.0 mm tall", "+-0.5 mm"),
}
v = lambda k: float(d[k].value)


def wire3d(pts, dia):
    """Round wire of diameter dia through 3D points: cylinders with a full ball at every joint and both ends."""
    r = dia / 2
    out = None
    for i in range(len(pts) - 1):
        a, b = cq.Vector(*pts[i]), cq.Vector(*pts[i + 1])
        seg = cq.Workplane("XY").add(cq.Solid.makeCylinder(r, (b - a).Length, a, (b - a).normalized()))
        out = seg if out is None else out.union(seg)
    for p in pts:
        out = out.union(cq.Workplane("XY").add(cq.Solid.makeSphere(r, cq.Vector(*p), angleDegrees1=-90,
                                                                   angleDegrees2=90)))
    return out


def band(x, y, ang, md, bl, gap, t, z0, h):
    """Elliptical band around a crown of md (along y before turning) x bl, gap inside, t thick."""
    outer = cq.Workplane("XY").ellipse(bl / 2 + gap + t, md / 2 + gap + t).extrude(h)
    inner = cq.Workplane("XY").workplane(offset=-0.1).ellipse(bl / 2 + gap, md / 2 + gap).extrude(h + 0.2)
    return outer.cut(inner).rotate((0, 0, 0), (0, 0, 1), ang).translate((x, y, z0))


def one_solid(body):
    sols = body.solids().vals()
    assert len(sols) == 1, f"{len(sols)} separate solids"
    return cq.Workplane("XY").add(sols[0])


# frame: x across (left +), y front to back (front +), z up from the occlusal plane; the screw center at (0, 0, zf)
g, bt, wd = v("bond_gap"), v("band_t"), v("wire_dia")
z0, bh, zf = v("band_z0"), v("band_h"), v("frame_z")
ro, ri, hz = v("ring_od") / 2, v("ring_id") / 2, v("ring_h")
xm, md, bl = v("imw") / 2, v("m1_md"), v("m1_bl")
xb = xm - bl / 2 - g - bt + 0.3  # the arms' feet sink 0.3 mm into the band's palatal face
body = cq.Workplane("XY").box(v("screw_w"), v("screw_l"), v("screw_t")).translate((0, 0, zf))
for s in (1, -1):
    body = body.union(band(s * xm, 0.0, -s * v("m1_rot"), md, bl, g, bt, z0, bh))
    for a in (1, -1):
        ya, yt = a * v("arm_y"), a * v("arm_att_y")
        # foot on the band, out to the arm's line, up the palatal shelf (3 mm clear of it in S1), then flat to
        # the midline beside the screw, where the arms are soldered to it
        path = [(s * xb, yt, v("arm_z0")), (s * (xb - 0.8), ya, v("arm_z0") + 0.5), (s * 12.5, ya, 11.0),
                (s * 8.5, ya, 16.0), (s * 6.2, ya, zf), (s * 1.1, ya, zf)]
        body = body.union(wire3d(path, wd))
        yr = a * v("ring_y")
        body = body.union(cq.Workplane("XY").circle(ro).circle(ri).extrude(hz).translate((s * v("ring_x"), yr,
                                                                                         zf - hz / 2)))
        body = body.union(wire3d([(s * v("ring_x"), yr - a * (ro - 0.3), zf), (s * v("ring_x"), ya, zf)], wd))
shape = one_solid(body)

part = Part(
    slug="dmed-dutch-maxillary-expansion-device-slm-cocr-marpe",
    name="Dutch Maxillary Expansion Device (D-MED): laser-melted CoCrW MARPE frame on four palatal mini-screws "
         "(Kapetanovic et al. 2022)",
    catalog_id="dmed-dutch-maxillary-expansion-device-slm-cocr-marpe", material="CoCr", process="SLM (LPBF)",
    grade="C",
    grade_reason="S1 states the four connector rings (2.2 / 3.6 / 1.8 mm), the mini-screw size, the screw capacity, "
                 "the bands on the first molars and the cohort's mean intermolar width (43.5 mm). Its fig. 2 is a "
                 "lateral view with a millimeter ruler, which gives the mini-screw spacing, the arm spacing and the "
                 "frame's height above the teeth; fig. 1, the occlusal view, scaled so the rings match (they read "
                 "3.42 mm against 3.6 mm stated), gives the ring and arm layout and the screw body. Band sections and "
                 "the arms' exact path up the palate are estimates: grade C.",
    sources=S, dims=d,
    plausible=["the arms' path up the palatal shelf (S1: 3 mm clear of the palate; the palate is not given)",
               "the 0.6 mm band, 4 mm tall, on a mean first molar",
               "the Forestadent screw drawn as a plain 11.9 x 9.3 x 3.0 mm block (a bought part, soldered on; guide "
               "pins not drawn)"],
    pins_down=["four 2.2/3.6/1.8 mm connector rings for 2.0 mm mini-screws (S1)",
               "bands on the first molars 43.5 mm apart (S1 Table 3, the cohort mean)",
               "rings 5.0 mm apart across and 19.4 mm front to back, arms 10.7 mm apart, the frame 19.2 mm above "
               "the occlusal plane (S1 figs. 1-2, the lateral view against its ruler)"],
    still_guessed=["each patient's arch and palate (the frame is designed per patient)", "band sections",
                   "the arms' curve up the palate"],
    min_wall=v("band_t"), min_hole=v("ring_id"), section_axis="y", section_at=v("arm_y"), view=(0.9, -1.2, 1.1),
    role="A tooth- and bone-borne rapid palatal expander (MARPE) for late adolescents and adults: four mini-screws "
         "through printed rings hold a frame that carries the turn-screw, so expansion force goes to the palatal "
         "bone and the suture opens with little dental tipping. The whole frame is one laser-melted piece, with "
         "the screw holes doubling as a drill guide.",
    method="""
1. S1 gives the four connector rings (ID 2.2, OD 3.6, 1.8 mm tall) for 2.0 mm mini-screws, the 10 or 12 mm
   expansion screw at the first-molar level, bands on the first molars, and (Table 3) the cohort's mean intermolar
   width of 43.5 mm, which places the two bands.
2. Fig. 2 is a lateral view of the design with a millimeter ruler: the mini-screws stand 19.2 mm apart front to back,
   the two arms on each side 10.3 mm apart, and the rings, connectors and screw sit 17.7-20.7 mm above the occlusal
   plane. The arms leave the band 2-3.5 mm up and turn in to meet it about 5.5 mm apart.
3. Fig. 1, the occlusal view, is in perspective (the teeth are nearer the camera and look larger), so only the
   frame, all at one height, is measured there: scaled so the rings are 19.7 mm apart, close to fig. 2, the rings
   read 3.42 mm across against 3.6 mm stated. Ring centers are 5.0 mm apart across the midline, the arms run
   straight across at their front-to-back positions to beside the screw, and the closed screw body is 11.9 x 8.9 mm.
4. The 1.6 mm arms rise from the band's palatal face up the palatal shelf (an estimated curve) to the frame's height.
""",
    section_suggestion="one side's first-molar band, a connector ring and their arms at full size",
    print_note="""
The frame is about 55 x 21 mm in plan and 20 mm tall, so it exceeds the beds' 11-15 mm height at full size standing
up. Print one side's band, ring and arms at full size lying on its side, or the whole frame at about 0.7 scale. The
1.6 mm arms and the 0.6 mm band are well above FT-1's limits; the rising arms need supports. CoCr is the real alloy;
316L or 17-4PH are FT-1 stand-ins.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.15)
