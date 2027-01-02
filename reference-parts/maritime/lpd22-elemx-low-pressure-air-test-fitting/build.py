"""Low-pressure air test fitting (a quick-connect plug) printed in aluminum aboard USS San Diego (LPD 22) on an ElemX
(photographed 18 January 2024). Grade C: DVIDS images 8360263 and 8360267 (US Navy, public domain) show it beside the original
industrial interchange plug; the form (nose, groove, collar, hex body, thread stub) is read from image 8360267 and the size is
scaled from the original plug's 1/4 in NPT thread. Issue 574. Run with the CadQuery env: python build.py"""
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
           "aluminum parts printed aboard on an ElemX: phone cap, test fitting, toggle pins, nozzle covers"),
    Source("S2", "Sailor shows the printed aluminum air test fitting (DVIDS images 8360263, 8360264, 8360267)", "US Navy via DVIDS", "2024-01-18",
           "https://www.dvidshub.net/image/8360267/3d-printing-creates-new-possibilities-onboard-uss-san-diego-lpd-22", "US-gov public domain",
           "image 8360267: the printed fitting beside the original plug on a workbench; 8360263: held up in a hand"),
]
# Scale (S2 image 8360267, 1000 px wide): the original plug beside the printed one has a 1/4 in NPT male thread (13.7 mm
# outside diameter, standard) that reads 56 px wide, so 0.245 mm/px. Printed fitting: total length 195 px = 47.8 mm;
# nose 50 px wide (12.2 mm) and 57 px long (14 mm); a groove; collar 66 px wide (16.2 mm); hex body; thread stub 56 px wide.
d = {
    "length": Dim(47.8, "S2 image 8360267: 195 px at 0.245 mm/px (original plug's 1/4 in NPT thread, 56 px = 13.7 mm, as the scale)", "+-3 mm"),
    "nose_d": Dim(12.2, "S2 image 8360267: 50 px at 0.245 mm/px", "+-1 mm"),
    "nose_len": Dim(14.0, "S2 image 8360267: 57 px at 0.245 mm/px", "+-1.5 mm"),
    "groove_d": Dim(10.2, "S2 image 8360267: groove about 40 px", "+-1 mm"),
    "groove_len": Dim(2.5, "S2 image 8360267", "+-1 mm"),
    "collar_d": Dim(14.5, "S2 image 8360267: collar about 60 px", "+-1 mm"),
    "collar_len": Dim(4.0, "S2 image 8360267", "+-1 mm"),
    "hex_af": Dim(15.9, "S2 image 8360267: hex body about 65 px wide across corners", "+-1.5 mm"),
    "hex_len": Dim(11.0, "S2 image 8360267: about 45 px", "+-1.5 mm"),
    "thread_d": Dim(13.7, "S2 image 8360267: 1/4 in NPT OD, standard (the printed stub is plain, to be tapped or threaded)", "+-0.5 mm"),
    "bore": Dim(6.0, "est.: air passage of a 1/4 in interchange plug", "+-1.5 mm"),
}
v = lambda k: float(d[k].value)
z = 0.0
# built along +Z from the thread end
thread_len = v("length") - v("nose_len") - v("groove_len") - v("collar_len") - v("hex_len")
body = cq.Workplane("XY").circle(v("thread_d") / 2).extrude(thread_len)
z = thread_len
body = body.union(cq.Workplane("XY").workplane(offset=z).polygon(6, v("hex_af")).extrude(v("hex_len")))
z += v("hex_len")
body = body.union(cq.Workplane("XY").workplane(offset=z).circle(v("collar_d") / 2).extrude(v("collar_len")))
z += v("collar_len")
body = body.union(cq.Workplane("XY").workplane(offset=z).circle(v("groove_d") / 2).extrude(v("groove_len")))
z += v("groove_len")
body = body.union(cq.Workplane("XY").workplane(offset=z).circle(v("nose_d") / 2).extrude(v("nose_len")))
body = body.cut(cq.Workplane("XY").workplane(offset=-1).circle(v("bore") / 2).extrude(v("length") + 2))
SHAPE = cq.Workplane("XY").add(body.val())
part = Part(
    slug="lpd22-elemx-low-pressure-air-test-fitting", sources=S, dims=d,
    name="Low-pressure air test fitting, USS San Diego (LPD 22): aluminum quick-connect plug printed on an ElemX (size from a photo)",
    catalog_id="lpd22-elemx-low-pressure-air-test-fitting",
    material="AlSi10Mg",
    process="ADDiTEC ElemX liquid-metal printing (aluminum wire), aboard (S1)",
    grade="C",
    grade_reason="the form is read from the DVIDS bench photo (S2) and the size scaled from the original plug's standard 1/4 in NPT thread beside it (about +-10 %); the bore is an estimate.",
    plausible=["a 6 mm through bore", "a plain stub in place of the original's thread", "AlSi10Mg as the density key: S2 says only aluminum; the ElemX printers aboard other ships use 4008 (Al-Si-Mg) wire, closest to AlSi10Mg in the key list"],
    pins_down=["a plug-style air fitting, nose, groove, collar, hex and thread stub, about 48 mm long, printed in aluminum aboard USS San Diego (S2)"],
    still_guessed=["the bore", "whether the thread is printed", "alloy"],
    min_wall=3.0, min_hole=6.0,
    section_axis="y", section_at=0.0, view=(1, -1, 0.6),
    role="Test fitting of a low-pressure air system, a copy of an industrial interchange quick-connect plug (S2).",
    method="S2's bench photo shows the printed plug beside the original. A 1/4 in NPT thread (13.7 mm) reads 56 px, so 0.245 mm/px; the printed plug is 195 px long. "
           "A revolved profile of nose, groove, collar and hex body matches its bands, with a plain stub for the thread and a 6 mm bore.",
    section_suggestion="the whole fitting (48 x 16 x 14.5 mm) is 48 mm tall standing, over FT-1's 11-15 mm builds; print its nose, groove and collar end (first 14 mm) at full size on D40",
    print_note="47.8 x 15.9 x 14.5 mm: too tall to stand on D40 (15 mm build) and, lying down, 16 mm over T3's 11 mm. Print it at 0.76x on T3 lying down, or the end 14 mm (nose, groove, collar) at full size on D40.",
    notes="Toggle pins and flush deck nozzle covers printed aboard too (S1) are not shown, so they have no rows.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.03, angtol=0.15)
