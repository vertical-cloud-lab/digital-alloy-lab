"""DIII-D high-field-side lower hybrid current drive (HFS LHCD) launcher: the grill end of one of the eight coupler
modules, laser powder bed fusion GRCop-84 copper. Each module splits 4.6 GHz power six ways toroidally and four ways
poloidally into 24 apertures (192 in the launcher) on the center post at the midplane; installed in 2024.
Grade C: the aperture size, the 6 x 4 split, the 0.5 mm walls and the two-wall septa are stated (S1-S3) and the pitch
follows from the stated phasing; the module depth is estimated, and only the grill end is modeled (the traveling-wave
splitters, windows, phase shifters, junctions and S-bend behind it are not). Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "DIII-D High Field Side Lower Hybrid Current Drive Experiment Overview (EPJ Web Conf. 346, 02023)",
           "MIT Plasma Science and Fusion Center, General Atomics", "2026",
           "https://doi.org/10.1051/epjconf/202634602023", "CC BY 4.0",
           "8 modules at the midplane, six 4-way splitters each; launcher, floor and center-post waveguides AM GRCop-84; "
           "tri-junction 0.5 mm wall, S-bend 1.5 mm wall; septa are two 0.5 mm walls; 45 of 192 apertures melted by NB "
           "shine-through in FY2024; module about 4.5 cm wide ('half a launcher module or 2.25 cm')"),
    Source("S2", "Design, Manufacturing, and Installation of DIII-D Lower Hybrid Current Drive Outer Wall Waveguides and "
           "Expandable Vacuum Interface (EPJ Web Conf. 346, 03018)", "MIT Plasma Science and Fusion Center", "2026",
           "https://doi.org/10.1051/epjconf/202634603018", "CC BY 4.0",
           "modules built from thin-walled (~0.5 mm) waveguide sections pulse-laser welded together; 44 weld joints per "
           "module; low-cycle fatigue of the laser welds is the leading leak cause"),
    Source("S3", "A high field side multijunction launcher with aperture impedance matching for lower hybrid current drive "
           "in DIII-D advanced tokamak plasmas (Nucl. Fusion 59 (2019) 096003; accepted manuscript)",
           "MIT Plasma Science and Fusion Center, General Atomics", "2019",
           "https://doi.org/10.1088/1741-4326/ab22c8", "CC BY-NC-ND 4.0 (accepted manuscript), cited only",
           "6-way toroidal by 4-way poloidal split per module; 5 mm aperture design chosen; aperture height of a WR-187 "
           "guide (47.56 mm); radial build restricted to 75 mm; 1 mm recess behind graphite limiter guides; n|| = 2.7"),
    Source("S4", "Fracture characteristics and heat treatment of laser powder bed fusion additively manufactured GRCop-84 "
           "copper (Mater. Sci. Eng. A 2021, 141690; accepted manuscript)", "MIT Plasma Science and Fusion Center", "2021",
           "https://www.osti.gov/servlets/purl/1977462", "accepted manuscript, cited only",
           "LPBF on a Concept Laser M2; build plates of LPBF poloidal RF power dividers and phase shifters (fig. 1)"),
]
d = {
    "ap_w": Dim(5.0, "S3: 'A 5mm aperture design ... is chosen' (toroidal width)", "+-0"),
    "ap_h": Dim(47.56, "S3: aperture height of a WR-187 waveguide, 47.56 mm (poloidal)", "+-0"),
    "n_tor": Dim(6, "S1, S3: six-way toroidal split per module", "+-0", unit="count"),
    "n_pol": Dim(4, "S1, S3: four-way poloidal split per module", "+-0", unit="count"),
    "wall": Dim(0.5, "S1, S2: thin walls about 0.5 mm (outer walls of the module)", "+-0.1"),
    "septum": Dim(1.0, "S1: septa formed by two 0.5 mm walls; S3 eq. (1) with 90-degree phasing, n|| = 2.7 and 4.6 GHz "
                  "gives a 6.0 mm aperture pitch, so 1.0 mm septa", "+-0.1"),
    "row_septum": Dim(1.0, "est.: poloidal septa taken as two 0.5 mm walls too", "+-1"),
    "depth": Dim(50.0, "est.: modeled grill depth; S3 limits the launcher's radial build to 75 mm", "+-15"),
}
aw, ah = d["ap_w"].value, d["ap_h"].value
nt, npol = int(d["n_tor"].value), int(d["n_pol"].value)
wt, sp, rsp, D = d["wall"].value, d["septum"].value, d["row_septum"].value, d["depth"].value
W = nt * aw + (nt - 1) * sp + 2 * wt          # toroidal width (y)
Hp = npol * ah + (npol - 1) * rsp + 2 * wt    # poloidal height (x)

# x = poloidal, y = toroidal, z = radial (the plasma-facing grill is the top face, z = D)
body = cq.Workplane("XY").box(Hp, W, D, centered=(True, True, False)).val()
holes = []
for i in range(nt):
    y = -W / 2 + wt + aw / 2 + i * (aw + sp)
    for j in range(npol):
        x = -Hp / 2 + wt + ah / 2 + j * (ah + rsp)
        holes.append(cq.Solid.makeBox(ah, aw, D + 2, cq.Vector(x - ah / 2, y - aw / 2, -1)))
body = cq.Workplane("XY").add(body.cut(*holes))

part = Part(
    slug="diii-d-hfs-lhcd-grcop84-launcher-module",
    name="DIII-D high-field-side LHCD launcher: grill end of one LPBF GRCop-84 coupler module (24 apertures)",
    catalog_id="diii-d-hfs-lhcd-grcop84-launcher-module", material="GRCop-84", process="LPBF", grade="C",
    grade_reason="aperture size, the 6 x 4 split, the 0.5 mm walls and two-wall septa are stated (S1-S3) and the pitch "
                 "follows from S3's phasing equation; the depth is estimated and only the grill end of the module is "
                 "modeled.",
    sources=S, dims=d,
    plausible=["the 50 mm grill depth", "the poloidal septa", "straight aperture guides through the whole depth (the "
               "real ones turn into traveling-wave splitters behind the face)"],
    pins_down=["24 apertures per module, 5 x 47.56 mm, 6 toroidal by 4 poloidal (S1, S3)", "about 0.5 mm walls, septa of "
               "two 0.5 mm walls, 44 laser weld joints per module (S1, S2)", "LPBF GRCop-84 on a Concept Laser M2 (S4); "
               "1 mm TZM noses brazed to the apertures (not modeled)"],
    still_guessed=["the splitter internals (stubs 6 mm, irises 4 mm in S3), vacuum windows, phase shifters, bi- and "
                   "tri-junctions and the S-bend behind the grill", "the module's mounting to the center post"],
    min_wall=wt, min_hole=aw, section_axis="y", section_at=3.0,  # through the middle of an aperture column
    method="Rectangular block, 6 x 4 apertures of 5 x 47.56 mm at a 6.0 mm toroidal pitch, with 0.5 mm outer walls and "
           "1.0 mm septa (two 0.5 mm walls in the installed modules), run straight through the modeled 50 mm depth. The "
           "printed traveling-wave splitters and phase shifters behind the grill are left out.",
    print_note="The grill is 194 x 36 mm: print a full-size 11 mm deep slice of two rows (about 98 x 36 x 11 mm) on T3 to "
               "test 0.5 mm walls and 1 mm septa over 47.6 mm tall slots.",
    section_suggestion="two rows of apertures, 11 mm deep from the face (about 98 x 36 x 11 mm)",
    role="Phased-array waveguide grill launching 4.6 GHz lower hybrid waves from DIII-D's high-field side for "
         "off-axis current drive.",
    view=(1, -1.4, 1.1),
)
finish(part, body, HERE)
