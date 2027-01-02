"""Small valve handwheel printed aboard USS Essex (LHD 2) on its ADDiTEC ElemX liquid-metal printer in 4008 aluminum (2022). Grade D:
no photo of the part is published (a DVIDS and web search found none), so this is a typical 4-spoke 100 mm handwheel for a small
hydraulic valve. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
from marine_shapes import handwheel  # noqa: E402

S = [
    Source("S1", "Navy ship gets large metal printer (Stars and Stripes)", "Stars and Stripes", "2022-07-22", "https://www.stripes.com/theaters/asia_pacific/2022-07-22/navy-3d-printer-elemx-rimpac-6729038.html", "copyrighted, cited only", "USS Essex printed 4008 aluminum parts aboard on an ADDiTEC ElemX; lists the parts; no part photo"),
    Source("S2", "Navy ship gets large metal printer (Popular Science)", "Popular Science", "2022-07-22", "https://www.popsci.com/technology/navy-ship-gets-large-metal-printer/", "copyrighted, cited only", "the Navy spokesperson names the printed parts; no part photo"),
]
d = {
    "dia": Dim(100.0, "est.: small hydraulic valve handwheel (S1: 'small hydraulic valve hand wheels'); no size given", "+-25 mm"),
    "rim": Dim(9.0, "est.", "+-2 mm"),
    "spokes": Dim(4, "est.", "3-6", unit="-"),
    "hub_d": Dim(26.0, "est.", "+-5 mm"),
    "hub_h": Dim(22.0, "est.", "+-5 mm"),
    "bore": Dim(10.0, "est.: stem bore", "+-2 mm"),
    "dish": Dim(3.0, "est.", "+-3 mm"),
    "spoke_w": Dim(8.0, "est.", "+-2 mm"),
}
v = lambda k: float(d[k].value)
SHAPE = handwheel(v("dia"), v("rim"), int(v("spokes")), v("hub_d"), v("hub_h"), bore_d=v("bore"), dish=v("dish"), spoke_w=v("spoke_w"))
part = Part(
    slug="lhd2-elemx-common-valve-handwheel", sources=S, dims=d,
    name="Small valve handwheel, USS Essex (LHD 2): 4008 aluminum on an ElemX (typical 100 mm four-spoke handwheel)",
    catalog_id="lhd2-elemx-common-valve-handwheel",
    material="AlSi10Mg",
    process="ADDiTEC ElemX liquid-metal printing (aluminum wire), aboard (S1, S2)",
    grade="D",
    grade_reason="S1 and S2 name the part ('small hydraulic valve hand wheels', 'common valve hand wheels') and the 4008 aluminum but show none and give no size.",
    plausible=["100 mm, four spokes, 9 mm rim", "10 mm stem bore", "AlSi10Mg as the closest density key for 4008 aluminum (an Al-Si-Mg alloy)"],
    pins_down=["small hydraulic valve handwheels printed in aluminum aboard USS Essex (S1, S2)"],
    still_guessed=["every dimension and the style"],
    min_wall=8.0, min_hole=10.0,
    section_axis="y", section_at=0.4, view=(1, -1, 0.9),
    role="Manual handwheel of a small hydraulic valve aboard an amphibious assault ship.",
    method="No photo or size is published. A typical handwheel stands in: a round rim, four flat spokes, a dished rim and a hub with a stem bore.",
    section_suggestion="the whole wheel (100 x 100 x 22 mm) is too big for T3's height; a full-size half spoke and rim sector, 11 mm tall, fits T3",
    print_note="100 x 100 x 22 mm: too tall for T3 (11 mm). Print at about 0.47x on T3, or a full-size half sector.",
    notes="Cheap printed handwheels are a typical shipboard first part. A DVIDS and web search for a photo found none.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
