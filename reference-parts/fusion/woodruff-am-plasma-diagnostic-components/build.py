"""Woodruff Scientific (DOE SBIR): LPBF tungsten retarding-field-analyzer (RFA) probe head for the edge of Alcator C-Mod.
One AM head was run in C-Mod's edge; it developed hot spots and melted, spraying tungsten and causing a disruption (S1).
Three variants were printed: a one-piece W head, one with a cavity for a copper or silver heat sink, and one with a
helium cooling channel 0.5 mm behind the plasma-facing surface. This models the cooled variant. Grade D: only the
1.5 mm slit length and the 0.5 mm channel depth are stated. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [Source("S1", "Additive manufacture of plasma diagnostic components (DOE SBIR Phase II final report)", "Woodruff Scientific",
            "2018-04-16", "https://www.osti.gov/servlets/purl/1433180", "US-government-funded report, cited only",
            "AM W RFA head run in C-Mod edge melted (fig. 1); slit length ~1.5 mm; cooling channel 0.5 mm behind the surface; "
            "0.4 GW/m2 at the LCFS")]
d = {
    "w": Dim(20.0, "est.: head width", "+-8"),
    "l": Dim(28.0, "est.: head length along the probe axis", "+-10"),
    "h": Dim(16.0, "est.: head height", "+-6"),
    "tip_ch": Dim(6.0, "est.: chamfers forming the plasma-facing ridge", "+-3"),
    "slit_l": Dim(1.5, "S1: slit length approx. 1.5 mm", "+-0.3"),
    "slit_w": Dim(0.3, "est.: slit width", "+-0.2"),
    "cav_d": Dim(6.0, "est.: analyzer cavity behind each slit", "+-2"),
    "cool_d": Dim(1.2, "est.: helium channel diameter", "+-0.5"),
    "cool_depth": Dim(0.5, "S1: channel 0.5 mm behind the plasma-facing surface", "+-0"),
}
w, l, h, c = (d[k].value for k in ("w", "l", "h", "tip_ch"))
head = cq.Workplane("XY").box(l, w, h, centered=(True, True, False)).edges(">Z and |X").chamfer(c)
sl, sw, cd = d["slit_l"].value, d["slit_w"].value, d["cav_d"].value
for sgn in (-1, 1):  # an analyzer on each side of the ridge (ion and electron side), slit through the sloped face
    cav = cq.Workplane("XY").box(cd, cd, cd).translate((0, sgn * (w / 2 - c / 2 - cd / 2 - 0.6), h - c - cd / 2 - 0.4))
    slit = (cq.Workplane("XY").box(sl, sw, 4).rotate((0, 0, 0), (1, 0, 0), sgn * 45)
            .translate((0, sgn * (w / 2 - c / 2 - 0.4), h - c / 2 - 0.4)))
    head = head.cut(cav).cut(slit)
# helium channel along the ridge, 0.5 mm below it (round, so the stated depth is from the ridge line)
cdia, cdep = d["cool_d"].value, d["cool_depth"].value
ridge_w = w - 2 * c
chan = cq.Workplane("YZ").circle(cdia / 2).extrude(l + 2).translate((-l / 2 - 1, 0, h - cdep - cdia / 2))
head = head.cut(chan)
part = Part(
    slug="woodruff-am-plasma-diagnostic-components",
    name="Woodruff Scientific LPBF tungsten RFA probe head for Alcator C-Mod (cooled variant, grade D)",
    catalog_id="woodruff-am-plasma-diagnostic-components", material="W", process="LPBF (DMLS)", grade="D",
    grade_reason="S1 states the slit length, the 0.5 mm cooling-channel depth and the variants, but no outer dimensions; "
                 "the head shape is a plausible ridge-type RFA head.",
    sources=S, dims=d,
    plausible=["the head envelope and ridge chamfers", "analyzer cavities", "slit width"],
    pins_down=["LPBF tungsten RFA heads in three variants (one piece; Cu/Ag heat-sink cavity; He channel 0.5 mm below "
               "the surface) (S1)", "an AM head run in C-Mod's edge melted at hot spots and caused a disruption (S1)",
               "the probe reciprocates to the last closed flux surface at about 0.4 GW/m2 (S1)"],
    still_guessed=["the whole outer shape", "the grids and the internal analyzer layout"],
    min_wall=cdep, min_hole=sw, section_axis="x", section_at=0.0,
    method="A ridge-type probe head: a block with chamfers forming a plasma-facing ridge, a slit through each sloped "
           "face into an analyzer cavity, and a helium channel along the ridge 0.5 mm below it (the cooled variant).",
    print_note="About 28 x 20 x 16 mm, so it fits FT-1's D40 bed. The 0.3 mm slit and the 0.5 mm wall over the "
               "channel are below or near FT-1's limits: print it to see which survive.",
    section_suggestion="whole part, full size",
    role="Edge-plasma diagnostic probe head that faces the full parallel heat flux at the last closed flux surface.",
    view=(1, -1.2, 1.0),
)
finish(part, head, HERE)
