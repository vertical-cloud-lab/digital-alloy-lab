"""Para-athlete gym training attachment, EBM titanium (HPSNZ and Zenith Tecnica). Reconstruction for
digital-alloy-lab issue 580. The press sources give no dimensions or shape, so this is a PLACEHOLDER terminal device
(socket disk, stem and open hook for a barbell), not a copy of the real part. Grade D.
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
    Source('S1', 'Kiwi companies build 3D printed training prosthetics for female para athletes',
           '3DPrint.com', '2019-04-10',
           'https://3dprint.com/240973/kiwi-companies-build-3d-printed-training-prosthetics-for-female-para-athletes/', 'copyrighted',
           'maker, process, machines, purpose; photos; process and machines used; nothing on shape'),
    Source('S2', 'Zenith Tecnica and HPSNZ collaborate on AM equipment for para athletes',
           'Metal AM magazine', '2019-04-12',
           'https://www.metal-am.com/zenith-tecnica-and-hpsnz-collaborate-on-am-equipment-for-para-athletes/', 'copyrighted',
           'read on 2026-12-18 in the Wayback copy of 2025-10-14: EBAM titanium prosthetics for two para athletes, for training'),
]
d = {
    "bar_d": Dim(25.0, "est.: women's Olympic barbell grip diameter (25 mm); S1 gives no bar, no size", "+-3 mm"),
    "disk_d": Dim(50.0, "est.: socket-adapter disk diameter", "+-10 mm"),
    "disk_t": Dim(6.0, "est.: disk thickness", "+-2 mm"),
    "stud_d": Dim(12.0, "est.: threaded stud (socket attachment), shown as a plain cylinder", "+-3 mm"),
    "stud_l": Dim(12.0, "est.: stud length", "+-4 mm"),
    "stem_d": Dim(20.0, "est.: stem diameter", "+-4 mm"),
    "stem_l": Dim(36.0, "est.: stem length", "+-10 mm"),
    "hook_wall": Dim(8.0, "est.: hook radial wall (C ring)", "+-2 mm"),
    "hook_w": Dim(25.0, "est.: hook width along the bar", "+-5 mm"),
    "bolt_d": Dim(4.5, "est.: four socket bolt holes on a 34 mm circle", "+-0.5 mm"),
}
v = lambda k: float(d[k].value)

Dt, Tt = v("disk_d"), v("disk_t")
disk = cq.Workplane("XY").circle(Dt / 2).extrude(Tt)
stud = cq.Workplane("XY").circle(v("stud_d") / 2).extrude(v("stud_l") + 0.2).translate((0, 0, -v("stud_l")))
zs = Tt + v("stem_l")
stem = cq.Workplane("XY").circle(v("stem_d") / 2).extrude(v("stem_l") + 0.4).translate((0, 0, Tt - 0.2))
Ri = v("bar_d") / 2 + 1.0                    # 1 mm radial clearance around the bar
Ro = Ri + v("hook_wall")
zc = zs - 3.0 + Ro                          # ring bottom overlaps the stem by 3 mm
ring = cq.Workplane("XZ").center(0, zc).circle(Ro).circle(Ri).extrude(v("hook_w") / 2, both=True)
gap = 26.0                                  # opening toward +X, wider than the bar so the hook can be dropped on
ring = ring.cut(cq.Workplane("XY").box(Ro + 3.0, v("hook_w") + 2.0, gap).translate((Ro / 2 + 1.5, 0, zc)))
body = disk.union(stud).union(stem).union(ring)
for k in range(4):
    a = math.radians(45 + 90 * k)
    body = body.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(v("bolt_d") / 2, Tt + 2, cq.Vector(17 * math.cos(a), 17 * math.sin(a), -1.0))))
shape = body
assert len(shape.solids().vals()) == 1, len(shape.solids().vals())

part = Part(
    slug="zenith-tecnica-hpsnz-ebm-titanium-para-athlete-gym-training-attachment",
    name="Para-athlete gym training attachment, EBM titanium (HPSNZ / Zenith Tecnica), placeholder hook terminal",
    catalog_id="zenith-tecnica-hpsnz-ebm-titanium-para-athlete-gym-training-attachment", material="Ti-6Al-4V",
    process="EBM",
    grade="D",
    grade_reason="S1 and S2 state only that the attachment is EBM titanium (Arcam Q10plus and Q20plus) for upper-limb "
                 "gym training; there are no dimensions and no shape. This is a placeholder: a socket-adapter disk "
                 "with a stud, a stem and an open hook for a 25 mm barbell grip, all estimated. It is not a copy of "
                 "the real device: D. The alloy grade is not stated (Ti-6Al-4V is an estimate).",
    sources=S, dims=d,
    plausible=["the whole form: a disk with stud, a stem and a sideways-open C hook",
               "a 25 mm bar and a 27 mm hook bore", "four socket bolt holes on a 34 mm circle"],
    pins_down=["EBM titanium on Arcam Q10plus and Q20plus (S1)", "a one-off gym-training attachment for para-athletes (S1, S2)"],
    still_guessed=["the whole geometry, which S1 and S2 do not give", "what it holds: a bar, a handle or a strap",
                   "the alloy grade"],
    min_wall=v("hook_wall"), min_hole=v("bolt_d"), section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.7),
    role="Terminal attachment of an upper-limb training prosthesis that lets the athlete hold and load gym equipment "
         "with a fuller range of movement than off-the-shelf devices (S1).",
    method="""
1. S1 and S2 give no dimensions or shape. The model is a placeholder terminal device.
2. A 50 x 6 mm socket-adapter disk carries a 12 x 12 mm stud on the socket side and four 4.5 mm bolt holes.
3. A 20 mm stem rises 36 mm from the disk to a C-shaped hook (27 mm bore for a 25 mm bar, 8 mm wall, 25 mm wide)
   that opens sideways through a 26 mm gap.
""",
    section_suggestion="the whole placeholder, about 50 x 50 x 94 mm; print the 6 mm disk with stem root on the D40 plate",
    print_note="""
This is a D-grade placeholder, so only its generic features test the printer: 8 mm walls, 4.5 mm holes, a 27 mm
bore. The hook's inner ring is an overhang when the stem is vertical, so print with the ring axis vertical.
At 50 x 50 x 94 mm it does not fit FT-1's beds whole; print a scaled copy.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.15)
