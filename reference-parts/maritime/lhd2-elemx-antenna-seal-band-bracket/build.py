"""Antenna seal band bracket printed aboard USS Essex (LHD 2) on an ElemX in 4008 aluminum (2022). Grade D: only the name is
published, so this is a typical bracket that holds the ends of a seal clamp band to a mast: a base with two slots, a raised
saddle and a band slot. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Navy ship gets large metal printer (Stars and Stripes)", "Stars and Stripes", "2022-07-22", "https://www.stripes.com/theaters/asia_pacific/2022-07-22/navy-3d-printer-elemx-rimpac-6729038.html", "copyrighted, cited only", "USS Essex printed 4008 aluminum parts aboard on an ADDiTEC ElemX; lists the parts; no part photo"),
    Source("S2", "Navy ship gets large metal printer (Popular Science)", "Popular Science", "2022-07-22", "https://www.popsci.com/technology/navy-ship-gets-large-metal-printer/", "copyrighted, cited only", "the Navy spokesperson names the printed parts; no part photo"),
]
d = {
    "base_l": Dim(70.0, "est.", "+-20 mm"),
    "base_w": Dim(36.0, "est.", "+-10 mm"),
    "t": Dim(5.0, "est.", "+-1.5 mm"),
    "saddle_h": Dim(22.0, "est.: height of the saddle that carries the band", "+-8 mm"),
    "band_w": Dim(19.0, "est.: a 3/4 in stainless band clamp", "+-3 mm"),
    "band_t": Dim(1.2, "est.: band thickness; slot is 1.2 mm over this", "+-0.4 mm"),
    "slot_w": Dim(7.0, "est.: M6 mounting slots", "+-1 mm"),
    "slot_l": Dim(16.0, "est.", "+-4 mm"),
}
v = lambda k: float(d[k].value)
L, W, t, H = v("base_l"), v("base_w"), v("t"), v("saddle_h")
base = cq.Workplane("XY").box(L, W, t, centered=(True, True, False)).edges("|Z").fillet(5.0)
saddle = cq.Workplane("XY").box(24.0, W, H, centered=(True, True, False)).edges("|X and >Z").fillet(8.0)
body = base.union(saddle)
body = body.cut(cq.Workplane("XY").workplane(offset=H - 12).rect(30.0, v("band_w") + 0.5).extrude(v("band_t") + 1.2))  # band slot through the saddle (X-wise)
body = body.cut(cq.Workplane("YZ").workplane(offset=-20).center(0, H - 7).rect(v("band_w") + 0.5, v("band_t") + 1.2).extrude(40))
body = body.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints([(-L / 2 + 10, 0), (L / 2 - 10, 0)]).slot2D(v("slot_l"), v("slot_w"), 90).extrude(t + 2))
SHAPE = cq.Workplane("XY").add(body.val())
part = Part(
    slug="lhd2-elemx-antenna-seal-band-bracket", sources=S, dims=d,
    name="Antenna seal band bracket, USS Essex (LHD 2): 4008 aluminum on an ElemX (typical band saddle bracket, size est.)",
    catalog_id="lhd2-elemx-antenna-seal-band-bracket",
    material="AlSi10Mg",
    process="ADDiTEC ElemX liquid-metal printing (aluminum wire), aboard (S1, S2)",
    grade="D",
    grade_reason="the Navy's list names the part only; no photo, size or function is given, and the shape is a guess from the name.",
    plausible=["a slotted base, a saddle and a band slot", "70 x 36 mm base, 5 mm thick", "AlSi10Mg as the closest density key for 4008 aluminum"],
    pins_down=["an 'antenna seal band bracket' was among the parts printed aboard USS Essex (S2)"],
    still_guessed=["what it is and every dimension"],
    min_wall=5.0, min_hole=1.2,
    section_axis="y", section_at=0.0, view=(1, -1, 0.9),
    role="Bracket for a seal clamp band on an antenna (est. from the name).",
    method="Only the name is published. A saddle bracket stands in: a slotted base, a rounded saddle across it and a thin through-slot for the clamp band.",
    section_suggestion="the whole bracket (70 x 36 x 22 mm) is too tall for T3's 11 mm build; at full size laid on its side it is 70 x 22 mm by 36 mm, also too tall; print at 0.5x on T3",
    print_note="70 x 36 x 22 mm: 22 mm high, so 0.5x on T3 (11 mm) at full width, or a full-size half (11 mm tall) cut at the saddle's mid-height.",
    notes="Sketchy by design: only the name is known.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
