"""Three large high-pressure copper-nickel fluid control components that Austal USA ordered from AML3D (wire arc AM) for US Navy
submarines, September 2026. Grade D: the release names neither the parts nor their system (nothing in it ties them to a reactor
plant, which would put them out of scope), so this is a typical large flanged globe valve body in copper-nickel, built with
the flanged_globe_valve_body generator. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
from marine_shapes import ASME_B16_5_CL150, flanged_globe_valve_body  # noqa: E402

S = [
    Source("S1", "AML3D secures AU$0.5M order for Navy nuclear submarine parts", "3D Printing Industry", "2026-09-24",
           "https://3dprintingindustry.com/news/aml3d-secures-au0-5m-order-for-navy-nuclear-submarine-parts-255014/", "copyrighted, cited only",
           "three large copper-nickel fluid control components, high pressure, WAM; parts and system not named"),
    Source("S2", "ASME B16.5 Class 150 flange table (standard table, as coded in _lib/marine_shapes.py)", "ASME", "n/a",
           "https://www.asme.org/codes-standards/find-codes-standards/b16-5-pipe-flanges-flanged-fittings-nps-1-2-through-nps-24-metric-inch-standard",
           "copyrighted, cited only", "NPS 6 flange dimensions"),
]
d = {
    "nps": Dim(6.0, "est.: 'large' components; S1 gives no size", "NPS 4-10", unit="in"),
    "ftf": Dim(406.0, "est.: B16.10 globe valve face-to-face for 6 in Class 150 is about 406 mm", "+-60 mm"),
    "body_d": Dim(250.0, "est.: valve body sphere", "+-30 mm"),
    "wall": Dim(14.0, "est.: heavy wall for a high-pressure body", "+-4 mm"),
    "bonnet_h": Dim(190.0, "est.: neck height to the bonnet flange", "+-30 mm"),
}
v = lambda k: float(d[k].value)
SHAPE = flanged_globe_valve_body(v("ftf"), nps=6.0, body_d=v("body_d"), wall=v("wall"), bonnet_h=v("bonnet_h"))
part = Part(
    slug="aml3d-austal-cuni-fluid-control-components", sources=S, dims=d,
    name="Large high-pressure copper-nickel fluid control component (one of three, Austal USA / AML3D): typical NPS 6 flanged globe valve body",
    catalog_id="aml3d-austal-cuni-fluid-control-components",
    material="CuNi 70/30 (C71500)",
    process="Wire arc additive manufacturing (AML3D WAM), S1",
    grade="D",
    grade_reason="S1 gives the count, alloy family, process and 'high pressure' only; the model is a typical large flanged globe valve body. "
                 "The class, size and function are guesses.",
    plausible=["a globe valve body as the typical 'fluid control component' in copper-nickel", "NPS 6 and Class 150 flanges (high pressure would mean a higher class)", "70/30 copper-nickel"],
    pins_down=["three large copper-nickel fluid control components for high-pressure service, by WAM (S1)"],
    still_guessed=["what the components are", "size, pressure class, every dimension", "which system (S1 does not say; no reactor-plant link is stated)"],
    min_wall=14.0, min_hole=40.0,
    section_axis="y", section_at=0.4, view=(1, -1, 0.8),
    role="High-pressure fluid control component (valve-type) in a submarine's copper-nickel piping; the system is not named (S1).",
    method="Nothing about the shape is published. A flanged globe valve body stands in (spherical body, bonnet neck and flange, "
           "internal seat bridge with a port), NPS 6 with Class 150 flange dimensions and a heavy 14 mm wall.",
    section_suggestion="the whole body (406 x 279 x 330 mm) is far too big for FT-1; a full-size 100 x 45 mm slice through the body wall, seat bridge and one flange, 11 mm thick, fits T3",
    print_note="About 406 x 279 x 330 mm: only a full-size wall slice fits FT-1 (seat bridge and flange bolt boss), in CuNi, to test the "
               "wall and the thick-to-thin junctions of a heavy valve casting.",
    notes="Placeholder until the parts are named. Order about AU$0.5M in S1 (amount not used here).",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.5, angtol=0.3)
