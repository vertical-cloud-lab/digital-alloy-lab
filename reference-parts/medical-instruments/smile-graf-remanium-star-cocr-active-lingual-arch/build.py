"""Laser-melted Remanium Star CoCr active lingual arch: bands on the lower first molars, a lingual connector along the
lower teeth and two distalization screws (Forestadent Slim-Line, 8 mm, 0.2 mm per turn) laser-welded in (Graf 2017,
APOS Trends Orthod, figs. 17-25). Reconstruction for digital-alloy-lab issue 580 (medical instruments).
The paper states the layout, the screw and the process but no sizes; wire and band sizes come from the same group's
2018 printed appliance and the arch from mean tooth sizes, so this is grade D.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
import dental  # noqa: E402
import ortho  # noqa: E402

S = [
    Source("S1", "Direct printed metal devices - the next level of computer-aided design and computer-aided manufacturing "
           "applications in the orthodontic care (APOS Trends Orthod 7(6):253-259)", "Graf S", "2017",
           "https://doi.org/10.4103/apos.apos_115_17", "CC BY-NC-SA 3.0 (cited only; no figure reproduced)",
           "Clinical application, lingual arch, figs. 17-25: bands designed (fully or partially) around the molars "
           "and a connector along the lingual surfaces joining teeth 36 and 46, its height up to the orthodontist; "
           "for the active arch, expansion screws added and activated once every two weeks (Forestadent, Slim-Line "
           "8 mm, 0.2 mm/turn), fig. 20 'design of the active lingual arch with distalisation screws'; active "
           "elements added by laser welding; Remanium Star CL CoCr on a Concept Laser machine, polished"),
    Source("S2", "CAD-CAM design and 3-dimensional printing of mini-implant retained orthodontic appliances (Am J Orthod "
           "Dentofacial Orthop 154(6):877-882)", "Graf S, Vasudavan S, Wilmes B", "2018",
           "https://doi.org/10.1016/j.ajodo.2018.07.013", "copyrighted, cited only",
           "same group and process: 1.2 mm connecting wires, 0.7 mm molar ring, 0.05 mm bonding space; used as the "
           "analog for the sizes S1 does not state"),
    Source("S3", "Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)", "Nelson SJ",
           "2015", "https://doi.org/10.1016/C2012-0-01325-2", "copyrighted, cited only",
           "mean mandibular crown sizes (MAND_TEETH in _lib/dental.py): first molar 11.0 x 10.5 mm, 7.5 mm tall"),
]
d = {
    "wire_dia": Dim(1.2, "S2 Methods (stated for the same group's printed appliance): connecting wires 1.2 mm",
                    "+-0.3 mm"),
    "band_t": Dim(0.7, "S2 Methods (stated for the same group's printed appliance): ring 0.7 mm thick", "+-0.2 mm"),
    "bond_gap": Dim(0.05, "S2 (stated for the same group's appliance): 0.05 mm bonding space", "+-0.02 mm"),
    "band_h": Dim(4.0, "est.: band height, occlusal to gingival", "+-1.0 mm"),
    "band_z0": Dim(1.5, "est.: band's occlusal edge 1.5 mm from the occlusal plane", "+-0.7 mm"),
    "screw_range": Dim(8.0, "S1 (stated): Forestadent Slim-Line screw, 8 mm", "exact"),
    "screw_pitch": Dim(0.2, "S1 (stated): 0.2 mm per turn, activated every two weeks", "exact"),
    "screw_l": Dim(9.0, "est.: closed screw body length along the arch (a bought part, drawn as a block)", "+-25 %"),
    "screw_w": Dim(3.4, "est.: screw body width (lingual-labial)", "+-25 %"),
    "screw_h": Dim(3.0, "est.: screw body height", "+-25 %"),
    "wire_z": Dim(5.5, "est.: connector height about 5.5 mm from the occlusal plane, in the cervical third and "
                       "resting on the incisors' cingula (S1: height up to the orthodontist)", "+-1.5 mm"),
    "wire_off": Dim(0.4, "est.: connector stands 0.4 mm off the lingual surfaces", "+-0.3 mm"),
    "arch_w": Dim(56.0, "est.: mean mandibular arch (S3 sizes), as in the lingual-bar RPD reconstruction", "+-4 mm"),
    "arch_d": Dim(38.0, "est.: mean mandibular arch depth", "+-4 mm"),
    "arch_p": Dim(2.6, "est.: arch-form exponent", "+-0.3", unit="-"),
}
v = lambda k: float(d[k].value)

W, Dp, P = v("arch_w"), v("arch_d"), v("arch_p")
teeth, inward = ortho.make_arch(dental.MAND_TEETH, W, Dp, P)
g, bt, wd = v("bond_gap"), v("band_t"), v("wire_dia")
z0, bh, zw = v("band_z0"), v("band_h"), v("wire_z")
body = None
arm_pts = {}
for s in (1, -1):
    x, y, a, md, bl, _ = teeth[(s, "first molar")]
    band = ortho.ring_on_tooth(x, y, a, md, bl, g, bt, z0, bh)
    body = band if body is None else body.union(band)
    # screw along the arch tangent, lingual to the second premolar; its distal end joins the band's mesiolingual
    # face by a short arm
    xp, yp, ap, mdp, blp, _ = teeth[(s, "second premolar")]
    cx, cy = inward(xp, yp, blp / 2 + v("wire_off") + v("screw_w") / 2)
    ta = math.radians(ap)
    tx, ty = math.cos(ta), math.sin(ta)  # points distally on this side
    screw = cq.Workplane("XY").box(v("screw_l"), v("screw_w"), v("screw_h")).rotate((0, 0, 0), (0, 0, 1), ap) \
        .translate((cx, cy, zw))
    body = body.union(screw)
    L2 = v("screw_l") / 2 - 0.6
    sd = (cx + tx * L2, cy + ty * L2, zw)       # distal end of the screw
    sm = (cx - tx * L2, cy - ty * L2, zw)       # mesial end of the screw
    u = md * 0.32
    lx, ly = x - tx * u, y - ty * u
    off = (bl / 2 + g + bt) * math.sqrt(max(0.0, 1 - (u / (md / 2 + g + bt)) ** 2)) + wd / 2 - 0.3
    bm = inward(lx, ly, off)
    body = body.union(ortho.wire3d([sd, (0.5 * (sd[0] + bm[0]), 0.5 * (sd[1] + bm[1]), 0.5 * (zw + z0 + bh / 2)),
                                    (bm[0], bm[1], z0 + bh / 2)], wd))
    arm_pts[s] = sm
# lingual connector from one screw's mesial end along the lingual surfaces of the premolar, canine and incisors to
# the other screw
pts = [arm_pts[1]]
for nm in ("first premolar", "canine", "lateral incisor", "central incisor"):
    xt, yt, _, mdt, blt, _ = teeth[(1, nm)]
    e = inward(xt, yt, blt / 2 + v("wire_off") + wd / 2)
    pts.append((e[0], e[1], zw))
mirror = [(-p[0], p[1], p[2]) for p in reversed(pts)]
path = ortho.smooth_path(pts + mirror, n=4)
body = body.union(ortho.wire3d(path, wd))
shape = ortho.one_solid(body)

part = Part(
    slug="smile-graf-remanium-star-cocr-active-lingual-arch",
    name="Laser-melted Remanium Star CoCr active lingual arch with two 8 mm distalization screws (Graf 2017)",
    catalog_id="smile-graf-remanium-star-cocr-active-lingual-arch", material="CoCr", process="LPBF (laser melting)",
    grade="D",
    grade_reason="S1 states the layout (bands on teeth 36 and 46, a lingual connector, two laser-welded Slim-Line "
                 "8 mm screws at 0.2 mm per turn) and the alloy and process, and shows the design in fig. 20, but "
                 "gives no sizes and no scale. Wire and band sizes are the same group's 2018 values (S2); the arch, "
                 "band height, connector height and the screw body are estimated: D.",
    sources=S, dims=d,
    plausible=["the screw bodies as plain 9 x 3.4 x 3 mm blocks lingual to the second premolars (bought parts, "
               "laser-welded in)", "the short arm from each screw to its molar band",
               "the connector's course along the lingual surfaces at 5.5 mm", "the mean mandibular arch",
               "full bands (S1 allows full or partial)"],
    pins_down=["a printed lower lingual arch: bands on both first molars, a connector along the lingual surfaces and "
               "an 8 mm, 0.2 mm-per-turn screw on each side to push the molars back (S1)",
               "Remanium Star CL CoCr, laser melted, screws laser-welded in (S1)"],
    still_guessed=["the patient's arch (a child in the mixed dentition in S1's figs. 22-25) and crown sizes",
                   "the wire and band sections", "where along the arch the screws sit"],
    min_wall=bt, min_hole=None, section_axis="x", section_at=0.0,
    view=(0.2, 0.8, 1.0),
    role="A lower lingual arch holds the arch perimeter; this active version adds a screw on each side, turned "
         "every two weeks (0.2 mm per turn) to move the first molars back and regain space while the permanent "
         "teeth erupt (S1 figs. 22-25). Printing the frame in one piece replaces bent and soldered wire and fitted "
         "bands.",
    method="""
1. S1 gives the layout and the screw (Forestadent Slim-Line, 8 mm, 0.2 mm per turn) but no sizes. Teeth are mean
   mandibular crowns (S3) on a 56 x 38 mm arch with exponent 2.6.
2. Bands are 0.7 mm rings (S2) with S2's 0.05 mm bonding space, 4 mm tall, 1.5 mm from the occlusal plane.
3. Each screw is a 9 x 3.4 x 3 mm block lying along the arch, lingual to the second premolar, 5.5 mm from the
   occlusal plane; a 1.2 mm arm joins its distal end to the band's mesiolingual face.
4. The 1.2 mm connector (S2's wire) runs from one screw's mesial end along the lingual surfaces of the first
   premolar, canine and incisors, 0.4 mm off them, to the other screw (a smooth spline).
""",
    section_suggestion="one side (band, screw and arm, and the connector to the canine) at full size, about 25 x 20 x "
                       "8 mm, on T3",
    print_note="""
The arch is about 50 x 35 mm in plan and 8 mm tall. It fits FT-1's T3 plate lying flat (108 x 47 mm, 11 mm tall) at full
size, with the connector and arms as long overhangs that need supports. The 0.7 mm bands and 1.2 mm wires are above
FT-1's thresholds. In the real appliance the screws are bought parts laser-welded in; a print would carry the
blocks as stand-ins or leave gaps for them. CoCr is the real alloy; 316L or 17-4PH are FT-1's stand-ins.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.15)
