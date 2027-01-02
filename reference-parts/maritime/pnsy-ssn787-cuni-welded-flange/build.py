"""First additively manufactured copper-nickel flange welded at a public shipyard (Portsmouth Naval Shipyard), installed
aboard USS Washington (SSN 787) on 18 March 2026. Grade D: the release names the part and the weld qualification but gives
no photo, size, pressure class or system, so this is a typical NPS 4 Class 150 weld-neck flange for a seawater piping run,
every dimension from the ASME B16.5 table or an estimate. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
from marine_shapes import ASME_B16_5_CL150, PIPE_OD, weld_neck_flange  # noqa: E402

S = [
    Source("S1", "PNSY welds first-ever metal 3D-printed submarine component", "Portsmouth Naval Shipyard via DVIDS", "2026-03-19",
           "https://www.dvidshub.net/news/560961/pnsy-welds-first-ever-metal-3d-printed-submarine-component", "US-gov public domain",
           "the part (additively manufactured copper-nickel flange), the weld qualification, installation date; DVIDS image 9574668 shows only the submarine in dry dock"),
    Source("S2", "Navy removes bureaucratic barriers to accelerate 3D printing and sub production", "US Navy (navy.mil)", "2026-08-21",
           "https://www.navy.mil/Press-Office/Press-Releases/display-pressreleases/Article/4580193/navy-removes-bureaucratic-barriers-to-accelerate-3d-printing-and-accelerate-sub/",
           "US-gov public domain", "printed metal parts in service aboard USS Washington; no geometry"),
    Source("S3", "ASME B16.5 Class 150 flange table and ASME B36.10 pipe OD (standard tables, as coded in _lib/marine_shapes.py)", "ASME", "n/a",
           "https://www.asme.org/codes-standards/find-codes-standards/b16-5-pipe-flanges-flanged-fittings-nps-1-2-through-nps-24-metric-inch-standard",
           "copyrighted, cited only", "flange OD, thickness, bolt circle, bolts and holes for NPS 4; pipe OD 114.3 mm"),
]
fl = ASME_B16_5_CL150[4.0]
d = {
    "nps": Dim(4.0, "est.: typical seawater branch size; S1 gives no size", "NPS 2-8", unit="in"),
    "od": Dim(fl[0], "S3 ASME B16.5 Cl 150, NPS 4 (a standard, not S1)", "+-0 if the part follows B16.5"),
    "thick": Dim(fl[1], "S3 ASME B16.5 Cl 150, NPS 4", "+-0 if B16.5"),
    "bc": Dim(fl[2], "S3 ASME B16.5 Cl 150, NPS 4", "+-0 if B16.5"),
    "n_bolts": Dim(fl[3], "S3 ASME B16.5 Cl 150, NPS 4", "exact for the standard (the flange class is assumed)", unit="-"),
    "hole": Dim(fl[4], "S3 ASME B16.5 Cl 150, NPS 4", "+-0 if B16.5"),
    "neck_od": Dim(PIPE_OD[4.0], "S3 ASME B36.10 pipe OD, NPS 4", "+-0"),
    "bore": Dim(101.6, "est.: neck OD less two 6.35 mm walls (Sch 40-ish copper-nickel pipe)", "+-3 mm"),
    "hub_base": Dim(134.0, "est.: B16.5 weld-neck hub diameter at the flange for NPS 4 is about 135 mm", "+-4 mm"),
    "hub_len": Dim(46.0, "est.: B16.5 weld-neck length through hub for NPS 4 is about 70 mm overall (flange plus hub)", "+-6 mm"),
    "rf_d": Dim(157.2, "S3 ASME B16.5 raised face OD for NPS 4", "+-0"),
}
v = lambda k: float(d[k].value)
SHAPE = weld_neck_flange(v("od"), v("thick"), v("bc"), int(v("n_bolts")), v("hole"), v("bore"), v("hub_base"), v("hub_len"),
                         v("neck_od"), rf_d=v("rf_d"), rf_h=1.6)
part = Part(
    slug="pnsy-ssn787-cuni-welded-flange", sources=S, dims=d,
    name="Welded copper-nickel flange, USS Washington (SSN 787): typical NPS 4 Class 150 weld-neck flange (size est.)",
    catalog_id="pnsy-ssn787-cuni-welded-flange",
    material="CuNi 90/10 (C70600)",
    process="Metal AM (process not stated; the maritime base's center of excellence supplied it, S1)",
    grade="D",
    grade_reason="S1 names the part, the alloy family and the weld qualification but publishes no photo, size, pressure class or "
                 "system; the model is a standard B16.5 Class 150 NPS 4 weld-neck flange, a typical class size.",
    plausible=["NPS 4 Class 150 (typical seawater branch; the real size is not given)", "weld-neck form because the part was welded in (S1)",
               "90/10 copper-nickel (S1 says only 'copper-nickel'; 90/10 is the usual seawater piping grade)", "hub and bore sizes"],
    pins_down=["a flange, welded into a piping run aboard USS Washington, installed 18 March 2026 (S1)",
               "copper-nickel, made by metal AM, with a full weld qualification on the AM material (S1)"],
    still_guessed=["size, pressure class, bolt pattern and hub form", "alloy grade", "AM process and the system it serves"],
    min_wall=6.35, min_hole=19.1,
    section_axis="y", section_at=0.0, view=(1, -1, 0.8),
    role="Pipe flange welded into a non-nuclear shipboard piping run of a Virginia-class submarine (system not stated); "
         "the first AM copper-nickel flange welded at a public shipyard (S1).",
    method="No geometry is published. A standard ASME B16.5 Class 150 NPS 4 weld-neck flange stands in (flange OD 228.6, 8 bolts "
           "on a 190.5 mm circle, raised face, tapered hub to a 114.3 mm pipe neck). The hub and bore are estimates.",
    section_suggestion="the whole flange (228.6 mm) is too wide for FT-1; a full-size 100 x 50 mm sector slice through the flange, one bolt hole and the hub, 11 mm of its height, fits T3",
    print_note="228.6 x 228.6 x 72 mm: far wider than T3. Print a full-size sector of the flange and hub (bolt hole, hub taper, bore "
               "wall) in CuNi, or the whole flange at 0.157x on D40. The point of the part is its welded joint, "
               "so a coupon with a weld bevel would test the same thing.",
    notes="A placeholder until a photo or drawing appears. Pressure class and size must come from the PNSY engineering package, which is not public.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.3, angtol=0.3)
