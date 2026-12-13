"""Ursa Major Lynx solid rocket motor for Raytheon / US Army (two flights at NAWS China Lake, reported December
2024): metal additively manufactured motor case. Reconstruction for issue 430: grade D envelope of a printed
tactical SRM case with domes, polar boss and nozzle flange at an assumed 230 mm diameter; no dimensions are public.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402


S = [
    Source("S1", "Ursa Major's new 3D printed solid rocket motor completes successful flight test",
           "3D Printing Industry", "2024-12-19",
           "https://3dprintingindustry.com/news/ursa-majors-new-3d-printed-solid-rocket-motor-completes-successful-flight-test-235216/",
           "copyrighted, cited only", "long-range SRM made with Ursa Major's Lynx process (metal 3D printing with "
           "product-agnostic tooling), developed with Raytheon, flown twice at NAWS China Lake for the US Army; next "
           "flight 2025, qualification 2026; Ursa Major also printing the Navy Mk 104 dual-thrust motor"),
    Source("S2", "Ursa Major tests long-range rocket motor for Army as firm eyes growth", "Defense News", "2024-12-18",
           "https://www.defensenews.com/land/2024/12/18/ursa-major-tests-long-range-rocket-motor-for-army-as-firm-eyes-growth/",
           "copyrighted, cited only", "Ursa Major's CEO: the motor has a diameter of less than 10 inches and a range "
           "of less than 1,000 km; Raytheon program not named"),
    Source("S3", "RTX's Raytheon and Ursa Major conduct successful flight test (press release)", "RTX", "2024-12-18",
           "https://www.rtx.com/news/news-center/2024/12/18/rtxs-raytheon-and-ursa-major-conduct-successful-flight-test",
           "copyrighted, cited only", "advanced long-range solid rocket motor for the U.S. Army (Raytheon Land and Air "
           "Defense Systems, Tucson); nearly 300 static test fires in 2024; flight tests in 2025, qualification 2026"),
]
d = {
    "case_od": Dim(230.0, "est.: under the stated upper bound of 10 in (254 mm) (S2: 'a diameter of less than 10 "
                          "inches'); the exact size is not published", "230-254 (est.)"),
    "cyl_len": Dim(1000.0, "est.: cylindrical length", "unknown"),
    "wall": Dim(3.0, "est.: metal case wall for about 10 MPa at this diameter (thin-wall hoop stress about 380 MPa)",
                "+-1"),
    "dome_ratio": Dim(2.0, "est.: 2:1 ellipsoidal domes", "", unit="-"),
    "fwd_boss_r": Dim(30.0, "est.: forward polar boss (igniter port) radius", "+-10"),
    "fwd_boss_h": Dim(20.0, "est.", "+-8"),
    "aft_open_r": Dim(60.0, "est.: aft opening for the nozzle", "+-15"),
    "aft_flange_t": Dim(14.0, "est.: integral nozzle-attach flange", "+-5"),
    "aft_flange_w": Dim(18.0, "est.", "+-6"),
    "lug_l": Dim(60.0, "est.: launch lug / hanger", "+-20"),
    "lug_w": Dim(20.0, "est.", "+-6"), "lug_h": Dim(14.0, "est.", "+-5"),
    "mdp": Dim(10.0, "est.: maximum expected operating pressure used for the wall estimate", "unknown", unit="MPa"),
}
R, t, L = d["case_od"].value / 2, d["wall"].value, d["cyl_len"].value
b = R / d["dome_ratio"].value  # dome depth
rb, ra = d["fwd_boss_r"].value, d["aft_open_r"].value


def ell(r, z0, sign):
    """z of a 2:1 ellipsoidal dome surface at radius r (outer surface), measured from the dome's base plane z0."""
    return z0 + sign * b * math.sqrt(max(0.0, 1 - (r / R) ** 2))


n = 14
fwd = [(R * math.cos(math.pi / 2 * i / n), 0.0) for i in range(n + 1)]
fwd = [(r, ell(r, 0.0, -1)) for r, _ in fwd if r >= rb]
aft = [(R * math.cos(math.pi / 2 * i / n), 0.0) for i in range(n + 1)]
aft = [(r, ell(r, L, +1)) for r, _ in aft if r >= ra]
outer = list(reversed(fwd)) + aft  # from the forward boss out to the cylinder, along it, round the aft dome
inner = [(max(r - t, 1.0), z + (t if z < 0 else (-t if z > L else 0.0))) for r, z in outer]
loop = [(r, z) for r, z in outer] + [(r, z) for r, z in reversed(inner)]
case = cq.Workplane("XZ").polyline(loop).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()
z_f = outer[0][1]
z_a = outer[-1][1]
boss = cq.Solid.makeCylinder(rb + 8.0, d["fwd_boss_h"].value, cq.Vector(0, 0, z_f - d["fwd_boss_h"].value + 4.0))
boss_bore = cq.Solid.makeCylinder(rb - 6.0, d["fwd_boss_h"].value + 30.0, cq.Vector(0, 0, z_f - d["fwd_boss_h"].value - 2.0))
fl = cq.Solid.makeCylinder(ra + d["aft_flange_w"].value, d["aft_flange_t"].value, cq.Vector(0, 0, z_a - 4.0))
fl_bore = cq.Solid.makeCylinder(ra - 4.0, d["aft_flange_t"].value + 30.0, cq.Vector(0, 0, z_a - 20.0))
lugs = []
for zc in (0.25 * L, 0.75 * L):
    lugs.append(cq.Solid.makeBox(d["lug_w"].value, d["lug_h"].value + 2.0, d["lug_l"].value,
                                 cq.Vector(-d["lug_w"].value / 2, R - 2.0, zc - d["lug_l"].value / 2)))
body = case.fuse(boss, fl, *lugs).clean()
srm = body.cut(boss_bore.fuse(fl_bore)).clean()
srm = max(srm.Solids(), key=lambda s_: s_.Volume()) if hasattr(srm, "Solids") else srm
hoop = d["mdp"].value * R / t

part = Part(
    slug="ursa-major-lynx-srm-raytheon",
    name="Ursa Major Lynx solid rocket motor for Raytheon / US Army: metal additively manufactured motor case (envelope)",
    catalog_id="ursa-major-lynx-srm-raytheon",
    material="Ti-6Al-4V",
    process="AM (Lynx: metal printing with product-agnostic tooling; process not published)",
    grade="D",
    grade_reason="the only published size is an upper bound (S2: diameter under 10 in, range under 1,000 km); no "
                 "material, length or list of printed parts is public, so this is a generic printed tactical SRM case "
                 "(domes, polar boss, nozzle flange, launch lugs) at an assumed 230 mm diameter.",
    sources=S,
    dims=d,
    plausible=["the whole size: 230 mm diameter, 1.0 m cylinder, 3 mm wall", "2:1 ellipsoidal domes, a forward "
               "igniter boss, an aft nozzle-attach flange and two launch lugs", "that the case is the printed part "
               "(S1 says only that Lynx, a metal-printing process, made the motor)", "Ti-6Al-4V: no alloy is stated"],
    pins_down=["a long-range SRM made with Ursa Major's Lynx metal-printing process, developed with Raytheon and "
               "flown twice at NAWS China Lake for the US Army; a further flight planned for 2025 and qualification "
               "for 2026 (S1)", "diameter under 10 in (254 mm) and range under 1,000 km (S2); nearly 300 static "
               "fires in 2024 (S3)"],
    still_guessed=["every dimension (only the 10 in upper bound is public)", "which parts are printed", "the alloy",
                   "the propellant grain, liner, insulation and nozzle are not drawn"],
    min_wall=t,
    min_hole=None,
    section_axis="y",
    view=(1.0, -1.4, 0.6),
    role="Ursa Major's Lynx combines metal additive manufacturing with product-agnostic tooling so that several solid "
         "rocket motor designs can share one production line. A long-range SRM developed with Raytheon this way "
         "flew twice at Naval Air Weapons Station China Lake for the US Army (reported December 2024); the motor "
         "case carries the chamber pressure and the flight loads and holds the propellant grain (S1).",
    method=f"""
1. No dimensions are published. A 230 mm case with a 1.0 m cylinder is assumed for scale.
2. The wall (3 mm) is sized for an assumed 10 MPa maximum pressure: hoop stress {hoop:.0f} MPa, reasonable for a
   titanium alloy with margin. Domes are 2:1 ellipsoids with a forward boss and an aft flange; two launch lugs.
""",
    section_suggestion="a 10 mm-tall ring of the case wall (230 mm across) does not fit; a 100 mm arc of it with a "
                       "launch lug, 11 mm tall, fits the T3 plate",
    print_note="""
The assumed case is 230 mm across and 1.2 m long. FT-1 can take a 100 mm arc of the 3 mm wall with a launch lug
(11 mm tall) on the T3 plate, or the forward dome and boss at about 0.15x on the D40 plate as a shape model.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(srm), HERE, tol=0.1, angtol=0.3)
