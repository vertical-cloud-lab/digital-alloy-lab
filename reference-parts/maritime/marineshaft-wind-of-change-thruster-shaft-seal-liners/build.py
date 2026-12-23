"""Two duplex shaft seal liners of the tunnel thruster of M/V Wind of Change, rebuilt by laser cladding with Stellite
(MarineShaft, Denmark, early 2024). Grade B: MarineShaft's case note (S1, and the same text in S2) states each liner's
size, 'Ø339,85/270 x 185,5 mm', and the build: the chromium surface removed by machining, three Stellite layers of
0.8 mm each by laser cladding, then machined back to the original dimensions. Both liners are the same size; one is
drawn. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Urgent repair of two Duplex Shaft seal liners for Tunnel Thruster", "Cyprus Shipping News (MarineShaft's case note)",
           "2024-03-08", "https://cyprusshippingnews.com/2024/03/08/urgent-repair-of-two-duplex-shaft-seal-liners-for-tunnel-thruster/",
           "copyrighted, cited only",
           "'Each liner measured Ø339,85/270 x 185,5 mm'; duplex liners; vessel M/V Wind of Change docked in Poland, liners shipped to the Danish "
           "workshop; chromium layer machined off, liquid penetrant test, Stellite laser cladding at 0.8 mm per layer, 3 layers, machined back to "
           "the original dimensions, second penetrant test; 4 days"),
    Source("S2", "Urgent repair of crankshaft coupling end and shaft seal liners (MarineShaft press release)", "Ship Technology (GlobalData)",
           "undated (page seen 2026-12-18)", "https://www.ship-technology.com/contractors/bearings/marineshaft/pressreleases/urgent-repair-of-crankshaft-coupling-end-and-shaft-seal-liners/",
           "copyrighted, cited only", "the same liner case (size, Stellite, 3 layers, penetrant tests, 4 days); read with a fetch tool because the page refuses the runner"),
]
d = {
    "od": Dim(339.85, "S1, S2 stated: 'Ø339,85/270 x 185,5 mm' (outside diameter, the sealing surface)", "+-0 (stated)"),
    "bore": Dim(270.0, "S1, S2 stated: the 270 mm in 'Ø339,85/270' (bore)", "+-0 (stated)"),
    "length": Dim(185.5, "S1, S2 stated: 185.5 mm long", "+-0 (stated)"),
    "layer_t": Dim(0.8, "S1 stated: each laser-cladding layer adds 0.8 mm", "stated"),
    "n_layers": Dim(3, "S1 stated: 3 layers rebuilt the liner to its original dimensions", "stated", unit="count"),
    "chamfer": Dim(1.5, "est.: edge chamfers on the outside (not described)", "+-1 mm"),
}
v = lambda k: float(d[k].value)
liner = (cq.Workplane("YZ").circle(v("od") / 2).circle(v("bore") / 2).extrude(v("length"))
         .faces("<X or >X").edges("not %LINE").edges(cq.selectors.RadiusNthSelector(1)).chamfer(v("chamfer")))
SHAPE = cq.Workplane("XY").add(liner.val())
clad = v("layer_t") * v("n_layers")

part = Part(
    slug="marineshaft-wind-of-change-thruster-shaft-seal-liners", sources=S, dims=d,
    name="Shaft seal liner (one of two), tunnel thruster of M/V Wind of Change, duplex, sealing surface rebuilt by Stellite laser cladding",
    catalog_id="marineshaft-wind-of-change-thruster-shaft-seal-liners",
    material="Duplex 2205",
    process="Powder laser cladding (DED) of Stellite on a duplex liner after the worn chromium layer was machined off; 3 layers of 0.8 mm; machined back to size",
    grade="B",
    grade_reason="S1 states the liner's outside diameter, bore and length and the clad build (3 layers of 0.8 mm); a plain sleeve is fully "
                 "defined by those three numbers, so only the edge chamfers are guessed.",
    plausible=["1.5 mm chamfers on the outside edges (not described)", "duplex grade drawn as 2205 (S1 says only 'Duplex')",
               "Stellite layer not separated in the solid (it lies within the stated outside diameter)"],
    pins_down=["each liner Ø339.85 / 270 x 185.5 mm (S1, S2)", "chromium surface machined off, then 3 Stellite layers of 0.8 mm laser-clad and machined back to the original size (S1)",
               "penetrant tests before and after; the job took 4 days (S1)"],
    still_guessed=["which grade of duplex and of Stellite", "the clad band's length along the liner (the sealing track), drawn as the whole outside",
                   "seal grooves, keys or set-screw holes, if any (none described)"],
    min_wall=34.9, min_hole=270.0,
    section_axis="z", section_at=0.0, view=(0.9, -1.0, 0.6),
    role="Sleeve on a tunnel thruster's shaft that the shaft seal's lips run on; its worn sealing surface was rebuilt with Stellite by laser cladding (S1).",
    method=f"A plain sleeve at the stated size (S1): {v('od'):.2f} mm outside, {v('bore'):.0f} mm bore, {v('length'):.1f} mm long. The repair removed "
           f"the chromium surface and laser-clad {int(v('n_layers'))} layers of Stellite ({clad:.1f} mm) before machining back to the original "
           f"diameter, so the clad layer lies inside the drawn outside diameter and is not a separate solid. Only the edge chamfers are guessed.",
    section_suggestion="the liner is 340 mm across; a full-size 11 mm-thick radial slab through the 35 mm wall (35 x 100 x 11 mm, cut along the length) fits T3 and could carry a Stellite-type hardfacing over a duplex base",
    print_note="340 mm across and 185.5 mm long, so it is far above FT-1 whole. A full-size radial slab through the wall (35 mm radially, up to "
               "100 mm along the liner, 11 mm thick) fits T3, and a duplex or Stellite coupon could test the clad-over-base zone; the part "
               "itself is a cladding repair, not powder bed.",
    notes="Both liners are the same size (S1); one is modeled. The client and the liner maker are not named; the vessel is named but its type is not.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.2, angtol=0.2)
