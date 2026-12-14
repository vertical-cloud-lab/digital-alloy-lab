"""ESA / Airbus 3D-printed platinum-rhodium thruster chamber and nozzle for a 10 N hydrazine monopropellant thruster
(AMTAC project, hot-fired 2015: 618 ignitions, throat to 1253 C). Dimensions are not published; this is a plausible
axisymmetric chamber and conical nozzle sized from the 10 N thrust. Issue 430.
Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "3D printed platinum thruster chamber and nozzle", "ESA", "2015-06",
           "https://esa.int/ESA_Multimedia/Images/2015/06/3D-printed_platinum_thruster_chamber_and_nozzle",
           "copyrighted, cited only (photo not used; page returned 404 at fetch, content from search summaries)",
           "first 3D-printed platinum-rhodium chamber and nozzle for a 10 N hydrazine thruster; laser powder-bed fusion"),
    Source("S2", "Hot fire tests completed on world's first 3D-printed spacecraft thruster (trade press)",
           "Aerospace Technology / Phys.org", "2015-06", "https://phys.org/news/2015-06-hot-world-3d-printed-platinum-thruster.html",
           "copyrighted, cited only", "Airbus Lampoldshausen test: 618 ignitions, over an hour of firing, throat to 1253 C; "
           "powder by Heraeus, process oversight by Fraunhofer institutes"),
]
d = {
    "thrust": Dim(10.0, "S1 (10 N class)", "exact", unit="N"),
    "p_c": Dim(8.0, "plausible chamber pressure for a hydrazine 10 N thruster", "+-3", unit="bar"),
    "cf": Dim(1.6, "plausible vacuum-ish thrust coefficient for a conical nozzle", "+-0.2", unit="-"),
    "chamber_id": Dim(12.0, "plausible catalyst-bed diameter", "+-3"),
    "chamber_len": Dim(26.0, "plausible catalyst-bed length", "+-8"),
    "contraction": Dim(45.0, "plausible half-angle of the convergent", "+-10", unit="deg"),
    "div_half": Dim(15.0, "plausible half-angle of the conical nozzle", "+-3", unit="deg"),
    "eps": Dim(40.0, "plausible expansion ratio for a 10 N thruster", "+-15", unit="-"),
    "wall": Dim(0.6, "plausible thin Pt-Rh wall (an expensive metal, thin by design)", "+-0.3"),
    "flange_od": Dim(24.0, "plausible injector flange", "+-5"),
    "flange_thk": Dim(2.5, "plausible", "+-1"),
}
F, Pc, CF = d["thrust"].value, d["p_c"].value, d["cf"].value
At = F / (CF * Pc * 1e5) * 1e6  # mm2
rt = math.sqrt(At / math.pi)
rc = d["chamber_id"].value / 2
Lc = d["chamber_len"].value
ac, ad = math.radians(d["contraction"].value), math.radians(d["div_half"].value)
re = rt * math.sqrt(d["eps"].value)
t = d["wall"].value
z_t = Lc + (rc - rt) / math.tan(ac)
z_e = z_t + (re - rt) / math.tan(ad)
inner = [(0, 0), (rc, 0), (rc, Lc), (rt, z_t), (re, z_e), (0, z_e)]
# outer skin = inner offset radially by the wall (approx; normal thickness a little under t on the cones)
outer = [(0, 0), (rc + t, 0), (rc + t, Lc - 0.0), (rt + t / math.sin(ac) * 0 + t, z_t), (re + t, z_e), (0, z_e)]
sol_out = cq.Workplane("XZ").polyline([(0, -d["flange_thk"].value), (d["flange_od"].value / 2, -d["flange_thk"].value),
                                        (d["flange_od"].value / 2, 0), (rc + t, 0), (rc + t, Lc), (rt + t, z_t), (re + t, z_e), (0, z_e)]
                                       ).close().revolve(360, (0, 0, 0), (0, 1, 0))
sol_in = cq.Workplane("XZ").polyline([(0, -d["flange_thk"].value - 1), (rc, -d["flange_thk"].value - 1)] + inner[1:5] + [(re, z_e + 1), (0, z_e + 1)]
                                      ).close().revolve(360, (0, 0, 0), (0, 1, 0))
solid = sol_out.cut(sol_in)
# bolt holes in the flange
solid = solid.cut(cq.Workplane("XY").workplane(offset=-d["flange_thk"].value).polarArray(d["flange_od"].value / 2 - 2.5, 45, 360, 4)
                  .circle(1.1).extrude(d["flange_thk"].value))
# throat reinforcement ring (hot spot, plausible)
ring = (cq.Workplane("XY").workplane(offset=z_t - 2).circle(rt + t + 1.6).circle(rt + t * 0.5).extrude(4))
solid = solid.union(ring.cut(sol_in))

part = Part(
    slug="esa-printed-platinum-rhodium-10n-chamber",
    name="ESA / Airbus printed Pt-Rh 10 N thruster chamber and nozzle (plausible axisymmetric reconstruction)",
    catalog_id="esa-printed-platinum-rhodium-10n-chamber",
    material="platinum-rhodium", process="LPBF", grade="D",
    grade_reason="S1 and S2 give thrust class, material and test record but no dimensions; sizes are derived from "
                 "10 N, an assumed 8 bar and a conical nozzle.",
    sources=S, dims=d,
    plausible=[f"throat radius {rt:.2f} mm from F = CF Pc At (assumed Pc 8 bar, CF 1.6); chamber 12 x 26 mm; 45 deg "
               f"convergent, 15 deg conical nozzle, expansion ratio 40, 0.6 mm wall, injector flange, throat ring"],
    pins_down=["10 N class hydrazine thruster chamber and nozzle printed in platinum-rhodium (S1)",
               "hot-fire record: 618 ignitions, throat up to 1253 C (S2)"],
    still_guessed=["all dimensions, wall thickness, catalyst-bed retention, injector interface"],
    min_wall=t, min_hole=2 * rt, section_axis="y", view=(1.3, -1.0, 0.5),
    role="Combustion chamber and nozzle of a spacecraft hydrazine monopropellant thruster: hydrazine decomposes in "
         "a catalyst bed in the chamber and the hot gas expands through the nozzle; Pt-Rh withstands 1200 C+.",
    method=f"""
1. F = CF * Pc * At with an assumed Pc = 8 bar and CF = 1.6 gives At = {At:.1f} mm^2, a throat diameter of {2 * rt:.2f} mm.
2. Chamber 12 mm bore x 26 mm; 45 deg convergent; 15 deg half-angle conical diverging nozzle to an exit radius of
   throat radius x sqrt(40) = {re:.1f} mm; 0.6 mm wall; a 24 mm injector flange; a throat ring for the hot spot.
3. No evidence beyond the press record; every size is plausible.
""",
    section_suggestion="the injector flange and first 15 mm of the chamber (24 mm across), full size on the D40 plate",
    print_note=f"""
The part is 24 mm across the flange and {z_e + d['flange_thk'].value:.0f} mm long. The 15 mm builds of the D40 plate take the whole part
only at 0.23 scale if stood upright; the helper's 0.52x is for a best orientation (walls would then be 0.3 mm).
Better: print the flange and first 15 mm of the chamber (24 mm across, 0.6 mm wall) at full size on
the D40 plate to check thin-wall quality in the bore, or the throat region (z = 22 to 37 mm) at full size to see the
1.6 mm radius throat and its 0.6 mm wall. Build with the flange down, axis vertical: the 15 deg diverging cone
(a 75 deg overhang from vertical) is printable only as a thin shell and will be rough. Platinum-rhodium is not an
FT-1 alloy: use 316L or IN625 as a stand-in for geometry.""",
)
if __name__ == "__main__":
    finish(part, solid, HERE, tol=0.05, angtol=0.2)
