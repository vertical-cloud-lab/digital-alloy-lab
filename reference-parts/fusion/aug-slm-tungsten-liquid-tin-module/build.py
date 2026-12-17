"""ASDEX Upgrade liquid tin module (LTM): a 40 x 16 x 25 mm tungsten block made by selective laser melting, whose top
1.5 mm was printed porous (lower laser energy density) as a capillary porous structure that holds about 1.5 g of liquid
tin; exposed in AUG's outer divertor on the divertor manipulator in 2022 after GLADIS tests.
Grade B: the envelope and the porous-layer thickness are stated (S1, S2, S3); the cartridge-heater bore is read from
S2 fig. 4 and the thermocouple holes from S1 fig. 1. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Performance of a liquid Sn divertor target during ASDEX Upgrade L-mode and H-mode operation "
           "(Nucl. Mater. Energy 37 (2023) 101522)", "Eindhoven University of Technology, DIFFER, IPP Garching", "2023",
           "https://doi.org/10.1016/j.nme.2023.101522", "CC BY 4.0",
           "fig. 1 drawing (40, 16, 25, 1.5 mm; cartridge heater; holes for thermocouples; spring clamp 66 x 54 x 13 mm); "
           "1.5 mm CPS layer, porosity 0.37, pore radius 23 um, about 1.5 g Sn; 40 x 16 mm face flush with the TZM tile"),
    Source("S2", "Predictive and interpretative modelling of ASDEX-Upgrade liquid metal divertor experiment "
           "(Fusion Eng. Des. 2023, 113886; accepted manuscript)", "IPP Prague (CAS), Eindhoven University of Technology, "
           "DIFFER, IPP Garching", "2023", "https://doi.org/10.1016/j.fusengdes.2023.113886",
           "accepted manuscript, cited only",
           "40 x 16 x 25 mm module; 1.5 mm CPS (porosity 0.37) on a 23.5 mm solid AM W bulk (porosity 0.12); drilled "
           "heater hole; fig. 4 heater band about 3.3-9.8 mm below the surface, centered across the 16 mm width"),
    Source("S3", "Design and GLADIS testing of a liquid tin divertor module prior to exposure in ASDEX Upgrade "
           "(Nucl. Mater. Energy 2023, 101528; abstract)", "Eindhoven University of Technology, DIFFER, IPP Garching",
           "2023", "https://doi.org/10.1016/j.nme.2023.101528", "CC BY 4.0 (abstract read)",
           "SLM, 1.5 mm porous W layer on solid W bulk; 16 x 40 mm2 plasma-facing area; 1.54 g Sn; GLADIS 2-8 MW/m2, "
           "1-10 s"),
]
d = {
    "len": Dim(40.0, "S1 fig. 1 and S2: 40 x 16 x 25 mm", "+-0"),
    "wid": Dim(16.0, "S1 fig. 1 and S2: 40 x 16 x 25 mm", "+-0"),
    "height": Dim(25.0, "S1 fig. 1 and S2: 40 x 16 x 25 mm", "+-0"),
    "cps_t": Dim(1.5, "S1 fig. 1, S2, S3: 1.5 mm porous W layer (porosity 0.37) on the solid bulk (the same "
                 "solid in the model)", "+-0"),
    "heater_d": Dim(6.5, "S2 fig. 4: heater band from about 3.3 to 9.8 mm below the surface (square proxy of the "
                    "circular hole); est.", "+-1"),
    "heater_z": Dim(6.6, "S2 fig. 4: heater center about 6.6 mm below the plasma face; est.", "+-1"),
    "heater_depth": Dim(36.0, "est.: blind bore from one 16 mm end face (S1 fig. 1 shows the heater entering at one "
                        "end and running nearly the full length)", "+-4"),
    "tc_d": Dim(1.6, "est.: thermocouple holes (S1 fig. 1 'Hole for TC')", "+-0.5"),
    "tc_depth": Dim(12.0, "est.: TC holes drilled up from the bottom face, ending below the heater (S1 fig. 1)", "+-3"),
    "tc_x": Dim(12.0, "est.: TC holes about 12 mm either side of the center (S1 fig. 1)", "+-3"),
}
L, W, H = d["len"].value, d["wid"].value, d["height"].value
hd, hz, hdep = d["heater_d"].value, d["heater_z"].value, d["heater_depth"].value
tcd, tcdep, tcx = d["tc_d"].value, d["tc_depth"].value, d["tc_x"].value

body = cq.Workplane("XY").box(L, W, H, centered=(True, True, False))
# cartridge-heater bore, blind from the -x end face, along the 40 mm length
heater = (cq.Workplane("YZ").workplane(offset=-L / 2).center(0, H - hz).circle(hd / 2).extrude(hdep))
body = body.cut(heater)
for sx in (-1, 1):  # thermocouple holes up from the bottom face
    body = body.cut(cq.Workplane("XY").center(sx * tcx, 0).circle(tcd / 2).extrude(tcdep))

part = Part(
    slug="aug-slm-tungsten-liquid-tin-module",
    name="ASDEX Upgrade liquid tin module: SLM tungsten block with a 1.5 mm porous (capillary) top layer",
    catalog_id="aug-slm-tungsten-liquid-tin-module", material="W", process="LPBF", grade="B",
    grade_reason="the 40 x 16 x 25 mm envelope and the 1.5 mm porous layer are stated in all three sources; the heater "
                 "bore is read from S2 fig. 4 and the thermocouple holes from S1 fig. 1.",
    sources=S, dims=d,
    plausible=["heater bore depth and which end it enters", "thermocouple hole size, depth and positions",
               "the spring-clamp notches on the sides (not modeled)"],
    pins_down=["40 x 16 x 25 mm W block, 1.5 mm porous layer (porosity 0.37, pore radius 23 um) on a 23.5 mm bulk "
               "(porosity 0.12) (S1, S2)", "selective laser melting; the porosity set by lowering the laser's volumetric "
               "energy density (S1, S3)", "about 1.5 g Sn; 40 x 16 mm face flush with the surrounding TZM tile (S1)"],
    still_guessed=["the clamp interface", "the heater bore's exact size and depth"],
    min_wall=hz - hd / 2, min_hole=tcd, section_axis="y",
    method="Box 40 x 16 x 25 mm. A blind cartridge-heater bore runs along the length from one end at the depth S2's "
           "fig. 4 shows; two thermocouple holes come up from the bottom face. The porous top layer is the same solid in "
           "the model.",
    print_note="The whole block is 25 mm tall: print the top 11 mm (40 x 16 x 11 mm) face up on T3, the top 1.5 mm with "
               "a lowered energy density as in S1, so the coupon carries the porous layer, the dense bulk and the heater "
               "bore (open at one end).",
    section_suggestion="the top 11 mm (40 x 16 x 11 mm): porous layer, bulk and heater bore",
    role="Tin-filled tungsten capillary porous structure exposed as a liquid-metal divertor target in ASDEX Upgrade.",
    view=(-1.2, -1.3, 0.9),
)
finish(part, body, HERE)
