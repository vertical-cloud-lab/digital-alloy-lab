"""Consorzio RFX / INFN Padova: reduced-size LPBF CuCrZr "Hyperlens" acceleration-grid prototype for a neutral beam
injector (DTT NBI R&D), printed upright on an EOS M280 with tube stubs along two edges for its cooling channels (S1
fig. 3). No dimensions are published: grade D, sized from the photo's proportions. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Laser powder bed fusion of CuCrZr for nuclear fusion acceleration components (IPAC 2023, THPM024)",
           "INFN Padova, Consorzio RFX, University of Padova", "2023", "https://doi.org/10.18429/jacow-ipac2023-thpm024",
           "CC BY 4.0 (JACoW); cited only", "EOS M280, 400 W fiber laser, N2; >99 % dense; 550 C / 60 min age: 165 HV0.3, "
           "~320 W/(m K); fig. 3 reduced-dimension Hyperlens grid"),
    Source("S2", "The implementation of the metal additive manufacturing for the DTT experiment", "Consorzio RFX and partners",
           "2025", "https://doi.org/10.1016/j.fusengdes.2025.115238", "copyrighted, cited only", "DTT AM programme"),
]
d = {
    "l": Dim(110.0, "est.: plate length, from the photo's proportions", "+-30"),
    "h": Dim(70.0, "est.: plate height", "+-20"),
    "t": Dim(8.0, "est.: plate thickness", "+-3"),
    "n_top": Dim(5, "S1 fig. 3: five tube stubs along the top edge", "+-0", unit="count"),
    "n_side": Dim(5, "S1 fig. 3: five tube stubs along the side edge", "+-1", unit="count"),
    "stub_od": Dim(7.0, "est.", "+-2"),
    "stub_id": Dim(3.0, "est.: cooling channel bore", "+-1"),
    "stub_l": Dim(6.0, "est.", "+-2"),
}
L, H, T = d["l"].value, d["h"].value, d["t"].value
so, si, sl = d["stub_od"].value, d["stub_id"].value, d["stub_l"].value
plate = cq.Workplane("XZ").rect(L, H).extrude(T / 2, both=True).edges("|Y").fillet(3)
# channels: along x from the left-edge stubs, and along z from the top-edge stubs, at mid-thickness
nt, ns = int(d["n_top"].value), int(d["n_side"].value)
xs = [-L / 2 + (i + 1) * L / (nt + 1) for i in range(nt)]
zs = [-H / 2 + (i + 1) * H / (ns + 1) for i in range(ns)]
for x in xs:
    plate = plate.union(cq.Workplane("XY").workplane(offset=H / 2 - 1).center(x, 0).circle(so / 2).extrude(sl + 1))
for z in zs:
    plate = plate.union(cq.Workplane("YZ").workplane(offset=-L / 2 - sl).center(0, z).circle(so / 2).extrude(sl + 1))
for x in xs:  # blind channels from the top stubs down to 8 mm from the bottom
    plate = plate.cut(cq.Workplane("XY").workplane(offset=-H / 2 + 8).center(x, 0).circle(si / 2).extrude(H - 8 + sl + 1))
for z in zs:  # blind channels from the side stubs to 8 mm from the far edge, offset in y so they pass the others
    plate = plate.cut(cq.Workplane("YZ").workplane(offset=-L / 2 - sl - 1).center(0, z).circle(si / 2).extrude(L - 8 + sl + 1)
                      .translate((0, 0, 0)))
part = Part(
    slug="dtt-nbi-am-acceleration-grid",
    name="Reduced-size LPBF CuCrZr 'Hyperlens' acceleration-grid prototype for a neutral beam injector (DTT NBI R&D)",
    catalog_id="dtt-nbi-am-acceleration-grid", material="CuCrZr", process="LPBF", grade="D",
    grade_reason="only a photo is published (S1 fig. 3): a plate with tube stubs along two edges. Size, channels and "
                 "thickness are estimated; beam apertures are not visible in the as-built part and are not modeled.",
    sources=S, dims=d,
    plausible=["every dimension", "the internal channel routing"],
    pins_down=["LPBF CuCrZr on an EOS M280 (400 W fiber laser, nitrogen), > 99 % dense (S1)",
               "aged 550 C for 60 min: 165 HV0.3 and ~320 W/(m K) (S1)", "printed upright, slight overheating at the top; "
               "to be machined and tested (S1)"],
    still_guessed=["the grid's size, channels and any apertures"],
    min_wall=(T - si) / 2, min_hole=si, section_axis="y", section_at=0.0,
    method="A plate with five tube stubs along the top edge and five along one side, as in the photo, each feeding a blind "
           "channel through the plate's mid-thickness. The two channel sets cross in the model; the real routing is not "
           "published.",
    print_note="About 116 x 8 x 76 mm. Printed upright like the original, a full-size 11 mm tall strip of the top edge "
               "(stubs and channel starts) fits T3.",
    section_suggestion="the top 11 mm strip with the five stubs, full size",
    role="Water-cooled copper-alloy grid that accelerates the ion beam in a neutral beam injector.",
    view=(1, -1.6, 0.7),
)
finish(part, plate, HERE)
