"""One of the two rudder stocks of USS Essex (LHD 2), whose bearing journals were restored by cold spray at SWRMC (April
2023; 23 hours of spraying, about 220 lb of powder for the job). This is an additive repair of an existing part, not a
newly printed one. Grade D: no photo or dimension is published, so this is a typical large forged-steel rudder stock for an
amphibious ship (taper and flange to the rudder at the lower end, crosshead end with a keyway at the top, two bearing
journals shown with a cold-sprayed band on each). Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Cold Spray Repair Process", "Southwest Regional Maintenance Center / NAVSEA", "2023-04-18",
           "https://www.navsea.navy.mil/Media/News/Article-View/Article/3496074/cold-spray-repair-process/",
           "US-gov public domain", "two rudder stock bearing journals of USS Essex repaired by cold spray; 23 h of spraying, close to 220 lb of powder, 80,000 cu ft nitrogen; text only"),
    Source("S2", "NCMS for NAVSEA 05T, cold spray repair of both Essex rudder stocks", "National Center for Manufacturing Sciences", "2025-10-09",
           "https://ncms.org/?p=48845", "copyrighted, cited only", "port and starboard rudder stocks restored; 24 dry-dock days avoided; text only"),
]
d = {
    "stock_len": Dim(6000.0, "est.: rudder stock of a 40,000 t amphibious ship, crosshead to rudder palm, about 6 m", "+-1500 mm"),
    "journal_d": Dim(500.0, "est.: large-ship rudder stock at the bearings, 0.4 to 0.6 m (class-society stock-diameter rules give roughly 0.4-0.6 m for a rudder this size)", "+-120 mm"),
    "upper_d": Dim(420.0, "est.: stock above the upper bearing, a bit smaller", "+-100 mm"),
    "head_d": Dim(340.0, "est.: crosshead or tiller end with a keyway", "+-80 mm"),
    "head_len": Dim(600.0, "est.: tiller fit length", "+-150 mm"),
    "taper_len": Dim(700.0, "est.: cone to the rudder, 1:10 to 1:8 taper on diameter", "+-200 mm"),
    "flange_d": Dim(800.0, "est.: coupling or palm flange to the rudder", "+-200 mm"),
    "flange_t": Dim(110.0, "est.: coupling flange thickness", "+-30 mm"),
    "key_w": Dim(80.0, "est.: keyway width for a 340 mm shaft", "+-20 mm"),
    "journal_len": Dim(650.0, "est.: journal band length per bearing", "+-200 mm"),
    "jour1_at": Dim(1500.0, "est.: upper (carrier or neck) bearing from the top", "+-500 mm"),
    "jour2_at": Dim(3300.0, "est.: lower bearing from the top", "+-700 mm"),
    "spray_t": Dim(3.0, "est.: build-up before final machining; cross-check below", "+-2 mm"),
}
# Cross-check of the powder total (S1: about 220 lb = 100 kg for the job). At an estimated 70 % deposition efficiency about
# 70 kg stays on the parts; at 8 g/cm3 that is 8,750 cm3, 4,400 cm3 per stock. One journal here has 3.14 x 50 cm x 65 cm =
# 10,200 cm2 of surface, so the two journals per stock (20,400 cm2) would take a 2 mm layer on average and one journal per
# stock (S1 says two journals in all) a 4 mm layer. The drawn 3 mm sits between: the same order, no more, and the total
# does not raise the grade above D.
v = lambda k: float(d[k].value)
L = v("stock_len")
# profile revolved about Z; z=0 at the bottom (rudder end), z=L at the top
prof = [(0, 0), (v("flange_d") / 2, 0), (v("flange_d") / 2, v("flange_t")), (v("journal_d") / 2 + 60, v("flange_t")),
        (v("journal_d") / 2 + 60, v("flange_t") + 80)]
z0 = v("flange_t") + 80
r_low = v("journal_d") / 2 + 60
prof += [(v("journal_d") / 2, z0 + v("taper_len")), (v("journal_d") / 2, L - v("head_len") - 900)]
prof += [(v("upper_d") / 2, L - v("head_len") - 900 + 150), (v("upper_d") / 2, L - v("head_len")), (v("head_d") / 2, L - v("head_len") + 40),
         (v("head_d") / 2, L), (0, L)]
stock = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))
# keyway at the top (plain slot)
stock = stock.cut(cq.Workplane("XY").workplane(offset=L - v("head_len") + 60).center(v("head_d") / 2 - 20, 0).rect(60, v("key_w")).extrude(v("head_len")))
# axial bolt hole at the top for the nut or end plate (typical)
stock = stock.cut(cq.Workplane("XY").workplane(offset=L - 150).circle(30).extrude(151))
# cold-sprayed bands on both journals: the lower bearing sits on the lower cone side, so its journal is a straight sleeve zone
# of the main body. The drawn band is proud of the surface by the build-up (as sprayed, before the final machining).
for key in ("jour1_at", "jour2_at"):
    zt = L - v(key)
    zb = zt - v("journal_len")
    # find the local shaft radius: main journal radius or the upper stock radius, whichever the zone lies in
    zone_r = v("journal_d") / 2
    band = cq.Workplane("XY").workplane(offset=zb).circle(zone_r + v("spray_t")).circle(zone_r - 0.01).extrude(v("journal_len"))
    stock = stock.union(band)
SHAPE = cq.Workplane("XY").add(stock.val()).rotate((0, 0, 0), (0, 1, 0), 90)  # long axis along X, so the render frames it
part = Part(
    slug="swrmc-lhd2-essex-rudder-stock-bearing-journals-cold-spray", sources=S, dims=d,
    name="Rudder stock of USS Essex (LHD 2): typical forged-steel stock with two cold-sprayed bearing journal bands (repair, not a new part)",
    catalog_id="swrmc-lhd2-essex-rudder-stock-bearing-journals-cold-spray",
    material="AISI 4340",
    process="Cold spray additive repair of the bearing journals of existing forged rudder stocks (S1, S2)",
    grade="D",
    grade_reason="S1 and S2 give only job totals (23 h, about 220 lb of powder) and no image or dimension; the stock is a typical "
                 "large-ship rudder stock and the powder total only cross-checks the order of magnitude of the build-up.",
    plausible=["a 6 m stock with a 500 mm journal, a taper to a flange and a keyed head", "two journal bands of 650 mm with a 3 mm build-up (drawn proud; the real repair is machined flush)", "an axial hole at the top", "AISI 4340 as a stand-in for a forged rudder stock steel (not stated)"],
    pins_down=["the repair is on rudder stock bearing journals of USS Essex (LHD 2), both stocks (S1, S2)", "cold spray, 23 hours of spraying, close to 220 lb of powder, 80,000 cu ft of nitrogen (S1)"],
    still_guessed=["every dimension and the shape of the stock", "alloy of the stock and of the powder", "which journals and how much of each was built up", "the thickness of the build-up"],
    min_wall=150.0, min_hole=60.0,
    section_axis="y", section_at=0.0, view=(0.3, -1, 0.4),
    role="Steel shaft that turns the rudder of an amphibious assault ship; the bearing journals carry its side loads. Existing part restored in dry dock by cold spray, avoiding 24 days (S1, S2).",
    method="Nothing about the shape is published. A typical large rudder stock stands in: a flange and cone at the rudder end, a straight journal section, a slightly smaller upper stock and a keyed head, with two cold-sprayed bands. Powder total (S1) cross-checks the order of the build-up thickness.",
    section_suggestion="the 500 mm shaft is far too big for FT-1; the interface of interest is a thin layer on a steel substrate, so a 39 mm sector coupon of 3 mm sprayed layer on a steel plate is the useful print piece",
    print_note="800 x 800 x 6000 mm: no. A cold spray repair is not an LPBF process; there is no meaningful FT-1 piece of the stock itself.",
    notes="An additive repair of an existing part. Not stated: stock material, powder alloy, size. Non-nuclear (steering gear). The 220 lb figure is for the job (both stocks); at an estimated 70 % deposition efficiency it implies a build-up of the order of 2-4 mm over the two journals, consistent with the drawn 3 mm.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=1.0, angtol=0.4)
