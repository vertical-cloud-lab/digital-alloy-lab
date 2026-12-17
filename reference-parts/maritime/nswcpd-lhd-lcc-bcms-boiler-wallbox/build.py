"""Boiler Combustion Monitoring System (BCMS) wallbox redesigned by NSWC Philadelphia Division for Inconel additive manufacturing,
for the six Wasp-class ships and USS Blue Ridge (LCC 19), June 2026. The wallbox passes a furnace camera lens tube and an
inspection light into a conventional (non-nuclear) steam boiler, and the redesign widens the cooling-air gap. Grade D: no photo or
size is published, so this is a typical wallbox with a mounting plate, an air plenum, a lens tube sleeve and a light tube. Issue
574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "NSWCPD engineers use additive manufacturing to modernize boiler monitoring system", "NAVSEA (NSWC Philadelphia Division)", "2026-06-11",
           "https://www.navsea.navy.mil/Media/News/Article-View/Article/4515044/nswcpd-engineers-use-additive-manufacturing-to-modernize-boiler-monitoring-syst/",
           "US-gov public domain", "wallbox function, ships, carbon steel to Inconel, wider cooling-air gap; text only"),
]
d = {
    "plate_w": Dim(220.0, "est.: mounting plate on the boiler casing", "+-40 mm"),
    "plate_h": Dim(180.0, "est.", "+-40 mm"),
    "plate_t": Dim(8.0, "est.", "+-3 mm"),
    "box_w": Dim(130.0, "est.: air plenum box behind the plate", "+-30 mm"),
    "box_h": Dim(130.0, "est.", "+-30 mm"),
    "box_d": Dim(90.0, "est.: plenum depth", "+-25 mm"),
    "wall": Dim(3.0, "est.: thin Inconel AM walls", "+-1 mm"),
    "lens_bore": Dim(50.0, "est.: furnace camera lens tube passes through", "+-12 mm"),
    "lens_sleeve": Dim(80.0, "est.: sleeve bore in the plate, leaving a cooling-air annulus; S1 says the redesign widens this gap", "+-15 mm"),
    "light_bore": Dim(26.0, "est.: inspection light tube", "+-6 mm"),
    "light_sleeve": Dim(40.0, "est.", "+-8 mm"),
    "air_port": Dim(32.0, "est.: cooling-air inlet nipple", "+-8 mm"),
    "tube_len": Dim(150.0, "est.: sleeve length into the furnace wall", "+-40 mm"),
    "bolt_d": Dim(11.0, "est.: mounting bolt clearance", "+-2 mm"),
}
v = lambda k: float(d[k].value)
pw, ph, pt = v("plate_w"), v("plate_h"), v("plate_t")
bw, bh, bd, w = v("box_w"), v("box_h"), v("box_d"), v("wall")
L = v("tube_len")
plate = cq.Workplane("XY").box(pw, ph, pt, centered=(True, True, False))
box = cq.Workplane("XY").workplane(offset=pt).rect(bw, bh).extrude(bd)
body = plate.union(box)
# sleeves into the furnace side (z < 0): lens sleeve at left, light sleeve at right
lx, rx = -30.0, 40.0
sl_l = cq.Workplane("XY").workplane(offset=-L).center(lx, 0).circle(v("lens_sleeve") / 2 + w).extrude(L + pt)
sl_r = cq.Workplane("XY").workplane(offset=-L * 0.7).center(rx, 0).circle(v("light_sleeve") / 2 + w).extrude(L * 0.7 + pt)
body = body.union(sl_l).union(sl_r)
nip = cq.Workplane("XZ").workplane(offset=-bh / 2).center(0, pt + bd / 2).circle(v("air_port") / 2 + w).extrude(-30)
body = body.union(nip)
# hollow the plenum and cut the sleeves' bores through the plate (annular gap round the lens tube)
body = body.cut(cq.Workplane("XY").workplane(offset=pt + w).rect(bw - 2 * w, bh - 2 * w).extrude(bd - 2 * w))
body = body.cut(cq.Workplane("XY").workplane(offset=-L - 1).center(lx, 0).circle(v("lens_sleeve") / 2).extrude(L + pt + 1 + w + 1))
body = body.cut(cq.Workplane("XY").workplane(offset=-L * 0.7 - 1).center(rx, 0).circle(v("light_sleeve") / 2).extrude(L * 0.7 + pt + 1 + w + 1))
body = body.cut(cq.Workplane("XZ").workplane(offset=-bh / 2 - 1).center(0, pt + bd / 2).circle(v("air_port") / 2).extrude(-bh / 2 - 31 + 30))
# lens tube and light tube (separate thin sleeves, fused to the back wall of the plenum), bores through the back wall
tz0, tz1 = -L, pt + bd
lt = cq.Workplane("XY").workplane(offset=tz0 - 0).center(lx, 0).circle(v("lens_bore") / 2 + w).extrude(tz1 - tz0)
lt = lt.cut(cq.Workplane("XY").workplane(offset=tz0 - 1).center(lx, 0).circle(v("lens_bore") / 2).extrude(tz1 - tz0 + 2))
gt = cq.Workplane("XY").workplane(offset=-L * 0.7).center(rx, 0).circle(v("light_bore") / 2 + w).extrude(pt + bd + L * 0.7)
gt = gt.cut(cq.Workplane("XY").workplane(offset=-L * 0.7 - 1).center(rx, 0).circle(v("light_bore") / 2).extrude(pt + bd + L * 0.7 + 2))
back = cq.Workplane("XY").workplane(offset=pt + bd - w).rect(bw, bh).extrude(w)  # back wall of the plenum
back = back.cut(cq.Workplane("XY").center(lx, 0).circle(v("lens_bore") / 2).extrude(1000, both=True)).cut(
    cq.Workplane("XY").center(rx, 0).circle(v("light_bore") / 2).extrude(1000, both=True))
body = body.union(back).union(lt).union(gt)
bx, by = pw / 2 - 14, ph / 2 - 14
body = body.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints([(sx * bx, sy * by) for sx in (-1, 1) for sy in (-1, 1)]).circle(v("bolt_d") / 2).extrude(pt + 2))
SHAPE = cq.Workplane("XY").add(body.val())
part = Part(
    slug="nswcpd-lhd-lcc-bcms-boiler-wallbox", sources=S, dims=d,
    name="Boiler combustion monitoring system wallbox (Wasp class and USS Blue Ridge): Inconel, wider cooling-air gap (typical wallbox, size est.)",
    catalog_id="nswcpd-lhd-lcc-bcms-boiler-wallbox",
    material="IN625",
    process="Additive manufacturing (process not stated), S1",
    grade="D",
    grade_reason="S1 describes the function (a path for a furnace camera lens tube and an inspection light, protected by cooling air), the alloy "
                 "family (Inconel) and the wider cooling gap, but gives no photo or dimension; every dimension is an estimate.",
    plausible=["220 x 180 mm mounting plate with four bolts", "a thin-walled air plenum behind the plate with a cooling-air inlet", "lens and light sleeves into the furnace with an air annulus around the lens tube",
               "IN625 as the Inconel (S1 does not say which)"],
    pins_down=["wallbox passes a furnace camera lens tube and an inspection light while camera and light stay outside (S1)",
               "redesigned in Inconel from carbon steel, with a larger cooling-air gap (S1)", "six Wasp-class ships and USS Blue Ridge, conventional steam boilers (S1)"],
    still_guessed=["every dimension and the layout", "Inconel grade and the AM process", "how cooling air enters and leaves"],
    min_wall=3.0, min_hole=26.0,
    section_axis="y", section_at=0.4, view=(1, -1.2, -0.7),
    role="Furnace-wall fitting of the boiler combustion monitoring system on a conventional steam propulsion boiler (S1); not a nuclear plant.",
    method="Only the function is published. A wallbox stands in: a mounting plate, a thin-walled air plenum behind it, a camera lens tube and an "
           "inspection-light tube, each in a sleeve into the furnace wall with an annulus of cooling air around it; 3 mm walls.",
    section_suggestion="the whole wallbox (220 x 185 x 248 mm) is too big for FT-1; a full-size 100 x 45 mm slice through the plate, plenum wall and the lens sleeve's cooling annulus, 11 mm thick, fits T3",
    print_note="About 220 x 185 x 248 mm: only a full-size slice fits FT-1. Print a slice through the lens sleeve, its tube and the plenum wall in "
               "IN718/IN625-like alloy to test 3 mm walls and the annular cooling gap (the feature S1 says was redesigned).",
    notes="A placeholder until a photo or drawing appears. Individuals named in S1 are omitted.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.3, angtol=0.3)
