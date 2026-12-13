"""NASA MSFC 2013 subscale LOX/GH2 injector printed in one piece (SLM Inconel; replaces four parts and five welds),
fired July 2013. NASA's own photos show it is the 32-element, 2.25 in shear-coax 1.2K lbf workhorse injector
(PC020 programs), so the geometry here is the same as nasa-1-2k-shear-coax-injector-pc020. Reconstruction for
issue 430. Every number is a Dim with its source; run with the CadQuery env: python build.py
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
    Source("S1", "Hot-Fire Tests Show 3-D Printed Rocket Parts Rival Traditionally Manufactured Parts",
           "NASA Marshall Space Flight Center", "2013-07-24",
           "https://www.nasa.gov/technology/manufacturing-materials-3-d-printing/hot-fire-tests-show-3-d-printed-rocket-"
           "parts-rival-traditionally-manufactured-parts/", "US government work (public domain)",
           "text (one piece vs four parts and five welds, 40 h build, 11 mainstage tests and 46 s, LOX/GH2); photos of "
           "the injector as printed and polished and a CT section (outline, ring pattern, posts, internal topology)"),
    Source("S2", "Additive Manufacturing of Liquid Rocket Engine Combustion Devices: A Summary of Process "
                 "Developments and Hot-Fire Testing Results (AIAA-2018-4625)", "NASA Marshall Space Flight Center",
           "2018", "https://ntrs.nasa.gov/citations/20180006344",
           "US government work, NTRS determination PUBLIC_USE_PERMITTED",
           "Table 1 (PC020B/C, 1.2K: shear coax, 32 elements, Dc 2.25 in, 720 psia, Inco 625, built 2012); Fig. 7 "
           "shows the same face ('1.2K LOX/Hydrogen Injector, first tested June 2013'); refs. 27-28 (acoustic-model "
           "cluster and spare-thruster test reports, April and June 2013)"),
]
d = {
    "face_dia": Dim(2.25 * IN, "S2 Table 1, Dc (stated 2.25 in), taken as the face OD", "+-0.02 in"),
    "elements": Dim(32, "S2 Table 1 (stated)", "exact", unit="count"),
    "ring_counts": Dim("12, 20", "S1 photo of the polished injector, counted (sum 32)", "+-2 per ring",
                       unit="count"),
    "ring_r_inner": Dim(14.5, "S1 photo, 0.52 of the face radius (vertical axis)", "+-1.5"),
    "ring_r_outer": Dim(21.0, "S1 photo, 0.72-0.74 of the face radius", "+-1.5"),
    "post_od": Dim(2.2, "S1 photo, posts about 25 of 650 px across the face", "+-0.4"),
    "post_protrusion": Dim(1.8, "S1 photo, posts stand proud of the face (est. from the side view)", "+-0.6"),
    "lox_bore": Dim(1.0, "est.: plausible shear-coax LOX bore in a 2.2 mm post", "+-0.3"),
    "fuel_gap": Dim(0.35, "est.: annular gap round each post (shear coax)", "+-0.15"),
    "film_holes": Dim(40, "S1 photo, ring of small holes at the face rim (about 20 visible)", "+-8",
                      unit="count"),
    "film_hole_d": Dim(0.5, "est.: as-printed film-cooling orifices", "+-0.2"),
    "center_recess_d": Dim(18.5, "S1 photo, central dimple 0.33 of the face", "+-2"),
    "center_recess_depth": Dim(7.0, "est.: conical dimple depth (shading in the photo)", "+-3"),
    "main_len": Dim(31.0, "S1 photo, cylinder 355 px (corrected for a 64 deg view) vs 650 px face", "+-4"),
    "flange_od": Dim(66.0, "S1 photo, rear flange slightly larger than the face", "+-4"),
    "flange_zone_len": Dim(18.5, "S1 photo, grooved flange zone", "+-3"),
    "rear_len": Dim(20.5, "S1 photo, stepped cone and inlet boss", "+-4"),
    "side_port": Dim(8.0, "S1 photo, side port bore on the cone (est. 5/16-7/16 in tube port)", "+-2"),
    "back_boss_od": Dim(22.0, "S1 photo, rear boss", "+-3"),
    "igniter_bore": Dim(6.0, "S1 CT image: a central tube runs the full length (est. size)", "+-2"),
    "faceplate_t": Dim(4.0, "S1 CT image, est.", "+-1.5"),
    "outer_wall": Dim(1.6, "S1 CT image: thin outer wall round an annular fuel passage (est.)", "+-0.6"),
}
Rf = d["face_dia"].value / 2
L1, LF, LR = d["main_len"].value, d["flange_zone_len"].value, d["rear_len"].value
z1, z2 = L1, L1 + LF
zb = z2 + LR
RF = d["flange_od"].value / 2
# revolved outline: face cylinder, grooved flange zone, stepped cone, rear boss
prof = [(0, 0), (Rf, 0), (Rf, z1), (30.0, z1), (30.0, z1 + 4.0), (28.0, z1 + 4.0), (28.0, z1 + 6.5), (30.0, z1 + 6.5),
        (30.0, z1 + 10.0), (28.0, z1 + 10.0), (28.0, z1 + 12.5), (RF, z1 + 12.5), (RF, z2), (26.0, z2),
        (26.0, z2 + 2.5), (25.0, z2 + 2.5), (18.0, z2 + 10.5), (d["back_boss_od"].value / 2, z2 + 10.5),
        (d["back_boss_od"].value / 2, zb), (0, zb)]
body = revolve_profile(prof)
# side port boss on the cone (LOX inlet) and a fuel inlet boss on the flange (plausible second port)
zp = z2 + 6.5
body = body.union(cq.Workplane("XY").add(cyl(6.5, 10.0, (17.0, 0, zp), (1, 0, 0))))

pts_in, pts_out = ring(12, d["ring_r_inner"].value, 15), ring(20, d["ring_r_outer"].value, 0)
pts = pts_in + pts_out
assert len(pts) == int(d["elements"].value)
ro, rb = d["post_od"].value / 2, d["lox_bore"].value / 2
rh = ro + d["fuel_gap"].value
tf = d["faceplate_t"].value
w = d["outer_wall"].value
# cavities: fuel plenum behind the faceplate (posts standing), annular fuel passage up the outer wall, LOX dome,
# upper LOX cavity inside the cone; all leave a 2 mm tube round the central igniter bore
body = body.cut(plenum(Rf - w, tf, 5.0, r_in=11.0, posts=pts, post_r=ro))
body = body.cut(plenum(Rf - w, tf + 4.0, z2 - 2.0 - (tf + 4.0), r_in=Rf - w - 2.0))
body = body.cut(plenum(Rf - w - 3.0, tf + 11.0, z2 - 2.0 - (tf + 11.0), r_in=5.0))
body = body.cut(plenum(15.0, z2 - 3.0, 12.0, r_in=5.0))
# protruding LOX posts, fuel gaps, LOX bores
body = body.union(cq.Workplane("XY").add(group(cyl(ro, d["post_protrusion"].value + 1.0,
                                                   (x, y, -d["post_protrusion"].value)) for x, y in pts)))
body = body.cut(annuli(pts, ro, rh, -0.5, tf + 1.0))
body = body.cut(group(cyl(rb, tf + 14.0, (x, y, -d["post_protrusion"].value - 1.0)) for x, y in pts))
# film-cooling holes at the rim, fed by the plenum
body = body.cut(group(cyl(d["film_hole_d"].value / 2, tf + 1.0, (x, y, -0.5))
                      for x, y in ring(int(d["film_holes"].value), Rf - w - 1.0, 4.5)))
# central conical dimple and the igniter bore up the axis to the rear boss
dimple = revolve_profile([(0, -0.5), (d["center_recess_d"].value / 2 + 0.3, -0.5),
                          (d["center_recess_d"].value / 2, 0), (3.0, d["center_recess_depth"].value),
                          (0, d["center_recess_depth"].value)])
body = body.cut(dimple)
body = body.cut(cq.Workplane("XY").add(cyl(d["igniter_bore"].value / 2, zb + 1.0, (0, 0, 1.0))))
body = body.cut(cq.Workplane("XY").add(cyl(5.0, 8.0, (0, 0, zb - 7.0))))
# LOX side port into the upper LOX cavity; fuel inlet through the flange into the annular passage
body = body.cut(cq.Workplane("XY").add(cyl(d["side_port"].value / 2, 20.0, (8.0, 0, zp), (1, 0, 0))))
body = body.cut(cq.Workplane("XY").add(cyl(3.0, 12.0, (-(RF + 1.0), 0, z2 - 4.0), (1, 0, 0))))

part = Part(
    slug="nasa-2013-subscale-injector-one-piece",
    name="NASA MSFC 2013 one-piece printed subscale LOX/GH2 injector (the 32-element 1.2K lbf shear-coax unit)",
    catalog_id="nasa-2013-subscale-injector-one-piece",
    material="IN625",
    process="LPBF",
    grade="C",
    grade_reason="outline, ring pattern, posts and internal topology from NASA's photos and CT section of this part "
                 "(S1), scaled from the 2.25 in face stated for the same injector in S2 Table 1; internal sizes are "
                 "estimates.",
    sources=S,
    dims=d,
    plausible=["sizes of the internal passages (S1's CT image gives the topology only)", "port assignments",
               "LOX bore and fuel gap"],
    pins_down=["identity: S1's photos show a 32-element shear-coax face with protruding posts and a central dimple, "
               "the same face S2 Fig. 7 labels '1.2K LOX/Hydrogen Injector, first tested June 2013'; S1's 'subscale "
               "injectors for early SLS acoustic tests' are S2's PC020B acoustic-model thrusters (S2 refs. 27-28)",
               "one-piece build: printed inlet end down on the plate with a perforated support sleeve under the "
               "flange and three witness bars (S1 photo); machined outside, as-printed face",
               "32 elements on a 2.25 in face (S2 Table 1)"],
    still_guessed=["axial lengths (+-15 %)", "internal wall thicknesses", "port sizes"],
    min_wall=(d["post_od"].value - d["lox_bore"].value) / 2,
    min_hole=d["fuel_gap"].value,
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.2, -0.8),
    role="Subscale LOX/hydrogen injector that MSFC printed in one piece (about 40 h per build) in place of a "
         "four-part, five-weld assembly used for the SLS acoustic-model thrusters; two units ran 11 mainstage tests "
         "(46 s) in mid-2013 with no performance difference from the conventional ones, and one went on to Stennis "
         "for durability firing (S1). It is the 32-element, 2.25 in, 720 psia shear-coax 1.2K lbf workhorse "
         "injector of S2 Table 1.",
    method="""
1. Identity: S1's photos (polished part, CT section) show the same 32-element shear-coax face with protruding
   posts and a central dimple as the '1.2K LOX/Hydrogen Injector' in S2 Fig. 7, and S1's acoustic-test context
   matches S2's PC020B/C test reports (refs. 27-28). So the face is 2.25 in (S2 Table 1).
2. Outline and face scaled from S1's photo (face 650 px = 2.25 in; axial lengths corrected for the 64 deg view).
3. Internal topology from S1's CT section; sizes estimated.
4. Same geometry as nasa-1-2k-shear-coax-injector-pc020 (one design, two catalog rows).
""",
    section_suggestion="a 35 mm-diameter, 15 mm-tall face core with the 12-element inner ring, posts and plenum, on "
                       "the D40 plate",
    print_note="""
Same as the PC020 row: the whole injector (66 x 72 mm) fits FT-1 only at about 0.23 scale. Print the full-size
face core (inner ring of 12 posts, 0.35 mm fuel gaps, 1.0 mm bores) on the D40 plate, inlet side down as NASA
printed it (S1 photo), as a resolution and powder-removal test.
""",
    images=[("ref-nasa-2013-printed-injector.jpg", "S1", "US government work (public domain)",
             "S1 photo: as removed from the printer with its support sleeve and witness bars (left), polished (right)"),
            ("ref-nasa-2013-injector-ct.jpg", "S1", "US government work (public domain)",
             "S1 CT section of the injector before testing")],
)

if __name__ == "__main__":
    finish(part, body, HERE, tol=0.03, angtol=0.25)
