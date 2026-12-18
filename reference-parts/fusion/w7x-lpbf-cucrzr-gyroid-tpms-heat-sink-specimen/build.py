"""Wendelstein 7-X divertor tile cooling: LPBF CuCrZr heat-sink specimen with a gyroid (TPMS) turbulence promoter,
printed by Fraunhofer IGCV for IPP, hydraulically tested at Politecnico di Milano against CFD, with a high-heat-flux
test in JUDITH at Forschungszentrum Juelich planned for the end of 2026 (10 to 20 MW/m2 in 1 MW/m2 steps) (S1).
Grade B: the 100 mm gyroid section, the 25 mm inlet and outlet transitions, the 10 mm height, the 50 mm width, the
10 x 10 x 5 mm unit cell and the 1.2 mm wall are stated in S1's text and fig. 6; the shell wall and the port size are
estimated. The gyroid is a stair-stepped stand-in (0.5 mm layers, see _lib/tpms.py), not nTop's smooth surface.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
import refpart  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
from tpms import gyroid_level_for_thickness, gyroid_sheet_layers  # noqa: E402

S = [
    Source("S1", "Design, manufacture, test and simulations of W7-X divertor tiles realized in Additive Manufacturing "
           "(MSc thesis, Energy and Nuclear Engineering)", "Politecnico di Torino, with IPP Greifswald", "2026",
           "https://webthesis.biblio.polito.it/41052/1/tesi.pdf", "thesis, cited only",
           "sec. 2.1 and fig. 6: sample 100 mm along the flow, 25 mm empty inlet and outlet sections, 10 mm high, 50 mm "
           "wide; fig. 7-8: gyroid from nTop, unit cell 10 x 10 x 5 mm, wall 1.2 mm, shifted so the first channel meets "
           "the inlet; fig. 9: the printed CuCrZr sample on its build plate (printed by Fraunhofer IGCV, ref. 29), "
           "roughness 30 um, heat treated; sec. 2.2: water at 30 C, 10 bar, nominal 0.5 kg/s (Re about 7000); "
           "sec. 2.5.3: JUDITH HHF test at FZJ planned for end 2026, 10-20 MW/m2 in 1 MW/m2 steps, predicted 2.67 bar "
           "pressure drop at 0.5 kg/s; sec. 2.5.4 and fig. 23: pressure drop measured at Politecnico di Milano "
           "agrees with CFD without a roughness model"),
    Source("S2", "Design of a 10 MW/m2-heat-flux removal system for a W7-X divertor tile using triply periodic minimal "
           "surfaces (Case Studies in Thermal Engineering 63, 105405)", "Politecnico di Torino, Politecnico di Milano",
           "2024", "https://doi.org/10.1016/j.csite.2024.105405", "CC BY 4.0 (cited only)",
           "the gyroid tile design the specimen follows (10 x 10 x 5 mm cell), as summarized in S1 sec. 1 and 2.1"),
    Source("S3", "Tungsten based divertor development for Wendelstein 7-X (Nucl. Mater. Energy 37, 101506)",
           "IPP and partners", "2023", "https://doi.org/10.1016/j.nme.2023.101506", "CC BY 4.0 (cited only)",
           "context: the W7-X tungsten divertor's CuCrZr heat sink, made by LPBF or by diffusion welding of machined "
           "plates; 10 MW/m2 steady state design load"),
]
d = {
    "gy_len": Dim(100.0, "S1 sec. 2.1, fig. 6: 100 mm along the main flow direction (the gyroid section)", "+-0"),
    "tr_len": Dim(25.0, "S1 sec. 2.1, fig. 6: 25 mm empty sections at the inlet and at the outlet", "+-0"),
    "ch_h": Dim(10.0, "S1 sec. 2.1, fig. 6: height 10 mm, read as the gyroid channel (two 5 mm cells)", "+-2",
                note="the drawing does not say whether 10 and 50 mm are inside or outside the shell; inside fits a whole "
                     "number of cells (10 x 5 x 2)"),
    "ch_w": Dim(50.0, "S1 sec. 2.1, fig. 6: width 50 mm, read as the gyroid channel (five 10 mm cells)", "+-3"),
    "cell_x": Dim(10.0, "S1 sec. 2.1: unit cell 10 x 10 x 5 mm (10 mm along the flow)", "+-0"),
    "cell_y": Dim(10.0, "S1 sec. 2.1: unit cell 10 x 10 x 5 mm (10 mm across)", "+-0"),
    "cell_z": Dim(5.0, "S1 sec. 2.1: unit cell 10 x 10 x 5 mm (5 mm in height)", "+-0"),
    "gy_wall": Dim(1.2, "S1 sec. 2.1: gyroid wall thickness 1.2 mm (sheet gyroid; level set chosen for a 1.2 mm mean "
                        "wall)", "+-0"),
    "shell": Dim(1.5, "est.: shell wall around the channel (not given; S1 fig. 8 shows a thin shell)", "+-0.7"),
    "port_id": Dim(10.0, "est.: round inlet and outlet bore at the end of each transition (S1 fig. 6, scaled by eye)",
                   "+-3"),
    "stub_len": Dim(8.0, "est.: straight tube stub beyond each transition (S1 fig. 6)", "+-4"),
    "layer": Dim(0.5, "modeling step of the stair-stepped gyroid stand-in (not a property of the part)", "+-0"),
}
v = {k: x.value for k, x in d.items()}
L, TL, H, W, s = v["gy_len"], v["tr_len"], v["ch_h"], v["ch_w"], v["shell"]
cell = (v["cell_x"], v["cell_y"], v["cell_z"])
rp = v["port_id"] / 2
ro = rp + s
zc = H / 2

# shell around the gyroid channel, open at both ends
shell = (cq.Workplane("XY").box(L, W + 2 * s, H + 2 * s, centered=False).translate((0, -W / 2 - s, -s))
         .cut(cq.Workplane("XY").box(L + 2, W, H, centered=False).translate((-1, -W / 2, 0))))


def transition(x0, sign):
    """Hollow loft from the channel's rectangle at x0 to a round port TL further out (sign -1: inlet, +1: outlet)."""
    outer = (cq.Workplane("YZ").workplane(offset=x0).center(0, zc).rect(W + 2 * s, H + 2 * s)
             .workplane(offset=sign * TL).circle(ro).loft(combine=True))
    inner = (cq.Workplane("YZ").workplane(offset=x0).center(0, zc).rect(W, H)
             .workplane(offset=sign * TL).circle(rp).loft(combine=True))
    x1 = x0 + sign * TL
    stub = (cq.Workplane("YZ").workplane(offset=x1 if sign > 0 else x1 - v["stub_len"]).center(0, zc)
            .circle(ro).circle(rp).extrude(v["stub_len"]))
    return outer.cut(inner).union(stub)


body = shell.union(transition(0.0, -1)).union(transition(L, +1))
level = gyroid_level_for_thickness(v["gy_wall"], cell)
gy = gyroid_sheet_layers((0.0, L), (-W / 2, W / 2), (0.0, H), cell, level, dz=v["layer"], res=0.1, spline=True,
                         step=1.0)
# a compound of the shell and the layer prisms (gluing them into one solid went past the 3 GB build cap); the FT-1
# pieces are glued into single solids by make_print_sections.py, where the pieces are small enough
shape = cq.Workplane("XY").add(cq.Compound.makeCompound(list(body.vals()) + list(gy.Solids())))

# Half section at mid-height, built directly: the gyroid layers are already split at z = H/2, so only the shell needs
# a boolean (cutting the whole layered compound in refpart._section went past the 3 GB build cap).
low_shell = body.cut(cq.Workplane("XY").box(400, 400, 100, centered=(True, True, False)).translate((L / 2, 0, H / 2)))
low_gy = gyroid_sheet_layers((0.0, L), (-W / 2, W / 2), (0.0, H / 2), cell, level, dz=v["layer"], res=0.1,
                             spline=True, step=1.0)  # the same layers as the lower half of `gy`
cut_shape = cq.Workplane("XY").add(cq.Compound.makeCompound(list(low_shell.vals()) + list(low_gy.Solids())))
refpart._section = lambda _shape, _axis, _at=None: (cut_shape, (2, H / 2))

part = Part(
    slug="w7x-lpbf-cucrzr-gyroid-tpms-heat-sink-specimen",
    name="W7-X divertor tile cooling specimen: LPBF CuCrZr channel with a gyroid (TPMS) turbulence promoter "
         "(100 x 50 x 10 mm gyroid section, hydraulically tested)",
    catalog_id="w7x-lpbf-cucrzr-gyroid-tpms-heat-sink-specimen", material="CuCrZr", process="LPBF", grade="B",
    grade_reason="the gyroid section (100 x 50 x 10 mm), the 25 mm inlet and outlet transitions, the 10 x 10 x 5 mm "
                 "cell and the 1.2 mm wall are stated in S1's text and fig. 6-7; the shell wall, port size and the "
                 "gyroid's phase are estimated, and the gyroid is a stair-stepped stand-in.",
    sources=S, dims=d,
    plausible=["1.5 mm shell around the channel", "lofted rectangle-to-round transitions ending in 10 mm bores",
               "gyroid phase (S1 shifts it so the first channel meets the inlet; not reproduced)",
               "the gyroid drawn in 0.5 mm layers"],
    pins_down=["gyroid section 100 mm long, 25 mm inlet and outlet sections, 10 mm high, 50 mm wide (S1 fig. 6)",
               "gyroid unit cell 10 x 10 x 5 mm with 1.2 mm walls, from nTop (S1 sec. 2.1)",
               "LPBF CuCrZr printed by Fraunhofer IGCV, roughness 30 um, heat treated for conductivity (S1)",
               "pressure drop measured at Politecnico di Milano matches CFD without a roughness model (S1 fig. 23)"],
    still_guessed=["shell thickness and whether 10 and 50 mm are inside or outside the shell", "port diameter",
                   "which cell axis is the 5 mm one (taken as the height, giving two cells through the 10 mm channel)",
                   "how the heated face is closed (S1 fig. 9 shows one large face with the gyroid exposed)"],
    min_wall=v["gy_wall"], min_hole=3.0, section_axis="z", section_at=H / 2,
    method="Rectangular CuCrZr channel 100 mm long, 50 mm wide and 10 mm high inside a 1.5 mm shell (est.), filled with "
           "a sheet gyroid (cell 10 x 10 x 5 mm, so 10 x 5 x 2 cells; 1.2 mm wall from the level set). Lofted 25 mm "
           "transitions at each end take the flow from the rectangle to a round 10 mm port with an 8 mm stub (both "
           "est.). The gyroid is built in 0.5 mm layers traced from the level set (`_lib/tpms.py`).",
    print_note="Does not fit FT-1 whole (166 mm with transitions and stubs). Two full-size pieces are cut (print/): a "
               "30 x 30 x 11 mm field of the gyroid on the bottom shell, open at the top (T3), and a 20 x 20 x 13 mm "
               "column through the closed channel with both shells (D40). They test 1.2 mm TPMS walls over 10 x 10 x 5 "
               "mm cells, the gyroid's unsupported overhangs, a roof printed over the lattice, and powder removal "
               "from a closed lattice. Both are glued into single watertight solids (pieces.py).",
    section_suggestion="a 30 x 30 x 11 mm field of the gyroid on its bottom shell; a 20 x 20 x 13 mm closed column",
    role="Test article for a TPMS-cooled CuCrZr heat sink for W7-X divertor tiles: the gyroid raises heat transfer "
         "for a given pressure drop, and printing makes it possible.",
    view=(1, -1, 0.9),
)
finish(part, shape, HERE, angtol=0.5)
