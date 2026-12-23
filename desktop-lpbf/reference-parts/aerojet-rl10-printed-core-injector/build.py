"""Aerojet Rocketdyne RL10 core main injector made by selective laser melting, hot-fired on the XR708
development engine in March 2016 (RL10 Additive Manufacturing Study with the US Air Force and NASA Glenn).
Grade-D envelope: no geometry of the printed unit is public, so this draws an RL10-style 216-element coaxial
injector from NASA's RL10A-3-3A description. Reconstruction for issue 430; run with the CadQuery env.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
# ---- local helpers (kept in this file per the worker brief; _lib/refpart.py is shared and not edited) ----
def ring(n, r, phase_deg=0.0):
    """n points on a circle of radius r (mm), starting at phase_deg."""
    return [(r * math.cos(math.radians(phase_deg + 360.0 * i / n)),
             r * math.sin(math.radians(phase_deg + 360.0 * i / n))) for i in range(int(n))]


def cyl(r, h, base, direction=(0, 0, 1)):
    """A solid cylinder of radius r and length h from `base` along `direction`."""
    return cq.Solid.makeCylinder(r, h, cq.Vector(*base), cq.Vector(*direction))


def group(solids):
    """One compound of many tool solids, so a pattern costs one boolean."""
    return cq.Compound.makeCompound(list(solids))


def plenum(r_out, z0, h, r_in=0.0, posts=(), post_r=0.0):
    """A disc or annular cavity between z0 and z0 + h, with the element posts left standing (excluded)."""
    s = cq.Solid.makeCylinder(r_out, h, cq.Vector(0, 0, z0))
    if r_in > 0:
        s = s.cut(cq.Solid.makeCylinder(r_in, h, cq.Vector(0, 0, z0)))
    if posts:
        s = s.cut(group(cyl(post_r, h + 2, (x, y, z0 - 1)) for x, y in posts))
    return s


def annuli(pts, r_in, r_out, z0, h):
    """Annular slots (the fuel gap round each coaxial post), one solid per element."""
    return group(cyl(r_out, h, (x, y, z0)).cut(cyl(r_in, h + 2, (x, y, z0 - 1))) for x, y in pts)


def revolve_profile(pts):
    """Revolve an (r, z) polyline about the z axis (XZ workplane: local y is global z)."""
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


S = [
    Source("S1", "Aerojet Rocketdyne tests 3D printed injector in upper stage engine", "SpaceDaily", "2016-03-11",
           "https://www.spacedaily.com/reports/Aerojet_Rocketdyne_tests_3D_printed_injector_in_upper_stage_engine_999"
           ".html", "copyrighted, cited only", "the event: SLM core main injector on the XR708 RL10 development engine"),
    Source("S3", "RL10A-3-3A Rocket Engine Modeling Project (NASA TM-107318)", "NASA Lewis (Glenn) Research Center",
           "1997-01", "https://ntrs.nasa.gov/citations/19970010379", "US government work (public domain)",
           "section 2.5 and appendix E: 216 coaxial elements (outer row hydrogen only, 162 with LOX ribbon swirlers, "
           "inner row plain), central augmented spark igniter, transpiration-cooled Rigimesh face; Table 2.5.1 "
           "chamber 5.13 and throat 2.47 (inches, read as radii, see method)"),
    Source("S4", "Rocket engine's core main injector built using additive manufacturing completes tests",
           "Laser Focus World", "2016-03-16",
           "https://www.laserfocusworld.com/industrial-laser-solutions/article/14217026/rocket-engines-core-main-"
           "injector-built-using-additive-manufacturing-completes-tests", "copyrighted, cited only",
           "same event: SLM core main injector, XR708, RAMS program with the US Air Force and NASA Glenn"),
]
d = {
    "chamber_dia": Dim(2 * 5.13 * IN, "S3 Table 2.5.1 lists 'chamber diameter 5.13 in, throat diameter 2.47 in'; "
                                      "taken as radii (see method)", "+-0.1 in",
                       note="with radii the throat area is 19.2 in2 and Cf 1.85 x 482 psia x 19.2 in2 = 17 klbf, "
                            "the RL10A-3-3A's thrust; with diameters it would be 4.3 klbf"),
    "elements": Dim(216, "S3 section 2.5 (stated)", "exact", unit="count"),
    "h2_only_row": Dim(48, "est.: S3 says the outer row injects hydrogen only; 216 - 162 swirled - inner row 6 "
                           "leaves 48 for it", "+-6", unit="count"),
    "ring_layout": Dim("rings of 6k at r = 0.6k in, k = 1..8", "est.: equal spacing (about 0.63 in) that reproduces "
                                                                "216 = 6 + 162 + 48", "unknown"),
    "lox_bore": Dim(2.4, "est.: 168 LOX elements share about 30 lbm/s (S3) at about 50 psi drop", "+-0.6"),
    "post_od": Dim(4.1, "est.", "+-0.8"),
    "fuel_gap": Dim(0.75, "est.: hydrogen annulus", "+-0.3"),
    "h2_hole": Dim(3.0, "est.: outer-row hydrogen holes", "+-1"),
    "asi_port": Dim(0.75 * IN, "est.: center augmented spark igniter port (S3 places it at the face center)",
                    "+-0.25 in"),
    "faceplate_t": Dim(0.25 * IN, "est.: drawn solid; the real face is porous Rigimesh (S3)", "+-0.1 in"),
    "flange_od": Dim(13.0 * IN, "est.: bolt flange to the tube-bundle chamber", "+-1 in"),
    "dome_h": Dim(3.0 * IN, "est.: LOX dome height", "+-1 in"),
    "lox_inlet": Dim(2.0 * IN, "est.: LOX inlet bore", "+-0.5 in"),
}
Rc = d["chamber_dia"].value / 2
tf = d["faceplate_t"].value
hf, tip = 18.0, 10.0  # est.: hydrogen plenum and LOX/H2 bulkhead
zd = tf + hf + tip
H = d["dome_h"].value
RF = d["flange_od"].value / 2
prof = [(0, 0), (RF, 0), (RF, 15.0), (158.0, 15.0), (158.0, 45.0), (126.0, 45.0), (126.0, zd + 0.45 * H),
        (60.0, zd + H + 6.0), (25.0, zd + H + 6.0), (25.0, zd + H + 40.0), (0, zd + H + 40.0)]
body = revolve_profile(prof)
body = body.union(cq.Workplane("XY").add(cyl(35.0, 60.0, (95.0, 0, zd + 0.40 * H), (1, 0, 0.35))))  # LOX inlet boss

coax, h2 = [], ring(int(d["h2_only_row"].value), 8 * 0.6 * IN, 180.0 / 48)
for k in range(1, 8):
    coax += ring(6 * k, 0.6 * k * IN, 180.0 / (6 * k))
assert len(coax) + len(h2) == int(d["elements"].value)
ro, rb = d["post_od"].value / 2, d["lox_bore"].value / 2
rh = ro + d["fuel_gap"].value
ra = d["asi_port"].value / 2
body = body.cut(plenum(Rc - 3.0, tf, hf, r_in=ra + 2.0, posts=coax, post_r=ro))          # hydrogen plenum
body = body.cut(plenum(150.0, 8.0, 30.0, r_in=Rc + 5.0))                               # inlet manifold ring
body = body.cut(group(cyl(3.0, Rc + 8.0 - (Rc - 6.0), (Rc - 6.0, 0, tf + hf / 2), (1, 0, 0))
                      .rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 7.5 + 15.0 * i) for i in range(24)))
dome = revolve_profile([(ra + 4.0, zd), (120.0, zd), (120.0, zd + 0.45 * H), (55.0, zd + H),
                        (ra + 4.0, zd + H)])
body = body.cut(dome)                                                                   # LOX dome
body = body.cut(annuli(coax, ro, rh, -1.0, tf + 1.5))
body = body.cut(group(cyl(ro + 0.01, 1.5, (x, y, -1.0)) for x, y in coax))              # 0.5 mm post recess
body = body.cut(group(cyl(rb, zd + 2.0, (x, y, -1.0)) for x, y in coax))
body = body.cut(group(cyl(d["h2_hole"].value / 2, tf + 2.0, (x, y, -1.0)) for x, y in h2))
body = body.cut(cq.Workplane("XY").add(cyl(ra, zd + H + 42.0, (0, 0, -1.0))))           # igniter port
body = body.cut(cq.Workplane("XY").add(cyl(d["lox_inlet"].value / 2, 80.0, (95.0, 0, zd + 0.40 * H), (1, 0, 0.35))))
body = body.cut(group(cyl(5.0, 17.0, (x, y, -1.0)) for x, y in ring(36, RF - 9.0, 5.0)))
body = body.cut(cq.Workplane("XY").add(cyl(14.0, 40.0, (150.0, 0, 26.0), (1, 0, 0))))  # hydrogen inlet

part = Part(
    slug="aerojet-rl10-printed-core-injector",
    name="Aerojet Rocketdyne RL10 core main injector, SLM (XR708, 2016): RL10-style 216-element envelope",
    catalog_id="aerojet-rl10-printed-core-injector",
    material="IN625",
    process="LPBF",
    grade="D",
    grade_reason="nothing about the printed unit's geometry is public; the envelope and element count follow NASA's "
                 "description of the RL10A-3-3A injector (S3), with the ring layout, element sizes, dome and "
                 "manifold estimated.",
    sources=S,
    dims=d,
    plausible=["everything specific to the printed core (S1 and S4 give no geometry): element ring layout, element "
               "sizes, plenums, LOX dome, inlet manifold, flange and bolts", "material: the catalog row's Inconel "
               "is unconfirmed for the XR708 unit; IN625 is used for the mass estimate",
               "the porous Rigimesh face drawn as a solid plate"],
    pins_down=["216 coaxial elements: an outer hydrogen-only row, 162 swirled LOX elements and a plain inner row, "
               "round a central augmented spark igniter (S3)", "chamber diameter about 10.3 in (S3, read as radius 5.13 in)"],
    still_guessed=["which parts the printed 'core' covers (elements and manifolds are the likely scope)",
                   "all sizes except the chamber diameter"],
    min_wall=(d["post_od"].value - d["lox_bore"].value) / 2,
    min_hole=d["fuel_gap"].value,
    section_axis="y",
    section_at=1.3,
    view=(1.0, -1.2, 0.8),
    role="Main injector of the RL10 LOX/hydrogen upper-stage engine (Centaur, Delta Cryogenic Second Stage); in "
         "March 2016 Aerojet Rocketdyne fired an RL10 development engine (XR708) with a core main injector made by "
         "selective laser melting, under the RL10 Additive Manufacturing Study with the US Air Force and NASA Glenn "
         "(S1, S4). The injector feeds a tube-wall chamber of about 10.3 in diameter through 216 coaxial elements "
         "round a central spark igniter (S3).",
    method="""
1. Element count and kinds, the central igniter and the Rigimesh face from S3 (NASA TM-107318).
2. Chamber diameter: S3 Table 2.5.1 prints 'chamber diameter 5.13 in, throat diameter 2.47 in'. Read as
   diameters these give a 4.3 klbf engine at the stated 482 psia; read as radii they give 17 klbf, the
   RL10A-3-3A's thrust, so the radii reading (10.26 in chamber) is used.
3. Ring layout estimated: rings of 6k elements at 0.6k in (k = 1..8) give 216 with equal 0.63 in spacing and an
   outer row of 48, matching 216 = 48 hydrogen-only + 162 swirled + 6 plain.
4. Element sizes from flow (about 30 lbm/s LOX over 168 elements at about 50 psi drop), dome and manifold are
   plausible (D).
""",
    section_suggestion="a 35 mm-wide, 15 mm-tall face segment with 7-9 coaxial elements and the hydrogen plenum, on "
                       "the D40 plate",
    print_note="""
At 330 mm across the envelope needs about 0.10 scale for FT-1. A full-size face segment (2.4 mm LOX bores in
4.1 mm posts, 0.75 mm hydrogen gaps) fits the D40 plate; the 0.75 mm annulus is near FT-1's powder-clearing
limit (est.).
""",
)

if __name__ == "__main__":
    # the half-space cut for the section view returned the uncut solid on this shape (tried y and x planes), so
    # only the isometric view is rendered
    finish(part, body, HERE, tol=0.1, angtol=0.3, section=False)
