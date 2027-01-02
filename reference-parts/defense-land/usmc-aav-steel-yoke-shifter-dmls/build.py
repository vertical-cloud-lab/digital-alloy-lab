"""AAV hydrostatic steer unit (HSU) power take-off yoke shifter, redesigned for additive manufacturing and printed in
steel by direct metal laser sintering (Marine Corps Systems Command with Johns Hopkins APL, 2017), the first printed
steel part installed on a Marine Corps vehicle. Reconstruction for issue 575: no photo, drawing or dimension of the
part is public, so it is drawn as a generic shift yoke (fork) of plausible size. Every number is an estimate
(grade D). Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Marine Corps acquisition command ensures 3-D parts are safe, certified",
           "Marine Corps Systems Command (DVIDS)", "2017-07-13", "https://www.dvidshub.net/news/printable/241029",
           "US-gov public domain",
           "the part and its job: 'The yoke shifter is part of an assembly actuated by the driver of the AAV, and "
           "engages and disengages the power take-off from providing input to the Hydrostatic Steer Unit' (disengaged "
           "when the AAV is towed); redesigned for AM and made by direct metal laser sintering with JHU APL; installed "
           "and driven at the AAV product director's Engineering Maintenance Test Site in Ladysmith, Virginia; 'an "
           "essential part to ensure the vehicle can steer and function properly'; the only photo shows Marines "
           "learning 3D printing"),
    Source("S2", "Marine Corps acquisition command ensures 3-D parts are safe, certified (MCSC news)",
           "Marine Corps Systems Command", "2017-07-13",
           "https://www.marcorsyscom.marines.mil/News/News-Article-Display/Article/1246732/marine-corps-acquisition-command-ensures-3-d-parts-are-safe-certified/",
           "US-gov public domain", "the same release on MCSC's site, read through a browser on a university network on "
           "2026-12-18 (the site refuses the runner); its two photos show a Marine calibrating a printer at a "
           "training course, not the yoke"),
]
d = {
    "collar_d": Dim(94.0, "est.: groove diameter of a sliding clutch collar on a PTO input shaft of this class", "+-35 %"),
    "fork_w": Dim(14.0, "est.: radial width of the fork arms", "+-30 %"),
    "fork_t": Dim(8.0, "est.: fork thickness, the width of the collar groove it rides in", "+-30 %"),
    "arc_extra": Dim(12.0, "est.: the arms run about 12 mm past the collar's center line so the fork cannot jump off",
                     "+-50 %"),
    "rail_offset": Dim(76.0, "est.: shift-rail axis from the shaft axis (rail just outside the collar)", "+-30 %"),
    "hub_od": Dim(32.0, "est.: hub on the shift rail", "+-25 %"),
    "hub_len": Dim(40.0, "est.: hub length along the rail, for a stable sliding fit", "+-30 %"),
    "rail_d": Dim(16.0, "est.: shift-rail bore", "+-25 %"),
    "pin_d": Dim(6.0, "est.: cross hole for a roll pin fixing the yoke to the rail", "+-2 mm"),
    "pad_t": Dim(10.0, "est.: thickened shoes at the fork tips, where the collar loads it", "+-30 %"),
}
v = lambda k: float(d[k].value)
ri = v("collar_d") / 2 + 1.0
ro = ri + v("fork_w")
t, ex, yr = v("fork_t"), v("arc_extra"), v("rail_offset")

# shaft (collar) axis along z through the origin; the fork lies in the x-y plane; the shift rail is parallel to z at
# y = rail_offset
ring = cq.Workplane("XY").circle(ro).circle(ri).extrude(t / 2, both=True)
keep = cq.Workplane("XY").center(0, (ro + 1 - ex) / 2).rect(2 * ro + 2, ro + 1 + ex).extrude(t, both=True)  # y >= -ex
fork = ring.intersect(keep)
hub = cq.Workplane("XY").center(0, yr).circle(v("hub_od") / 2).extrude(v("hub_len") / 2, both=True)
web = cq.Workplane("XY").center(0, (ro - 6 + yr) / 2).rect(v("hub_od") * 0.9, yr - ro + 12).extrude(t / 2 + 2, both=True)
body = fork.union(web).union(hub)
for sx in (-1, 1):  # shoes at the fork tips
    shoe = cq.Workplane("XY").center(sx * (ri + ro) / 2, -ex + 5).rect(v("fork_w"), 10).extrude(v("pad_t") / 2, both=True)
    body = body.union(shoe.intersect(ring.union(cq.Workplane("XY").circle(ro).circle(ri).extrude(v("pad_t"), both=True))))
for sx in (-1, 1):  # gussets from the web out along the arms (AM redesign, est.)
    g = (cq.Workplane("XY").moveTo(sx * v("hub_od") * 0.45, yr - 4).lineTo(sx * v("hub_od") * 0.45, ro - 8)
         .lineTo(sx * (ro * 0.62), ro * 0.70).close().extrude(t / 4, both=True))
    body = body.union(g)
body = body.cut(cq.Workplane("XY").center(0, yr).circle(v("rail_d") / 2).extrude(v("hub_len"), both=True))
body = body.cut(cq.Workplane("YZ").center(yr, v("hub_len") / 2 - 9).circle(v("pin_d") / 2).extrude(v("hub_od"), both=True))
try:
    body = body.edges("|Z").fillet(1.0)
except Exception:
    pass

part = Part(
    slug="usmc-aav-steel-yoke-shifter-dmls",
    name="AAV hydrostatic steer unit PTO yoke shifter, steel, printed by DMLS (MCSC and JHU APL, 2017)",
    catalog_id="usmc-aav-steel-yoke-shifter-dmls", material="17-4PH",
    process="LPBF (DMLS), redesigned for AM",
    grade="D",
    grade_reason="no photo, drawing or dimension of the yoke is public; S1 gives only its job (it engages and "
                 "disengages the PTO input to the HSU). It is drawn as a generic shift yoke: a fork riding in a "
                 "clutch-collar groove, on a hub that slides on a shift rail, with a roll-pin hole. The steel grade is "
                 "not published; 17-4PH, a common DMLS steel for such parts, is assumed for the mass.",
    sources=S, dims=d,
    plausible=["the whole shape: fork, shoes, hub, web and gussets (the AM redesign is not shown)",
               "a rail-mounted yoke (it could instead pivot on a cross shaft, like a clutch release fork)",
               "every dimension"],
    pins_down=["the part's job: shifting the PTO that drives the AAV's hydrostatic steer unit in and out (S1)",
               "steel, redesigned for AM and printed by DMLS with JHU APL; installed and driven on an AAV at the "
               "Ladysmith, Va. test site in 2017, the Marine Corps' first printed steel vehicle part (S1)"],
    still_guessed=["the geometry and size", "the steel grade", "how the driver's linkage connects"],
    min_wall=v("fork_t"), min_hole=v("pin_d"), section_axis="x", view=(1.0, -1.3, 1.0),
    role="Shift yoke in the AAV's steering drive: moved by the driver's linkage, it slides a collar that connects or "
         "disconnects the power take-off feeding the hydrostatic steer unit, which is disconnected when the vehicle "
         "is towed. MCSC and JHU APL redesigned it for AM, printed it in steel by DMLS and drove an AAV fitted with "
         "it at the Ladysmith, Va. test site in 2017 (S1).",
    method="""
1. S1 gives the function only. A shift yoke of this kind is a fork that rides in the groove of a sliding collar,
   on a hub fixed to a shift rail parallel to the shaft.
2. Drawn: a fork for a 94 mm collar groove (arms 14 mm wide, 8 mm thick, running 12 mm past the center line, with
   10 mm shoes at the tips), a 32 mm hub 40 mm long on a 16 mm rail with a 6 mm roll-pin hole, a web and two
   gussets standing in for the AM redesign.
""",
    section_suggestion="the hub with its rail bore and pin hole and the web: about 40 x 32 x 40 mm, cut to 11 mm slices on T3",
    print_note="""
At about 124 x 104 x 40 mm the yoke needs about 0.28x to fit the T3 plate whole (its 11 mm build height). Full size, one fork
arm with its shoe lies flat within the T3 plate's 11 mm height (the fork is 8-10 mm thick), and the hub can be
printed upright on the D40 plate if cut to 15 mm.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.15)
