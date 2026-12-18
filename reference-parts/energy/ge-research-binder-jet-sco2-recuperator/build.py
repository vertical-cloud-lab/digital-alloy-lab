"""GE Research binder-jet 316L heat-exchanger core for CSP sCO2 service (DOE SETO award DE-EE0008737).
Reconstruction for issue 578 (grade C): GE's slides (S2) give the printed cores' measured width (target 39.19 mm across
the hexagon, five cores measured) and wall (0.75 mm, measured mean 0.751 mm), and a photo of core 43-HX2-1 beside an
inch ruler gives its length (about 140 mm with the end bosses). The paper (S1, CC BY) gives the trifurcating cells (1-2 mm
channels that split and merge every 1-3 channel diameters). The channel rows are laid out to the cross-section in S1
Fig. 2 (measured: period 2.4-2.9 mm, a third-period shift per row); the channels are drawn straight, so the splits and
merges along the core are not modeled, and the end bosses, ports and plenums are plausible. Run through the build
wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Binder Jet Additive Manufacturing Process and Material Characterization for High Temperature Heat "
           "Exchangers Used in Concentrated Solar Power Applications (Metals 13(3):617)", "GE Research",
           "2023", "https://doi.org/10.3390/met13030617",
           "CC BY 4.0, except Fig. 2, which is marked as GE copyright (cited and measured only, not copied)",
           "316L binder-jet cores, 98-98.7% dense after sintering; trifurcating cells with 1-2 mm channels splitting and "
           "merging every 1-3 channel diameters; about 590 C cyclic service above 90 bar; Fig. 1b photo of a hexagonal "
           "core with end bosses and the 19-core concept; Fig. 2 cross-section of a printed core (measured for the "
           "channel rows: in-row period about 2.6 mm, a third-period shift per row, about 15 rows across)"),
    Source("S2", "Novel Binderjet Additive HXs: A Pathway to 5 cents/kWh CSP (Gen3 CSP Summit slides)", "GE Research "
           "(OSTI 1900036)", "2021-08-23", "https://www.osti.gov/biblio/1900036", "copyrighted, cited only",
           "slide 6: width of five printed cores 43a-HX2-1 to -5, measured across three face pairs, target 39.19 mm, "
           "averages 38.58-39.49 mm; wall 0.75 mm within target (histogram mean 0.751 mm); holes within +-0.25 mm; overall "
           "dimensions within +-5 mm; core sections held 10,000 psi; photo of core 43-HX2-1 on an inch ruler (about 5.5 in "
           "long, measured by us)"),
    Source("S3", "Binderjet Additive Manufacturing for Complex Heat Exchanger Geometries (SolarPACES 2020 extended "
           "abstract)", "GE Research (OSTI 1900034)", "2020", "https://www.osti.gov/biblio/1900034",
           "copyrighted, cited only",
           "design point 260 bar and 588 C; flow passages on the order of 1 mm; 0.355 mm thin-wall variant; eight "
           "identical cores printed, 1.44% of the powder left after de-powdering"),
    Source("S4", "Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers",
           "this repository, edison/hydrogen-fuelcells-csp-hx/answer.md", "2026-12-17",
           "edison/hydrogen-fuelcells-csp-hx/answer.md", "search summary (ours)", "summary"),
]
d = {
    "core_af": Dim(39.19, "S2 slide 6 (stated target width; five cores measured 38.58-39.49 mm)", "+-1.1"),
    "overall_len": Dim(140.0, "S2 slide 6 photo, measured: core 43-HX2-1 spans 5.5 in on the ruler", "+-7"),
    "wall": Dim(0.75, "S2 slide 6 (stated: 0.75 mm, measured mean 0.751 mm)", "+-0.05"),
    "chan_dia": Dim(1.8, "S1 (stated 1-2 mm channels); 1.6-2.0 mm measured in S1 Fig. 2", "+-0.2"),
    "row_period": Dim(2.6, "S1 Fig. 2, measured: in-row period 2.4-2.9 mm", "+-0.25"),
    "row_pitch": Dim(2.45, "S1 Fig. 2, measured: row pitch 2.1-2.6 mm, about 15 rows across the core", "+-0.25"),
    "row_shift": Dim(0.333, "S1 Fig. 2, measured: each row shifted about a third of the period (a three-row repeat)",
                     "+-0.05", unit="period"),
    "boss_dia": Dim(24.0, "S1 Fig. 1b and S2 photos, rough: about 0.6 of the hexagon's width", "+-6"),
    "boss_len": Dim(10.0, "plausible", "+-5"),
    "port_dia": Dim(12.0, "plausible: bore of the end boss", "+-4"),
    "plenum_depth": Dim(3.0, "plausible: end plenum of the boss-fed stream", "+-1.5"),
    "edge_wall": Dim(1.2, "plausible: outer skin", "+-0.4"),
    "density": Dim(98.35, "S1 (stated 98-98.7% of full density)", "+-0.4", unit="%"),
    "design_p": Dim(260.0, "S3 (stated design point)", "0", unit="bar"),
    "design_t": Dim(588.0, "S3 (stated design point)", "0", unit="C"),
}
V = cq.Vector
AF, Lt, w = d["core_af"].value, d["overall_len"].value, d["wall"].value
dc, per, rp, sh = d["chan_dia"].value, d["row_period"].value, d["row_pitch"].value, d["row_shift"].value
bd, bl, pdia, pld, ew = (d["boss_dia"].value, d["boss_len"].value, d["port_dia"].value, d["plenum_depth"].value,
                         d["edge_wall"].value)
Lh = Lt - 2 * bl                     # hexagonal body, 120 mm
Rc = AF / math.sqrt(3)               # center to corner, 22.63 mm

# hexagon in the YZ plane (flats at z = +-AF/2), extruded along x
hexpts = [(Rc * math.cos(math.radians(a)), Rc * math.sin(math.radians(a))) for a in range(0, 360, 60)]
hexpts = [(y, z) for y, z in hexpts]
body = cq.Workplane("YZ").workplane(offset=-Lh / 2).polyline(hexpts).close().extrude(Lh)
for sx in (-1, 1):
    boss = cq.Workplane("YZ").workplane(offset=sx * Lh / 2 if sx > 0 else -Lh / 2 - bl).circle(bd / 2).extrude(bl)
    body = body.union(boss)


def half_width(z, inset):
    """Half-width in y of the hexagon at height z, less an inset measured normal to the slanted faces."""
    return Rc * (1 - abs(z) / AF) - inset / math.cos(math.radians(30))


rows = []
k = 0
nrow = int((AF / 2 - ew - dc / 2) // rp)
chans_a, chans_b = [], []
for i in range(-nrow, nrow + 1):
    z = i * rp
    off = ((i % 3) * sh) * per
    hw = half_width(z, ew + dc / 2)
    n0 = math.floor((-hw - off) / per) + 1
    n1 = math.floor((hw - off) / per)
    for j in range(n0, n1 + 1):
        y = off + j * per
        if abs(y) <= hw:
            (chans_a if i % 2 == 0 else chans_b).append((y, z))
# stream A (even rows) runs from end plenum to end plenum; stream B (odd rows) stops short and is drawn closed
xa, xb = Lh / 2 - ew - pld + 0.5, Lh / 2 - ew - pld - 1.5
tools = [cq.Solid.makeCylinder(dc / 2, 2 * xa, V(-xa, y, z), V(1, 0, 0)) for y, z in chans_a]
tools += [cq.Solid.makeCylinder(dc / 2, 2 * xb, V(-xb, y, z), V(1, 0, 0)) for y, z in chans_b]
plen_pts = [(p[0] * (Rc - 2 * ew) / Rc, p[1] * (Rc - 2 * ew) / Rc) for p in hexpts]
for sx in (-1, 1):
    x0 = Lh / 2 - ew - pld if sx > 0 else -Lh / 2 + ew
    tools.append(cq.Workplane("YZ").workplane(offset=x0).polyline(plen_pts).close().extrude(pld).val())
    x1 = Lh / 2 - ew - 0.5 if sx > 0 else -Lh / 2 - bl - 1.0
    tools.append(cq.Solid.makeCylinder(pdia / 2, bl + ew + 1.5, V(x1, 0, 0), V(1, 0, 0)))
core = body.cut(cq.Workplane().add(tools[0].fuse(*tools[1:])))
d["chan_a"] = Dim(len(chans_a), "count in this model (boss-fed stream, even rows)", "0", unit="count")
d["chan_b"] = Dim(len(chans_b), "count in this model (second stream, odd rows, ends closed)", "0", unit="count")

part = Part(
    slug="ge-research-binder-jet-sco2-recuperator",
    name="GE Research binder-jet 316L heat-exchanger core (hexagonal, 39.19 mm across flats, about 140 mm long)",
    catalog_id="ge-research-binder-jet-sco2-recuperator",
    material="316L",
    process="Binder jetting (cured, depowdered, sintered)",
    grade="C",
    grade_reason="The width (target 39.19 mm, five cores measured) and the 0.75 mm wall are stated in GE's slides (S2); "
                 "the length is measured from a photo of a core on an inch ruler, and the channel rows from S1's "
                 "cross-section (scaled to the stated width). The trifurcating splits and merges along the core, the end "
                 "bosses, ports and plenums are not published and are drawn plausibly or not at all.",
    sources=S,
    dims=d,
    plausible=["straight 1.8 mm channels in rows (the trifurcating splits and merges every 1-3 diameters are not drawn)",
               "even rows fed from 3 mm end plenums behind 24 mm bosses with 12 mm ports; odd rows drawn closed at both "
               "ends, since the second stream's manifold is not published", "a 1.2 mm skin and plain flat faces (the "
               "printed cores show rows of bumps over the cells)"],
    pins_down=["hexagonal cores, target 39.19 mm wide, five measured at 38.58-39.49 mm (S2)", "0.75 mm walls (S2); "
               "1-2 mm trifurcating channels that split and merge every 1-3 diameters (S1)", "core 43-HX2-1 about 140 mm "
               "long with an end boss at each end (S2 photo, measured)", "316L, 98-98.7% dense after sintering (S1); "
               "design point 260 bar and 588 C (S3); core sections held 10,000 psi (S2)"],
    still_guessed=["the cell shape along the core", "how the two streams enter and leave", "boss and port sizes",
                   "sinter-shrinkage compensation"],
    min_wall=w,
    min_hole=dc,
    section_axis="z",
    section_at=0.0,
    view=(1.0, -1.2, 0.9),
    role="Heat-exchanger core for the sCO2 power block of a concentrating-solar plant at about 590 C: hexagonal cores of "
         "trifurcating 1-2 mm channels, made by binder jetting and sintering (cheaper than LPBF for large cores), are "
         "packed 19 to a shell (S1).",
    method="""
1. S2 (slide 6) gives the cores' target width, 39.19 mm across the hexagon (five cores measured 38.58-39.49 mm), and
   0.75 mm walls. Core 43-HX2-1 lies on an inch ruler in the same slide: 5.5 in (140 mm) including its end bosses.
2. S1's cross-section of a printed core (Fig. 2) shows rows of round channels with an in-row period of about 2.6 mm
   and each row shifted a third of a period, about 15 rows across. The model draws 1.8 mm channels in 15 rows 2.45 mm
   apart, which leaves walls of 0.8 mm, close to the stated 0.75 mm.
3. Even rows run from a 3 mm plenum at each end, fed through 12 mm ports in 24 mm end bosses; odd rows stand for the
   second stream and are closed at both ends. The splits and merges every 1-3 diameters (S1) are not drawn.
""",
    section_suggestion="an 11 mm slice across the core (45.3 x 39.2 mm), full size on the T3 plate",
    print_note="""
The core (140 mm long) exceeds FT-1's beds; an 11 mm slice across it fits T3 at full size and holds about 200 channels of
1.8 mm with 0.8 mm walls, open at both cut faces. 316L is FT-1's second powder, but this part was binder jetted and
sintered: LPBF is a stand-in, and the slice tests the channel and wall sizes, not the trifurcations.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(core.val()), HERE, tol=0.03, angtol=0.2)
