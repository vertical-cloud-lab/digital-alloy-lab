"""Fire hose spanner wrench printed aboard USS Essex (LHD 2) on an ElemX in 4008 aluminum (2022). Grade D: no photo is published;
this is a typical universal fire hose spanner (flat handle, curved head with a hook and a pin to engage coupling lugs). Issue 574.
Run with the CadQuery env: python build.py"""
import sys, math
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
    "handle_len": Dim(180.0, "est.: typical universal hose spanner is about 250 mm; shortened for the printer", "+-40 mm"),
    "handle_w": Dim(24.0, "est.", "+-6 mm"),
    "t": Dim(7.0, "est.", "+-2 mm"),
    "head_ri": Dim(30.0, "est.: inner radius of the hooked head over a hose coupling lug ring", "+-6 mm"),
    "head_ro": Dim(42.0, "est.", "+-6 mm"),
    "head_arc": Dim(150.0, "est.: head sweep", "+-30 deg", unit="deg"),
    "pin_d": Dim(7.0, "est.: lug pin diameter", "+-2 mm"),
    "pin_h": Dim(9.0, "est.", "+-3 mm"),
}
v = lambda k: float(d[k].value)
t, ri, ro = v("t"), v("head_ri"), v("head_ro")
arc = math.radians(v("head_arc"))
# head: a ring sector centered at the origin, opening toward +Y; handle runs along +Y from the ring's outer top
pts = [(ro * math.cos(a), ro * math.sin(a)) for a in [(-arc / 2 + math.pi / 2 + i * arc / 20) for i in range(21)]]
pts += [(ri * math.cos(a), ri * math.sin(a)) for a in [(arc / 2 + math.pi / 2 - i * arc / 20) for i in range(21)]]
head = cq.Workplane("XY").polyline(pts).close().extrude(t)
handle = cq.Workplane("XY").center(0, ro - 4 + v("handle_len") / 2).rect(v("handle_w"), v("handle_len")).extrude(t).edges("|Z").fillet(5.0)
body = head.union(handle)
# a pin standing up from each end of the head (engages the coupling lugs) and a hanging hole at the handle end
for sgn in (-1, 1):
    a = math.pi / 2 + sgn * (arc / 2 - math.radians(12))
    r = (ri + ro) / 2
    body = body.union(cq.Workplane("XY").workplane(offset=t).center(r * math.cos(a), r * math.sin(a)).circle(v("pin_d") / 2).extrude(v("pin_h")))
body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(0, ro - 4 + v("handle_len") - 12).circle(5.0).extrude(t + 2))
SHAPE = cq.Workplane("XY").add(body.val())
part = Part(
    slug="lhd2-elemx-fire-hose-spanner-wrench", sources=S, dims=d,
    name="Fire hose spanner wrench, USS Essex (LHD 2): 4008 aluminum on an ElemX (typical universal hose spanner, size est.)",
    catalog_id="lhd2-elemx-fire-hose-spanner-wrench",
    material="AlSi10Mg",
    process="ADDiTEC ElemX liquid-metal printing (aluminum wire), aboard (S1, S2)",
    grade="D",
    grade_reason="S1 and S2 list the tool only; no photo or size. The model is a typical universal spanner shape with every dimension estimated.",
    plausible=["a curved head with two lug pins and a flat handle", "180 mm length, 7 mm thickness", "AlSi10Mg as the closest density key for 4008 aluminum"],
    pins_down=["a fire hose spanner wrench was among the metal parts printed aboard USS Essex (S1, S2)"],
    still_guessed=["its shape and size"],
    min_wall=7.0, min_hole=10.0,
    section_axis="z", section_at=3.5, view=(0.3, -1, 1.2),
    role="Hand tool for tightening and loosening fire hose couplings (a tool, not an installed component).",
    method="No photo or size is published. A typical spanner stands in: a flat handle with a hanging hole and a curved head carrying two pins for the coupling lugs.",
    section_suggestion="the whole wrench (about 81 x 210 x 16 mm) is too long for T3's 112 x 51; the head and the first 60 mm of handle, full size, 81 x 80 mm laid flat (7 mm high, without pins) fits T3",
    print_note="About 84 x 230 x 16 mm: too long for FT-1 flat (T3 is 112 x 51), and with its pins 16 mm tall (T3 allows 11 mm). Print the head and 30 mm of handle laid flat without pins "
               "(about 81 x 75 x 7 mm) at full size, or the whole tool at about 0.51x on T3.",
    notes="A typical tool shape; there is no published photo.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
