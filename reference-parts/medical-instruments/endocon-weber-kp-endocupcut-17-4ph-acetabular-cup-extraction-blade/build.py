"""endoCupcut acetabular cup extraction blade (Endocon, printed by Weber-KP in 17-4PH). Reconstruction for
digital-alloy-lab issue 580 (medical instruments). Only trade-press articles were read (a 44 to 72 mm size range, no
drawing), so the blade is an envelope: a thin spherical-shell segment on a shank. Grade D.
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
    Source('S1', 'endoCupcut 3D printed blades (3DPrint.com article; title from URL)',
           '3DPrint.com', '2018-09-19',
           'https://3dprint.com/225348/endocupcut-3d-printed-blades/', 'copyrighted',
           'material, machine, service bureau, blade size range, blades per build, hardness, load, cost, lead-time and rejection-rate figures; size range 44-72 mm used for the blade diameter'),
    Source('S2', 'additive cutting edge joint replacement surgery (GE Additive blog; title as shown in search results)',
           'GE Additive blog', '',
           'https://www.ge.com/additive/blog/additive-cutting-edge-joint-replacement-surgery', 'copyrighted',
           'search snippet only (page returned 404 when fetched)'),
    Source('S3', 'Additively manufactured cutting blades enable improved medical implant extraction',
           'Metal AM magazine', '2018',
           'https://www.metal-am.com/additively-manufactured-cutting-blades-enable-improved-medical-implant-extraction/', 'copyrighted',
           'search snippet only (page returned 403); same case'),
]
d = {
    "cup_od": Dim(54.0, "S1 (stated): blades come in sizes 44 to 72 mm to match the cup diameter; 54 mm is one "
                        "representative size picked here (no drawing)", "exact (size label)"),
    "blade_t": Dim(1.5, "est.: thin curved blade, thick enough to take the 1.8 kN load S1 reports (S1 gives no "
                        "thickness)", "+-0.7 mm"),
    "band_lo": Dim(62.0, "est.: blade band starts 62 deg from the cup pole (the cup's rim is at 90 deg)", "+-8 deg", unit="deg"),
    "band_hi": Dim(88.0, "est.: cutting edge ends 2 deg short of the rim plane", "+-4 deg", unit="deg"),
    "blade_arc": Dim(50.0, "est.: one blade spans 50 deg of the rim (several blades or a rotation cover the rest)",
                     "+-20 deg", unit="deg"),
    "arm_w": Dim(7.0, "est.: shank (arm) width", "+-2 mm"),
    "arm_t": Dim(3.0, "est.: shank thickness", "+-1 mm"),
    "hub_od": Dim(12.0, "est.: pivot eye of the shank on the instrument's central head (S1 gives the heads as fitting "
                        "a 38 to 60 mm width, meaning unclear)", "+-3 mm"),
    "hub_id": Dim(6.0, "est.: pivot pin bore", "+-1.5 mm"),
}
v = lambda k: float(d[k].value)

R_o = v("cup_od") / 2 - 0.5          # blade rides just inside the cup's shell (est.: 0.5 mm clearance)
R_i = R_o - v("blade_t")
lo, hi = math.radians(v("band_lo")), math.radians(v("band_hi"))


def pt(R, a):  # (x, z) at polar angle a from the +Z pole
    return (R * math.sin(a), R * math.cos(a))


mid = 0.5 * (lo + hi)
prof = (cq.Workplane("XZ").moveTo(*pt(R_o, lo))
        .threePointArc(pt(R_o, mid), pt(R_o, hi))
        .lineTo(*pt(R_i + 0.3, hi))          # bevel on the cutting edge: the inner side is relieved
        .lineTo(*pt(R_i, hi - math.radians(1.5)))
        .threePointArc(pt(R_i, mid), pt(R_i, lo))
        .close())
blade = prof.revolve(v("blade_arc"), (0, 0, 0), (0, 1, 0)).rotate((0, 0, 0), (0, 0, 1), -v("blade_arc") / 2)
# shank: a flat arm in the blade's mid plane running from the blade's pole-side edge in to a pivot eye
Rm = 0.5 * (R_o + R_i)
p0 = pt(Rm, lo + math.radians(1.0))
hub = (7.0, 7.0)
dx, dz = p0[0] - hub[0], p0[1] - hub[1]
L = math.hypot(dx, dz)
ang = math.degrees(math.atan2(dz, dx))
arm = (cq.Workplane("XY").box(L, v("arm_t"), v("arm_w")).translate((L / 2, 0, 0))
       .rotate((0, 0, 0), (0, 1, 0), -ang).translate((hub[0], 0, hub[1])))
eye = (cq.Workplane("XZ").center(*hub).circle(v("hub_od") / 2).extrude(v("arm_t") / 2, both=True))
body = blade.union(arm).union(eye)
body = body.cut(cq.Workplane("XZ").center(*hub).circle(v("hub_id") / 2).extrude(10, both=True))
shape = body
assert len(shape.solids().vals()) == 1, len(shape.solids().vals())

part = Part(
    slug="endocon-weber-kp-endocupcut-17-4ph-acetabular-cup-extraction-blade",
    name="endoCupcut 17-4PH acetabular cup extraction blade (Endocon / Weber-KP), 54 mm size",
    catalog_id="endocon-weber-kp-endocupcut-17-4ph-acetabular-cup-extraction-blade", material="17-4PH",
    process="LPBF (DMLM)",
    grade="D",
    grade_reason="S1 states the blades are 17-4PH, printed on a Concept Laser Mlab, and sized 44 to 72 mm to match the "
                 "cup diameter; it gives no drawing or thickness. Everything else is estimated: the 54 mm size is one "
                 "representative pick, the 1.5 mm thickness, the 50 deg arc, the band position and the shank and "
                 "pivot eye are plausible guesses. Envelope and class only: D.",
    sources=S, dims=d,
    plausible=["a thin spherical-shell segment following the inside of a 54 mm cup, with a bevel on the cutting edge",
               "a flat shank to a pivot eye on the instrument's central head (the true mount is not shown in S1)",
               "a single 50 deg blade segment"],
    pins_down=["blade size range 44 to 72 mm following the cup diameter (S1)", "17-4PH by LPBF (S1, S2)"],
    still_guessed=["the blade's thickness, arc, band height and cutting-edge form", "how the blade mounts on the head",
                   "tooth or serration detail on the edge"],
    min_wall=v("blade_t"), min_hole=v("hub_id"), section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.7),
    role="Interchangeable cutting blade of a revision-hip instrument: it follows the outer rim of a well-fixed "
         "cementless acetabular cup so the surgeon can cut the bone-implant interface and lift the cup out (S1).",
    method="""
1. S1 gives the size range (blades for cups of 44 to 72 mm), the material and the printer; no geometry. One size,
   54 mm, is built.
2. The blade is a 1.5 mm thick spherical shell segment (outer radius 26.5 mm for a 27 mm cup radius less 0.5 mm
   clearance), a band from 62 to 88 deg off the cup pole, spanning 50 deg of azimuth, made by revolving a 2D
   profile. The cutting edge is relieved on the inner side.
3. A flat 7 x 3 mm shank runs from the blade's pole-side edge to a 12 mm pivot eye with a 6 mm bore (est.).
""",
    section_suggestion="the whole blade, about 25 x 22 x 14 mm, full size on the D40 plate",
    print_note="""
The model is a 54 mm size blade segment; larger sizes scale the radius. It prints on the T3 or D40 plate with the
shell standing on its edge, which needs supports under the curve. The 1.5 mm shell is well above FT-1's wall limit;
the 6 mm eye bore is easy. 17-4PH is FT-1's likely stand-in material.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.15)
