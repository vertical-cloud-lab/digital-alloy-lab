"""Sound-powered phone cap printed in aluminum aboard USS San Diego (LPD 22) on an ADDiTEC ElemX (photographed 18 January 2024).
Grade C: DVIDS image 8360265 (US Navy, public domain) shows a sailor holding the cap; the outline (a round dish with a scalloped
rim of 11 lobes and a central boss) is read from it, and the size is scaled from the sailor's finger width. The wall and
rim height are estimates. Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "3D printing creates new possibilities onboard USS San Diego (LPD 22)", "US Navy via DVIDS", "2024-04-04",
           "https://www.dvidshub.net/news/469181/3d-printing-creates-new-possibilities-onboard-uss-san-diego", "US-gov public domain",
           "the ElemX printer and the aluminum parts printed aboard (phone cap, test fitting, toggle pins, nozzle covers)"),
    Source("S2", "Sailor shows an aluminum sound-powered phone cap (DVIDS image 8360265)", "US Navy via DVIDS", "2024-01-18",
           "https://www.dvidshub.net/image/8360265/3d-printing-creates-new-possibilities-onboard-uss-san-diego-lpd-22", "US-gov public domain",
           "the cap in a hand: scalloped rim of 11 lobes, a recessed face and a central round boss; also images 8360266 and 8360268"),
]
# Scale (S2, 1000 px-wide copy): the cap spans about 165 px across; the index and middle fingers beside it are 52-60 px wide,
# taken as 17-18 mm, so about 0.31 mm/px and the cap is about 51 mm across (+-8 mm). Boss about 48 px = 15 mm.
d = {
    "dia": Dim(51.0, "S2 photo: about 165 px at about 0.31 mm/px (finger widths of 52-60 px taken as 17-18 mm)", "+-8 mm"),
    "lobes": Dim(11, "S2 photo: lobes counted around the rim", "+-1", unit="-"),
    "lobe_r": Dim(2.6, "S2 photo: lobe radius about 8 px", "+-1 mm"),
    "height": Dim(10.0, "est.: rim height, from the perspective of the tilted cap in S2", "+-3 mm"),
    "wall": Dim(2.5, "est.: rim wall", "+-1 mm"),
    "floor": Dim(2.5, "est.: closed face thickness", "+-1 mm"),
    "boss_d": Dim(15.0, "S2 photo: boss about 48 px at 0.31 mm/px", "+-3 mm"),
    "boss_h": Dim(5.0, "S2 photo: boss stands about as tall as half the rim; est.", "+-2 mm"),
}
v = lambda k: float(d[k].value)
R, n, lr = v("dia") / 2, int(v("lobes")), v("lobe_r")
# base disc; lobes are bumps on the rim, the cap is open toward +Z in S2 (inside shown), floor at z = 0
outer = cq.Workplane("XY").circle(R - lr * 0.4).extrude(v("height"))
for i in range(n):
    a = 2 * math.pi * i / n
    outer = outer.union(cq.Workplane("XY").center((R - lr) * math.cos(a), (R - lr) * math.sin(a)).circle(lr).extrude(v("height")))
cap = outer.cut(cq.Workplane("XY").workplane(offset=v("floor")).circle(R - lr * 0.4 - v("wall")).extrude(v("height")))
cap = cap.union(cq.Workplane("XY").workplane(offset=v("floor") - 0.1).circle(v("boss_d") / 2).extrude(v("boss_h") + 0.1))
SHAPE = cq.Workplane("XY").add(cap.val())
part = Part(
    slug="lpd22-elemx-sound-powered-phone-cap", sources=S, dims=d,
    name="Sound-powered phone cap, USS San Diego (LPD 22): aluminum on an ElemX (scalloped round cap, size from a photo)",
    catalog_id="lpd22-elemx-sound-powered-phone-cap",
    material="AlSi10Mg",
    process="ADDiTEC ElemX liquid-metal printing (aluminum wire), aboard (S1)",
    grade="C",
    grade_reason="the outline and features are read from the sailor's photo (S2); the size is scaled from finger widths (+-15 %); wall and rim height are estimates.",
    plausible=["rim wall 2.5 mm and floor 2.5 mm", "rim height 10 mm", "AlSi10Mg as the density key: S2 says only aluminum; the ElemX printers aboard other ships use 4008 (Al-Si-Mg) wire, closest to AlSi10Mg in the key list"],
    pins_down=["a round cap with a scalloped rim of about 11 lobes, a recessed face and a central boss (S2)", "printed in aluminum aboard USS San Diego (S1, S2)"],
    still_guessed=["rim height and wall", "absolute diameter (+-8 mm)", "alloy"],
    min_wall=2.5, min_hole=3.0,
    section_axis="y", section_at=0.0, view=(0.6, -1, 1.0),
    role="Protective cap for a sound-powered telephone jack or outlet (est. from the name).",
    method="S2's photo shows the cap held up: a circular dish with a scalloped rim (11 lobes), a flat recessed face and a central round boss. "
           "Fingers 52-60 px wide read as 17-18 mm give about 0.31 mm/px, so the cap is about 165 px, 51 mm across. The rim height and walls are estimated.",
    section_suggestion="the whole cap (50 x 51 x 10 mm) is just wider than T3 allows (47 mm usable), so print it at 0.93x on T3, or a full-size 11 mm-tall half",
    print_note="50 x 51 x 10 mm: the 10 mm height fits T3, but the 51 mm width is over T3's 47 mm usable depth, so print it at 0.93x on T3 (or the half cap at full size) with the rim up and the boss inside.",
    notes="Three DVIDS photos of the same cap exist (8360265, 8360266, 8360268). Captions date them 2023-01-18; VIRIN and Date Taken say 2024-01-18.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.03, angtol=0.15)
