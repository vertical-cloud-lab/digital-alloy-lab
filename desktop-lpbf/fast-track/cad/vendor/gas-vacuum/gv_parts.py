"""The gas, vacuum and atmosphere-sensing parts the fast track buys, drawn as they are (issue #351).

Each builder returns a ``gv_core.GP`` in its own frame (stated in the docstring): named bodies with a color each, its
ports and its wrench flats. Dimensions come from the source named in ``SOURCES`` (key = builder name), graded A (drawn
from and checked against the vendor's own CAD, which is fetched by fetch_vendor.py and never committed), B (from a
dimensioned drawing or a catalog table), C (scaled from photos) or D (an envelope). FIDELITY.md is the table.

Shapes are ours: no vendor geometry is copied. Where a vendor's STEP was read, the shape is rebuilt from primitives at
the measured places (sections and solids' extents, listed in SOURCES) and compared with the file (gv_verify.py).
"""
from __future__ import annotations

import math
import pathlib
import sys

import cadquery as cq
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[3] / "cad"))        # desktop-lpbf/cad: the full machine's McMaster-derived parts
import gv_core as G  # noqa: E402
from gv_core import GP, Hex, IN, Port, V, box, cone, cyl, fuse, hex_prism, rbox  # noqa: E402
import vendor_parts as VP  # noqa: E402

# colors (renders)
BRASS, BRASS_D = "#b5893a", "#8f6a2a"
SS, SS_D = "#a8b1b9", "#7d868e"
ALU, ALU_D = "#b9c0c7", "#8e979f"
BLACK, DARK = "#1f2124", "#3a3d42"
GRAY, LIGHT = "#9a9da1", "#d9dcdf"
WHITE, CREAM = "#f2f2f2", "#efe9d8"
RED, GREEN, BLUE, YELLOW, ORANGE = "#d22b2b", "#2bb24c", "#2b6cd2", "#f0c419", "#e8894a"
VITON, BUNA = "#2a2a2a", "#2a2a2a"
CYL_GRAY = "#6d7780"          # argon cylinder (Airgas paints argon gray; the shoulder label is the identifier)
GLASS = "#9fd3ff"

SOURCES: dict = {}


def src(key, **kw):
    SOURCES[key] = kw


# ==================================================================================================
# McMaster 8077K237: brass compact solenoid valve, NC, 24 VDC, DIN A, 1/4 NPT female, Cv 0.58 (G3, G3b: G-01)
# ==================================================================================================
src("mcm_8077K237", vendor="McMaster-Carr", pn="8077K237", grade="A", read="2026-12-10",
    url="https://www.mcmaster.com/8077K237/", price="$173.09 each (2026-12-10 page)",
    dims="STEP (sha256 ff344f29..., fetched 2026-12-10, same as 2026-11-20): coil 41.91 x 44.45 x 61.17; brass body "
         "32.51 x 26.52 x 39.88 with 21.9 x 22.7 port pads; 1/4 NPT ports on the body's top and bottom on one axis, "
         "39.88 apart (face to face); two M4 x 8 holes in the face opposite the coil at (-11.94, +8.51) and (+11.94, "
         "-15.37) from the port axis; bonnet plate 31.9 x 3.96; DIN A plug 27.6 x 27.6 x 30.3 on the coil's top with a "
         "Ø19 gland toward the back, 1.6 mm gasket; listing: L 3-1/2 x W 1-5/8 x H 3-3/16 in.",
    license="McMaster-Carr's CAD: for designing with McMaster parts; not redistributed (fetch_vendor.py)")


def mcm_8077K237():
    """Frame: the ports' axis is local z (x = y = 0), port 'in' on the bottom pad's face at z -23.37 facing -z, 'out' on
    the top pad's face at z 16.51 facing +z; the coil sits toward +y, its DIN plug on top (+z), the plug's cable gland
    toward +y. Vendor frame shifted by +40.26 in y."""
    dy = 40.26
    b = {}
    body = rbox(-16.26, 16.26, -52.71 + dy, -26.19 + dy, -20.19, 13.34, 2.5)
    pads = [rbox(-10.94, 10.94, -49.68 + dy, -26.99 + dy, z0, z1, 3.0) for z0, z1 in ((-23.37, -20.0), (13.0, 16.51))]
    body = fuse([body] + pads)
    for z0, d in ((-23.38, 1), (16.52, -1)):                     # 1/4 NPT female, Ø11.1 tap drill, 15 deep
        body = body.cut(cyl(7.0, (0, 0, z0), (0, 0, d), 1.0)).cut(cyl(5.55, (0, 0, z0), (0, 0, d), 15.0))
    for x, z in ((-11.94, 8.51), (11.94, -15.37)):              # M4 x 8 mounting holes
        body = body.cut(cyl(1.65, (x, -52.72 + dy, z), (0, 1, 0), 8.0))
    b["valve_body"] = body
    b["bonnet"] = box(-15.94, 15.94, -26.19 + dy, -22.23 + dy, -19.37, 12.51)
    b["coil"] = fuse([rbox(-20.96, 20.96, -22.23 + dy, 22.23 + dy, -24.51, 23.0, 1.0),
                      box(-14.0, 14.0, -10.95 + dy, 17.05 + dy, 22.9, 24.51)])      # the DIN base on the coil's top
    b["coil_nut"] = cyl(7.87, (0, 22.23 + dy, -2.86), (0, 1, 0), 6.09)
    b["din_gasket"] = box(-13.82, 13.82, -10.77 + dy, 16.87 + dy, 24.51, 26.10)
    plug = rbox(-13.82, 13.82, -10.77 + dy, 16.87 + dy, 26.10, 56.40, 2.0)
    gland = fuse([cyl(10.97, (0, 16.0 + dy, 45.29), (0, 1, 0), 14.0), cyl(7.62, (0, 29.9 + dy, 45.29), (0, 1, 0), 6.8),
                  cyl(10.72, (0, 36.6 + dy, 45.29), (0, 1, 0), 4.7)])
    b["din_plug"] = plug.fuse(gland).clean()
    colors = dict(valve_body=BRASS, bonnet=SS, coil=BLACK, coil_nut=DARK, din_gasket=BLUE, din_plug=GRAY)
    ports = {"in": Port((0, 0, -23.37), (0, 0, -1), "npt_f", 0.25), "out": Port((0, 0, 16.51), (0, 0, 1), "npt_f", 0.25)}
    return GP("mcm_8077K237", b, colors, ports, [])


# ==================================================================================================
# McMaster 7833K76: brass needle valve, metal-to-metal seat, 1/4 NPT female (G7's needle valves; G1b's flow set)
# ==================================================================================================
src("mcm_7833K76", vendor="McMaster-Carr", pn="7833K76", grade="A", read="2026-12-10",
    url="https://www.mcmaster.com/7833K76/", price="not read (page fetched for the CAD only)",
    dims="STEP (sha256 845d4d24..., fetched 2026-12-10): 1/4 NPT female ports on one axis, 46.04 face to face, on "
         "Ø18.26 bosses (chamfered to Ø16.8 at the faces); 19.05 square center block; bonnet along the side: Ø12.9 neck, "
         "11/16 in. hex (17.46 A/F) 6 long, Ø15.88 barrel to 33 from the axis, Ø6.3 stem, Ø25.4 x 9.53 black knob "
         "44.45-53.97 from the axis",
    license="McMaster-Carr's CAD: not redistributed (fetch_vendor.py)")


def mcm_7833K76():
    """Frame: ports' axis local z, 'in' at z -23.02 (-z), 'out' at z 23.02 (+z); the bonnet and knob toward +y."""
    b = {}
    body = fuse([box(-9.53, 9.53, -9.53, 9.53, -9.53, 9.53),
                 G.revolve([(0, -23.02), (8.39, -23.02), (9.13, -22.2), (9.13, 22.2), (8.39, 23.02), (0, 23.02)])])
    for z0, d in ((-23.03, 1), (23.03, -1)):
        body = body.cut(cyl(5.55, (0, 0, z0), (0, 0, d), 14.0))
    b["body"] = body
    b["bonnet"] = fuse([cyl(6.45, (0, 9.4, 0), (0, 1, 0), 3.0), hex_prism(17.46, 6.3, (0, 12.4, 0), (0, 1, 0)),
                        cyl(7.94, (0, 18.6, 0), (0, 1, 0), 14.32), cyl(3.13, (0, 32.9, 0), (0, 1, 0), 11.6)])
    b["knob"] = cyl(12.7, (0, 44.45, 0), (0, 1, 0), 9.52)
    colors = dict(body=BRASS, bonnet=BRASS_D, knob=BLACK)
    ports = {"in": Port((0, 0, -23.02), (0, 0, -1), "npt_f", 0.25), "out": Port((0, 0, 23.02), (0, 0, 1), "npt_f", 0.25)}
    return GP("mcm_7833K76", b, colors, ports, [Hex("bonnet nut", (0, 15.55, 0), (0, 1, 0), 17.46, 6.3)])


# ==================================================================================================
# ISO-KF 25 hardware: McMaster 5786N23 weld stub, 4518K72 wing-nut clamp, 4518K63 centering ring, 4518K21 tee
# ==================================================================================================
src("kf25_stub", vendor="McMaster-Carr", pn="5786N23", grade="A", read="2026-11-23 (desktop-lpbf/cad/vendor_parts.py)",
    url="https://www.mcmaster.com/5786N23/", price="$13.95 each (vendor_parts SOURCES)",
    dims="vendor_parts.kf_weld_stub(25): flange OD 39.88, face bore 26.16, rim 3.05, 15 deg back taper, 1 in. x 0.065 "
         "tube, from McMaster's CAD; checked there (cad/oem/compare_cad.py)",
    license="McMaster-Carr's CAD: not redistributed")
src("kf25_clamp", vendor="McMaster-Carr", pn="4518K72", grade="A", read="2026-11-23 (vendor_parts.py)",
    url="https://www.mcmaster.com/4518K72/", price="$13.67 each",
    dims="vendor_parts.kf_wing_clamp(25): C-channel ring OD 55.2, 16 tall, hinge 32.5 to -x, wing nut 44.7 to +x, "
         "36.1 to +y (McMaster CAD)", license="McMaster-Carr's CAD: not redistributed")
src("kf25_ring", vendor="McMaster-Carr", pn="4518K63", grade="A", read="2026-12-10",
    url="https://www.mcmaster.com/4518K63/", price="$11.53 each (2026-12-10 page)",
    dims="STEP (sha256 4b3d6694..., 2026-12-10): 304 inner ring r 12.5-14.3 over z +-2.64 with r 12.5-13.0 lips to "
         "+-3.99 (7.98 wide); Viton O-ring 5.28 section, OD 39.17 (r 14.3-19.58); for a 1.57 in. flange",
    license="McMaster-Carr's CAD: not redistributed")
src("kf25_tee", vendor="McMaster-Carr", pn="4518K21", grade="A", read="2026-12-10",
    url="https://www.mcmaster.com/4518K21/", price="not read",
    dims="STEP (sha256 9c5677d6..., 2026-12-10): 304, three KF-25 flanges 50.0 center to face, 1 in. tube",
    license="McMaster-Carr's CAD: not redistributed")


def kf25_stub(length=None):
    """KF-25 weld stub: flange face at local z 0 facing +z, the tube toward -z for `length` (default 12.7)."""
    s = VP.kf_weld_stub(25, length)
    L = length or VP.KF_REAL[25]["flen"]
    return GP("kf25_stub", {"stub": s}, {"stub": SS},
              {"kf": Port((0, 0, 0), (0, 0, 1), "kf", 25), "tube": Port((0, 0, -L), (0, 0, -1), "tube", 1.0)}, [])


def kf25_ring():
    """Centering ring with its O-ring, centered on the joint plane z 0."""
    ring = fuse([G.revolve([(12.5, -2.64), (14.3, -2.64), (14.3, 2.64), (12.5, 2.64)]),
                 G.revolve([(12.5, -3.99), (13.0, -3.99), (13.0, 3.99), (12.5, 3.99)])])
    orr = cq.Solid.makeTorus(16.94, 2.64, V(0, 0, 0), V(0, 0, 1))
    return GP("kf25_ring", {"ring": ring, "o_ring": orr}, {"ring": SS, "o_ring": VITON}, {}, [])


def kf25_clamp(wing_dir=(1, 0, 0)):
    """Wing-nut clamp centered on the joint plane z 0, axis z; the hinge toward -x and the wing nut toward +x
    (vendor_parts frame), then turned so the wing nut points along wing_dir (in the xy plane)."""
    s = VP.kf_wing_clamp(25)
    a = math.degrees(math.atan2(wing_dir[1], wing_dir[0]))
    if abs(a) > 1e-6:
        s = s.rotate(V(0, 0, 0), V(0, 0, 1), a)
    wx, wy = math.cos(math.radians(a)), math.sin(math.radians(a))
    return GP("kf25_clamp", {"clamp": s}, {"clamp": SS_D}, {},
              [Hex("wing nut (by hand)", (32.6 * wx, 32.6 * wy, 0), (-wy, wx, 0), 0.0, 0.0, (wx, wy, 0.0), 12.0)])


def kf25_joint(p, d, wing=(0, 0, 1)):
    """A KF-25 joint at p (the sealing plane), axis d: centering ring and clamp, the wing nut toward `wing`."""
    d = G.unit(d)
    w = np.array(wing, float)
    w = G.unit(w - d * (w @ d)) if np.linalg.norm(w - d * (w @ d)) > 1e-6 else G._perp(d)
    ring = kf25_ring().placed(p, w, d)
    clamp = kf25_clamp().placed(p, w, d)
    return ring, clamp


def kf25_tee():
    """KF-25 tee: run along local z (faces at z +-50 facing out), branch along +y (face at y 50)."""
    k = VP.KF_REAL[25]
    run = cyl(k["to"] / 2, (0, 0, -50 + 12.0), (0, 0, 1), 76.0)
    br = cyl(k["to"] / 2, (0, 0, 0), (0, 1, 0), 38.0)
    fl = [VP.kf_weld_stub(25, 12.7).translate(V(0, 0, 50)),
          VP.kf_weld_stub(25, 12.7).rotate(V(0, 0, 0), V(1, 0, 0), 180).translate(V(0, 0, -50)),
          VP.kf_weld_stub(25, 12.7).rotate(V(0, 0, 0), V(1, 0, 0), -90).translate(V(0, 50, 0))]
    s = fuse([run, br] + fl)
    s = s.cut(cyl(k["ti"] / 2, (0, 0, -51), (0, 0, 1), 102)).cut(cyl(k["ti"] / 2, (0, 0, 0), (0, 1, 0), 51))
    ports = {"a": Port((0, 0, -50), (0, 0, -1), "kf", 25), "b": Port((0, 0, 50), (0, 0, 1), "kf", 25),
             "branch": Port((0, 50, 0), (0, 1, 0), "kf", 25)}
    return GP("kf25_tee", {"tee": s}, {"tee": SS}, ports, [])


src("kf25_elbow", vendor="Ideal Vacuum", pn="P101225, KF25 90 deg elbow, 304", grade="A", read="2026-12-11",
    url="https://www.idealvac.com/files/cad/P101225.step", price="see parts.csv (E3)",
    dims="its STEP (gv_verify.py, IoU 1.000): 41.88 center to face; 1 in. x 0.065 tube (Ø25.4, bore Ø21.95) bent "
    "on R 42.13 about the faces' corner, the flanges straight on the bend's ends; KF25 flanges Ø40, rim 3.0, a 10 deg "
    "back taper to the tube, the centering ring's recess Ø26.25 x 2.5 (#363: it turns FT-1V's pump line up past the "
    "laser's right end)", license="our geometry; the STEP is fetched, not committed")


IV_KF25 = dict(fo=40.0, rim=3.0, taper_deg=10.0, rec_d=26.25, rec_h=2.5, to=25.4, ti=21.95)   # Ideal Vacuum's KF25
#   flange as its STEP files draw it (P101225, P103461/62, P104210): Ø40 rim 3.0 thick, a 10 deg back taper to the
#   tube or hub, the centering ring's recess Ø26.25 x 2.5; the elbow's 1 in. tube 0.065 wall (Ø21.95 bore)


def iv_kf25_flange(hub_r=None, k=IV_KF25, rim=None, taper_deg=None, fo=None):
    """Ideal Vacuum's KF25 flange, solid: the sealing face at z 0 facing +z, the rim and back taper toward -z down to
    hub_r (default the 1 in. tube's radius). The caller cuts the recess (iv_kf25_recess) and the bore after fusing.
    rim, taper_deg and fo override the elbow's (P101972's adapter: rim 2.6, 15 deg, Ø39.88)."""
    ro = (fo or k["fo"]) / 2
    rt = hub_r if hub_r is not None else k["to"] / 2
    z1 = -(rim or k["rim"])
    z2 = z1 - (ro - rt) * math.tan(math.radians(taper_deg or k["taper_deg"]))
    return G.revolve([(0.0, 0.0), (ro, 0.0), (ro, z1), (rt, z2), (0.0, z2)])


def iv_kf25_recess(p=(0, 0, 0), d=(0, 0, 1), k=IV_KF25):
    """The centering ring's recess in a KF25 face at p facing d, to cut."""
    p, d = np.array(p, float), np.array(d, float)
    return cyl(k["rec_d"] / 2, tuple(p - d * k["rec_h"]), tuple(d), k["rec_h"] + 1.0)


IV_ELBOW = dict(pn="P101225", c=41.88, R=42.13)     # center to face; the bend's centerline radius about the faces'
#                                                     corner (the STEP's torus; 0.25 mm more than c, as drawn)


def kf25_elbow(k=IV_ELBOW):
    """Ideal Vacuum P101225, KF25 90 deg elbow (A: its STEP, IoU in gv_fits): face 'a' at z -c facing -z, face 'b' at
    x +c facing +x, c 41.88 center to face. A 1 in. x 0.065 tube bent on R 42.13 about the faces' corner line, both
    flanges straight on the bend's ends (no straight legs)."""
    c, R, f = k["c"], k["R"], IV_KF25
    ctr = V(c, 0, -c)
    quad = box(c - R - f["to"], c, -f["fo"], f["fo"], -c, -c + R + f["to"])        # x < c, z > -c
    tube_o = cq.Solid.makeTorus(R, f["to"] / 2, ctr, V(0, 1, 0)).intersect(quad)
    fa = iv_kf25_flange().rotate(V(0, 0, 0), V(1, 0, 0), 180).translate(V(0, 0, -c))
    fb = iv_kf25_flange().rotate(V(0, 0, 0), V(0, 1, 0), 90).translate(V(c, 0, 0))
    s = fuse([tube_o, fa, fb])
    bore = cq.Solid.makeTorus(R, f["ti"] / 2, ctr, V(0, 1, 0)).intersect(
        box(c - R - f["to"], c + 1.0, -f["fo"], f["fo"], -c - 1.0, -c + R + f["to"]))
    s = s.cut(bore).cut(iv_kf25_recess((0, 0, -c), (0, 0, -1))).cut(iv_kf25_recess((c, 0, 0), (1, 0, 0)))
    ports = {"a": Port((0, 0, -c), (0, 0, -1), "kf", 25), "b": Port((c, 0, 0), (1, 0, 0), "kf", 25)}
    return GP("kf25_elbow", {"elbow": s}, {"elbow": SS}, ports, [])


# ==================================================================================================
# McMaster 4123K45: KF-25 manual ball valve (E3: the pump's isolation valve)
# ==================================================================================================
src("mcm_4123K45", vendor="McMaster-Carr", pn="4123K45", grade="A", read="2026-11-23 (vendor_parts.py)",
    url="https://www.mcmaster.com/4123K45/", price="$300.80 each",
    dims="vendor_parts.mcm_4123K45(): end to end 124.2, body 60.45 square, lever 138.2 from the stem (McMaster CAD; "
         "IoU 0.881 against it in cad/oem/compare_cad.py)", license="McMaster-Carr's CAD: not redistributed")


def mcm_4123K45(handle="+x"):
    """Frame (vendor_parts): inlet face at x 0 facing -x, outlet face at x 124.2 facing +x, stem up +z at x 62.1."""
    s = VP.mcm_4123K45(handle)
    return GP("mcm_4123K45", {"valve": s}, {"valve": SS},
              {"a": Port((0, 0, 0), (-1, 0, 0), "kf", 25), "b": Port((124.2, 0, 0), (1, 0, 0), "kf", 25)},
              [Hex("lever (by hand)", (62.1, 0, 89.3), (0, 0, 1), 0.0, 0.0, (1.0 if handle == "+x" else -1.0, 0, 0),
                   138.2)])                                   # the grip: z 86.9-91.7, out to 138.2 from the stem


# ==================================================================================================
# McMaster 5169K72 housing with the 9179K14 HEPA element (G4)
# ==================================================================================================
src("mcm_5169K72", vendor="McMaster-Carr", pn="5169K72 + 9179K14", grade="A", read="2026-11-25 (vendor_parts.py)",
    url="https://www.mcmaster.com/5169K72/", price="$107.84 + $48.73 (2026-11-17)",
    dims="vendor_parts.mcm_5169K72(): outlet boss Ø27.7 x 14.9 (1/2 NPSC female) under a Ø87.9 can to z 76.5; side "
         "inlet boss Ø25.5 at z 48.8 to x 57.4; Ø95 lid to z 92.96; two bail clips (McMaster CAD). The element "
         "(9179K14): 2-11/16 in. high x 2-1/2 in. OD x 1-1/2 in. ID, pleated, between end caps (listing; drawn inside "
         "the can, on the outlet)", license="McMaster-Carr's CAD: not redistributed")


def mcm_5169K72():
    """Frame (vendor_parts): axis vertical, outlet boss's bottom at z 0 (port 'out' facing -z), side inlet toward +x
    ('in' at x 57.4, z 48.8), lid's top at z 92.96. The element stands on the can's floor, its bore on the outlet."""
    hb = VP.mcm_5169K72(bodies=True)
    b = {k: v for k, v in hb.items()}
    # the can is drawn solid in McMaster's CAD; hollow it so the element shows in sections (1.0 mm steel wall)
    b["housing"] = b["housing"].cut(cyl(42.9, (0, 0, 16.0), (0, 0, 1), 60.6))
    el_h, el_o, el_i = 2.6875 * IN, 1.25 * IN, 0.75 * IN
    b["hepa_element"] = fuse([G.revolve([(el_i, 16.0), (el_o, 16.0), (el_o, 16.0 + el_h), (el_i, 16.0 + el_h)])])
    colors = dict(housing="#5b6b7a", lid="#5b6b7a", bail_clips=SS, hepa_element=WHITE)
    ports = {"in": Port((57.4, 0, 48.8), (1, 0, 0), "npt_f", 0.5), "out": Port((0, 0, 0), (0, 0, -1), "npt_f", 0.5)}
    return GP("mcm_5169K72", b, colors, ports, [])


# ==================================================================================================
# McMaster 4396K21 rotary-vane pump (E3), from the listing's overall size and photo (no CAD offered)
# ==================================================================================================
src("mcm_4396K21", vendor="McMaster-Carr", pn="4396K21 (probably JB Industries Platinum DV-85N, by its specs)", grade="C",
    read="2026-12-11", url="https://www.mcmaster.com/4396K21/ ; https://www.wilson-company.com/images/document/FSC/"
    "3501E-H.pdf", price="$587.53 each (2026-12-11)",
    dims="overall 14-1/2 x 5-5/8 x 12 in. to the handle (listing, re-read 2026-12-11 through the lab tunnel); 1/4, 3/8 "
    "and 1/2 in. male flare intakes; 1/2 NPT male exhaust. The rest fitted to McMaster's product image (gv_pump_fit.py, "
    "PUMP_FIT): a pinhole camera and 28 sizes, the listing's length and height held, silhouette IoU 0.910 and eight "
    "hand-read keypoints at 6.0 px RMS (1 px is about 0.5 mm at the pump); the drawn pump scores IoU 0.910 at the same "
    "camera. Each size's +- is in PUMP_FIT (block length +-10, motor radius and axis +-4). Guessed: the far face, the "
    "ring's and end bell's depth, and which intake branch is the 3/8 in. (the +x one, the one with room for the "
    "adapter). Not B: McMaster still offers no CAD or drawing for it, and the pump it matches (JB's DV-85N: 3 cfm, "
    "1/2 hp, 15 micron, 27 oz oil, 14-1/2 x 5-5/8 x 12 in. at a distributor) has only shipping sizes in JB's datasheet, "
    "flyer and catalog PC58",
    license="no CAD")


# Fitted to McMaster's product image (one view, 726 x 688 px) by gv_pump_fit.py: a pinhole camera and these sizes, the
# listing's length (end face to end bell) and height (to the grip's top) held. Each value's +- is where the fit's cost
# (1 - silhouette IoU + the keypoints' error) rises by 0.004 with the rest held (gv_pump_fit.py's profiles, in steps of
# 0.5, 1.3, 2.4, 4.1, 6.6, 10.4, 15.4, 20.4 ... mm, so each is the step past the edge). Frame: x along the pump (block
# end face x -L/2, motor +x), y across (+y the finned face the image shows), z up from the feet.
PUMP_FIT = dict(
    L=368.3, W=142.9, H=304.8,        # the listing: 14-1/2 x 5-5/8 x 12 in. (W taken as the feet's span)
    Lb=199.6,     # block, end face to the motor's ring (+-10)
    Wb=119.9,     # block width (+-15)
    zb0=34.5, zb1=195.3,              # block bottom (+-10) and top (+-4)
    rv=38.7, rt=38.5, rbt=3.1,        # the block's vertical (-15 +10), top (-15 +60) and bottom edge radii
    Rm=53.0, zm=82.5,                 # motor radius and axis height (+-4 each; a fit with the grip free to turn gave
    #                                   61.7 and 110: one view tells the motor's size from its depth poorly)
    ring=20.8, bell=13.2,             # the aluminum ring at the junction and the end bell: the view doesn't fix their
    #                                   lengths (the cost stays within 0.004 across their bounds)
    sbx0=36.4, sbx1=122.2, sbw=93.5, sbh=56.9,   # switch box on the motor: x from the ring's start (-60 +15, +-15),
    #                                              width (-20 +25), height over the motor (+-7)
    xh=-79.6, yh=-3.4, rb=24.7, Lg=120.3,       # handle post (-4 +7, +-7), bend radius (-4 +10), foam grip
    #                                             length (-7 +15)
    xi=-29.8, yi=24.1, zi=67.7,       # intake cross: x (-7 +4), y (+-7), its top cap's top above the block (+-7)
    xo=-124.6, yo=13.0,               # oil-fill cap (+-10, +-15)
    ys=-3.0, zs=155.0,                # sight glass on the end face (-20 +15, -15 +10)
    xf1=73.6, xf2=-81.2,              # the base's cross feet (+-10, -10 +15)
)


def mcm_4396K21(k=PUMP_FIT):
    """Rotary-vane pump, McMaster 4396K21 (C): fitted to McMaster's product image (PUMP_FIT; silhouette IoU 0.910,
    eight keypoints at 6.0 px RMS). The motor (black) with its junction ring and end bell (aluminum) and the switch box
    on top; the cast block (aluminum) with its edge rounds, six fins on the +y face, the oil-fill cap and the sight
    glass on its end; the handle (a chrome post and bend, the foam grip along x, its top at H); the intake cross on the
    block (its +x branch the bare 3/8 in. male flare the adapter goes on, port 'intake' pointing +x); the cast base
    (two cross feet, a spine, the motor's saddle and the block's pedestal). Bodies: motor, block, handle, grip, intake,
    base."""
    L, W, H = k["L"], k["W"], k["H"]
    xe, xj = -L / 2, -L / 2 + k["Lb"]
    xm0, xm1 = xj + k["ring"], L / 2 - k["bell"]
    zb0, zb1, zm, Rm = k["zb0"], k["zb1"], k["zm"], k["Rm"]
    hw = k["Wb"] / 2
    # block: edge-rounded box, fins on +y, oil cap, sight glass
    rv = min(k["rv"], hw - 0.5)
    blk = cq.Workplane("XY").box(k["Lb"], k["Wb"], zb1 - zb0).translate(((xe + xj) / 2, 0, (zb0 + zb1) / 2))
    blk = blk.edges("|Z").fillet(rv).faces(">Z").edges().fillet(min(k["rt"], rv - 0.3)).faces("<Z").edges().fillet(
        k["rbt"]).val()
    fins = [box(xe + rv + 4.0, xj - rv - 4.0, hw - 1.0, hw + 3.0, z, z + 5.0)
            for z in np.linspace(zb0 + 22.0, zb1 - 30.0, 6)]
    oil = cyl(14.0, (k["xo"], k["yo"], zb1 - 1.0), (0, 0, 1), 17.0)
    sight = cyl(20.0, (xe + 3.0, k["ys"], k["zs"]), (-1, 0, 0), 4.0).cut(cyl(14.0, (xe + 1.0, k["ys"], k["zs"]),
                                                                              (-1, 0, 0), 4.0))   # 1 mm proud
    block = fuse([blk] + fins + [oil, sight])
    # motor: ring, black can, end bell, switch box (the can's top cut where the box sits)
    motor = fuse([cyl(Rm + 6.0, (xj, 0, zm), (1, 0, 0), k["ring"]), cyl(Rm, (xm0, 0, zm), (1, 0, 0), xm1 - xm0),
                  cone(Rm + 2.0, Rm - 4.0, (xm1, 0, zm), (1, 0, 0), k["bell"]),
                  rbox(xj + k["sbx0"], xj + k["sbx1"], -k["sbw"] / 2, k["sbw"] / 2, zm + Rm - 12.0, zm + Rm + k["sbh"],
                       8.0)])
    # handle: post on the block's top, a quarter bend toward +x, the foam grip (its own body) and an end cap
    zg = H - 16.0
    zp1 = zg - k["rb"]
    post = cyl(9.5, (k["xh"], k["yh"], zb1), (0, 0, 1), zp1 - zb1)
    bend = (cq.Workplane("XY", origin=(k["xh"], k["yh"], zp1)).circle(9.5)
            .revolve(90, (k["rb"], 0, 0), (k["rb"], 1, 0)).val())          # about +y: from up to +x
    g0 = np.array([k["xh"] + k["rb"], k["yh"], zg])
    handle = fuse([post, bend])
    grip = fuse([cyl(16.0, tuple(g0), (1, 0, 0), k["Lg"]), cyl(13.0, tuple(g0 + [k["Lg"], 0, 0]), (1, 0, 0), 10.0)])
    # intake cross (the listing's 1/4, 3/8 and 1/2 in. male flares): a hex base in a boss on the block, the 1/2 in. up
    # and the 1/4 in. toward -x, both capped as in the photo; the 3/8 in. toward +x, bare, the adapter on it (its seat
    # 30 +-4 from the cross's axis: Parker's 144F-6 tee has 26.4, the photo's cap ended 36 out). Which branch is which
    # the photo can't show: the top one carries the biggest cap (the 1/2 in.), and a 70 mm adapter up there would hit
    # the grip (tried in FT-1V's layout), so the 3/8 in. is taken as the +x branch, the one with room.
    xi, yi = k["xi"], k["yi"]
    zt = zb1 + k["zi"]
    zc = zt - 34.0
    xs3 = xi + 30.0
    zbase = zb1 - 3.0 if abs(yi) + 13.0 <= hw - k["rt"] else zb1 - 12.0   # a boss into the block's top round
    intake = fuse([hex_prism(26.99, zc - 8.0 - zbase, (xi, yi, zbase), (0, 0, 1)),
                   cyl(9.0, (xi, yi, zc - 9.0), (0, 0, 1), 18.0),
                   cyl(9.5, (xi, yi, zc), (0, 0, 1), zt - 22.0 - zc), cyl(11.0, (xi, yi, zt - 24.0), (0, 0, 1), 24.0),
                   cyl(5.56, (xi - 26.0, yi, zc), (1, 0, 0), 26.0), cyl(10.0, (xi - 36.0, yi, zc), (1, 0, 0), 14.0),
                   cyl(15.88 / 2, (xi, yi, zc), (1, 0, 0), xs3 - 1.5 - xi),
                   cone(15.88 / 2, 15.88 / 2 - 1.5, (xs3 - 1.5, yi, zc), (1, 0, 0), 1.5)]).cut(blk)   # in its boss
    # base: two cross feet the full width, a spine, the motor's saddle (cut to the can) and the block's pedestal
    feet = [rbox(xf - 18.0, xf + 18.0, -W / 2, W / 2, 0.0, 22.0, 12.0) for xf in (k["xf1"], k["xf2"])]
    spine = box(k["xf2"], k["xf1"], -16.0, 16.0, 0.0, 22.0)
    saddle = box(k["xf1"] - 25.0, k["xf1"] + 25.0, -40.0, 40.0, 10.0, zm - Rm + 10.0).cut(
        cyl(Rm, (k["xf1"] - 30.0, 0, zm), (1, 0, 0), 60.0))
    pedestal = box(k["xf2"] - 25.0, k["xf2"] + 25.0, -40.0, 40.0, 10.0, zb0)
    base = fuse(feet + [spine, saddle, pedestal])
    return GP("mcm_4396K21", {"motor": motor, "block": block, "handle": handle, "grip": grip, "intake": intake,
                              "base": base},
              {"motor": DARK, "block": ALU, "handle": SS, "grip": BLACK, "intake": BRASS, "base": DARK},
              {"intake": Port((xs3, yi, zc), (1, 0, 0), "flare_m", 0.375)}, [])


# ==================================================================================================
# Tube fittings: Brennan N series (bought for FT-1T3, G3b) and Swagelok (the cross-check, and the parts Brennan's
# table lacks). All finger-tight (the makers' tables); each fitting is one fused solid with its tube bores cut, so a
# tube bottomed in it (to its tube stop, D from the nut's back face) does not overlap it.
# ==================================================================================================
src("tube_fittings", vendor="Brennan Industries (bought); Swagelok (cross-check)", pn="N2700-LN, N2603, N2406, N2404; "
    "Swagelok SS-810-6-6, SS-600-9", grade="B", read="2026-12-10",
    url="https://brennaninc.com/content/pdf/UPDATED%20CATALOGS/Instrumentation%20Catalog.pdf ; "
        "https://www.swagelok.com/downloads/webcatalogs/en/MS-01-140.pdf",
    price="parts.csv G3b (Raptor Supplies' Brennan 316 list prices, 2026-12-09)",
    dims="Brennan Instrumentation catalog pp. 4-7, 11, 24, 27 (A, D, E, F, G, H, Hx, Ax, C) and Swagelok MS-01-140 "
         "RevAJ pp. 14-17, 29, 33, 40; threads from Parker's A-LOK locknut table (7/16-20, 9/16-20, 3/4-20, 1-20); "
         "make-up 1-1/4 turns moves each nut 1.59 mm (not drawn: the tables are finger-tight). Inferred, not printed: "
         "Brennan's C = nut back face to the body hex's near face, Ax = nut back face to the bulkhead hex's panel face; "
         "locknut thickness (est. 0.45 x its hex); reducer stub 25 long; Swagelok union body hexes one size under the nut",
    license="catalog tables (facts); no vendor CAD used. Brennan's CAD (PARTcommunity, login) exists only for "
            "N2404-06-04; Swagelok's CAD terms not read")

# tube OD (in.) -> D (nut back face to tube stop, Brennan), nut hex A/F, nut length, body/nut thread major (mm),
# nut overhang past the body end ((A - H) / 2 of Brennan's unions), C (nut back face to the body hex's near face)
TUBE = {0.25: dict(od=6.35, D=15.4, nut_af=14.29, nut_L=12.7, thr=11.11, over=7.35, C=17.8),
        0.375: dict(od=9.525, D=17.8, nut_af=17.46, nut_L=14.9, thr=14.29, over=8.25, C=20.3),
        0.5: dict(od=12.7, D=22.8, nut_af=22.23, nut_L=17.5, thr=19.05, over=10.05, C=21.8),
        0.75: dict(od=19.05, D=25.6, nut_af=28.58, nut_L=18.0, thr=25.4, over=11.3, C=23.0)}
TUBE_WALL = {0.25: 0.89, 0.375: 0.89, 0.5: 0.89, 0.75: 1.65}     # 0.035, 0.035, 0.035 and 0.065 in. 304 (G3b)
# NPT: thread OD, hand-tight engagement L1 + about 3 wrench turns (ASME B1.20.1), mm
NPT = {0.125: (10.29, 6.7), 0.25: (13.72, 10.2), 0.375: (17.15, 10.4), 0.5: (21.34, 13.6), 0.75: (26.67, 13.9),
       1.0: (33.40, 17.3)}


def _nut_end(s, z0, d, body_to=None):
    """A nut end along local z: the nut's back face at z0, the nut toward +z*d (d = +1 or -1); its body thread from the
    nut overhang to body_to (default: the body hex's near face, C). Returns (solid, Hex)."""
    t = TUBE[s]
    zn0, zn1 = sorted((z0, z0 + d * t["nut_L"]))
    nut = hex_prism(t["nut_af"], zn1 - zn0, (0, 0, zn0), (0, 0, 1))
    zt0 = z0 + d * t["over"]
    zt1 = z0 + d * (t["C"] if body_to is None else body_to)
    thr = cyl(t["thr"] / 2, (0, 0, min(zt0, zt1)), (0, 0, 1), abs(zt1 - zt0))
    return fuse([nut, thr]), Hex(f"{s:g} in. nut", (0, 0, (zn0 + zn1) / 2), (0, 0, 1), t["nut_af"], t["nut_L"])


def _tube_bore(s, z0, d, E, L):
    """The cuts for a nut end: the tube's bore (OD + 0.1) from the nut's back face to the tube stop (D), then the flow
    bore E for L beyond it."""
    t = TUBE[s]
    a = cyl(t["od"] / 2 + 0.05, (0, 0, z0 - d * 1.0), (0, 0, d), t["D"] + 1.0)
    b = cyl(E / 2, (0, 0, z0 + d * (t["D"] - 0.5)), (0, 0, d), L + 0.5)
    return [a, b]


BULKHEAD = {   # Brennan N2700-LN (S2 p. 11): A, H, Hx, Ax, C, body hex = locknut hex F, bore E, panel hole, max panel
    0.25: dict(pn="N2700-LN-04-04-SS", A=57.7, H=43.0, Hx=26.2, Ax=33.6, C=17.8, F=16.0, E=4.8, hole=11.5, panel=10.1),
    0.375: dict(pn="N2700-LN-06-06-SS", A=64.0, H=47.5, Hx=29.5, Ax=37.8, C=20.3, F=19.0, E=7.1, hole=14.6, panel=11.1),
    0.5: dict(pn="N2700-LN-08-08-SS", A=70.9, H=50.8, Hx=31.8, Ax=41.9, C=21.8, F=24.0, E=10.4, hole=19.5, panel=12.7),
    0.75: dict(pn="N2700-LN-12-12-SS", A=81.2, H=58.6, Hx=37.4, Ax=48.7, C=23.0, F=30.0, E=16.0, hole=25.8,
               panel=16.8)}


def bulkhead_union(s=0.375, panel_t=1.905):
    """Bulkhead union (Brennan N2700-LN). Frame: axis z; the body hex's panel face at z 0 with the hex on -z (inside the
    box), the long threaded side through the panel to +z (outside), the locknut on it against the panel's far face
    (z panel_t). Ports: 'in' (the short side) at its nut's back face facing -z, 'out' at z Ax facing +z."""
    b = BULKHEAD[s]
    s0 = -(b["A"] - b["Ax"])                                    # short side's nut back face
    n1, h1 = _nut_end(s, s0, +1)
    w_hex = -(s0 + b["C"])
    hexb = hex_prism(b["F"], w_hex, (0, 0, s0 + b["C"]), (0, 0, 1))
    zb_end = b["Ax"] - TUBE[s]["over"]
    thr = cyl(TUBE[s]["thr"] / 2, (0, 0, 0), (0, 0, 1), zb_end)
    n2, h2 = _nut_end(s, b["Ax"], -1, body_to=b["Ax"])
    lk_L = round(0.45 * b["F"], 1)
    lock = hex_prism(b["F"], lk_L, (0, 0, panel_t), (0, 0, 1))
    body = fuse([n1, hexb, thr, n2, lock])
    for c in _tube_bore(s, s0, +1, b["E"], b["A"]) + _tube_bore(s, b["Ax"], -1, b["E"], 1.0):
        body = body.cut(c)
    hexes = [h1, Hex("body hex (backup)", (0, 0, -w_hex / 2), (0, 0, 1), b["F"], w_hex),
             Hex("locknut", (0, 0, panel_t + lk_L / 2), (0, 0, 1), b["F"], lk_L), h2]
    ports = {"in": Port((0, 0, s0), (0, 0, -1), "tube", s), "out": Port((0, 0, b["Ax"]), (0, 0, 1), "tube", s)}
    return GP(f"bulkhead_{s:g}", {"fitting": body}, {"fitting": SS}, ports, hexes)


def reducing_union(big=0.5, small=0.375, A=48.5, E=7.1, body_af=20.64):
    """Swagelok SS-810-6-6 (1/2 x 3/8 in.; A 1.91 in., D 0.90, Dx 0.66, E 0.28): the small end's nut back face at z 0
    ('small', facing -z), the big end's at z A ('big', +z). Body hex 13/16 in. (one size under the 7/8 nut; est.)."""
    ts, tb = TUBE[small], TUBE[big]
    n1, h1 = _nut_end(small, 0.0, +1)
    n2, h2 = _nut_end(big, A, -1)
    hx0, hx1 = ts["C"], A - tb["C"]
    hexb = hex_prism(body_af, hx1 - hx0, (0, 0, hx0), (0, 0, 1))
    body = fuse([n1, n2, hexb])
    for c in _tube_bore(small, 0.0, +1, E, A) + _tube_bore(big, A, -1, E, 1.0):
        body = body.cut(c)
    hexes = [h1, Hex("body hex (backup)", (0, 0, (hx0 + hx1) / 2), (0, 0, 1), body_af, hx1 - hx0), h2]
    ports = {"small": Port((0, 0, 0), (0, 0, -1), "tube", small), "big": Port((0, 0, A), (0, 0, 1), "tube", big)}
    return GP(f"reducing_union_{big:g}x{small:g}", {"fitting": body}, {"fitting": SS}, ports, hexes)


TEE_3 = {0.375: dict(pn="SS-600-3", Ax=30.5, flats=15.9, E=7.1),            # Swagelok MS-01-140 p. 40
         0.25: dict(pn="SS-400-3", Ax=26.9, flats=12.7, E=4.8)}


def union_tee(s=0.75, Ax=41.0, flats=27.0, E=15.8):
    """Union tee (Brennan N2603-12-12-12: Ax 41.0 center to nut back face, D 25.6, body flats 27, H 59.4, Hx 29.7).
    Frame: center at the origin, the run along z (ports 'a' at -Ax facing -z, 'b' at +Ax facing +z), the branch along +y
    ('branch'); the forged body's flats face +-x."""
    t = TUBE[s]
    blk = Ax - t["C"]                                        # the forged block's half-length (18.0)
    body = [box(-flats / 2, flats / 2, -blk, blk, -blk, blk).intersect(
        box(-flats / 2, flats / 2, -flats / 2, blk, -blk, blk))]
    body = [box(-flats / 2, flats / 2, -flats / 2, flats / 2, -blk, blk),
            box(-flats / 2, flats / 2, 0, blk, -flats / 2, flats / 2)]
    # the backup wrench on the forged body's two flats (x faces) holds the run's nuts: it turns about z, and its handle
    # can only point away from the branch (-y)
    hexes = [Hex("body flats (backup)", (0, 0, 0), (0, 0, 1), flats, 2 * blk, (0, -1.0, 0))]
    ends = []
    for nm, p0, d in (("a", -Ax, +1), ("b", Ax, -1)):
        n, h = _nut_end(s, p0, d)
        ends.append(n)
        hexes.append(Hex(f"{nm}: " + h.name, h.c, h.a, h.af, h.h))
    nb, hb = _nut_end(s, Ax, -1)
    R = cq.Location(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), -90)      # local +z -> +y
    nb = nb.moved(R)
    hexes.append(Hex("branch: " + hb.name, (0, hb.c[2], 0), (0, 1, 0), hb.af, hb.h))
    sol = fuse(body + ends + [nb])
    cuts = _tube_bore(s, -Ax, +1, E, Ax) + _tube_bore(s, Ax, -1, E, Ax)
    cuts += [c.moved(R) for c in _tube_bore(s, Ax, -1, E, Ax)]
    for c in cuts:
        sol = sol.cut(c)
    ports = {"a": Port((0, 0, -Ax), (0, 0, -1), "tube", s), "b": Port((0, 0, Ax), (0, 0, 1), "tube", s),
             "branch": Port((0, Ax, 0), (0, 1, 0), "tube", s)}
    return GP(f"union_tee_{s:g}", {"fitting": sol}, {"fitting": SS}, ports, hexes)


def tube_reducer(nut=0.5, stub=0.75, A=53.8, hex_af=22.2, stub_L=None, E=10.4):
    """Brennan N2406-08-12 (1/2 in. nut end x 3/4 in. tube stub; Swagelok SS-810-R-12): the nut's back face at z 0
    ('nut', facing -z), the stub's end at z A ('stub', facing +z; it goes into a 3/4 in. port to that port's tube
    stop). The stub reaches the stop with the body 1 mm clear of the port's nut (stub_L = the port's D + 1; drawn
    shorter, the body sat inside the nut and no backup wrench fit, gv_checks.py)."""
    stub_L = TUBE[stub]["D"] + 1.0 if stub_L is None else stub_L
    t = TUBE[nut]
    n, h = _nut_end(nut, 0.0, +1)
    z_stub = A - stub_L
    hexb = hex_prism(hex_af, z_stub - t["C"], (0, 0, t["C"]), (0, 0, 1))
    st = cyl(TUBE[stub]["od"] / 2, (0, 0, z_stub - 0.1), (0, 0, 1), stub_L + 0.1)
    sol = fuse([n, hexb, st])
    for c in _tube_bore(nut, 0.0, +1, E, A + 1):
        sol = sol.cut(c)
    hexes = [h, Hex("body hex (backup)", (0, 0, (t["C"] + z_stub) / 2), (0, 0, 1), hex_af, z_stub - t["C"])]
    ports = {"nut": Port((0, 0, 0), (0, 0, -1), "tube", nut), "stub": Port((0, 0, A), (0, 0, 1), "stub", stub)}
    return GP(f"tube_reducer_{nut:g}x{stub:g}", {"fitting": sol}, {"fitting": SS}, ports, hexes)


MALE_CONN = {  # Brennan N2404 (S2 pp. 4-5): A (nut back face to pipe end), body hex F, NPT thread length B, E
    (0.375, 0.25): dict(pn="N2404-06-04-SS", A=40.8, F=16.0, B=14.3, E=7.1),
    (0.75, 0.75): dict(pn="N2404-12-12-SS", A=51.7, F=26.99, B=19.1, E=15.8),
    (0.25, 0.25): dict(pn="N2404-04-04-SS", A=37.9, F=14.29, B=14.3, E=4.8),
    (0.5, 0.5): dict(pn="N2404-08-08-SS", A=49.0, F=22.23, B=19.1, E=10.4),
    (0.375, 0.5): dict(pn="SS-600-1-8", A=46.2, F=22.23, B=19.1, E=7.1),       # Swagelok MS-01-140 p. 17 (B est.)
    (0.25, 0.125): dict(pn="SS-400-1-2", A=32.8, F=12.7, B=10.0, E=4.8)}        # p. 17: A 1.29 in.; B est.


def male_connector(tube=0.375, npt=0.25):
    """Male connector, tube x MNPT (Brennan N2404): the nut's back face at z 0 ('tube', facing -z), the pipe end at z A
    ('npt', facing +z, kind npt_m)."""
    m = MALE_CONN[(tube, npt)]
    t = TUBE[tube]
    n, h = _nut_end(tube, 0.0, +1)
    z_thr = m["A"] - m["B"]
    hexb = hex_prism(m["F"], z_thr - t["C"], (0, 0, t["C"]), (0, 0, 1))
    od = NPT[npt][0]
    thr = cone(od / 2, od / 2 - m["B"] / 32.0, (0, 0, z_thr - 0.1), (0, 0, 1), m["B"] + 0.1)   # 1:16 taper on dia.
    sol = fuse([n, hexb, thr])
    for c in _tube_bore(tube, 0.0, +1, m["E"], m["A"] + 1):
        sol = sol.cut(c)
    hexes = [h, Hex("body hex", (0, 0, (t["C"] + z_thr) / 2), (0, 0, 1), m["F"], z_thr - t["C"])]
    ports = {"tube": Port((0, 0, 0), (0, 0, -1), "tube", tube), "npt": Port((0, 0, m["A"]), (0, 0, 1), "npt_m", npt)}
    return GP(f"male_connector_{tube:g}x{npt:g}", {"fitting": sol}, {"fitting": SS}, ports, hexes)


def npt_engage(npt):
    """How far a male pipe thread goes into a female port, past the port's face (hand-tight L1 + ~3 turns)."""
    return NPT[npt][1]


# ==================================================================================================
# Control Devices CB75 check valve, 3/4 in. FNPT (G3b): ports and ratings from Portland Compressor's page; the hex
# and length only from a search summary of a reseller listing (grade C, unverified)
# ==================================================================================================
src("cb75", vendor="Control Devices (CDI)", pn="CB75, cast brass check valve, 3/4 NPT, plugged 1/8 NPT unloader port",
    grade="B", read="2026-12-11",
    url="https://northstock.com/content/product-catalogs/control-devices/control-devices-all-product-catalog.pdf",
    price="$81.61 regular (GoVets, 2026-12-09; parts.csv G3b)",
    dims="Control Devices' product catalog p. 13 (fetched through the lab tunnel; Cloudflare refuses plain downloads), "
    "the CB table: 3/4 NPT, A 2-7/8 in. (73.0), B 2-1/2 (63.5), width 2-1/2 (63.5), 60 SCFM, 1-1/4 lb, 250 psi, 450 F; "
    "a plugged 1/8 NPT unloader port. The table has no drawing: A is the length end to end (it is the listings' "
    "length), B the height across the flow to the cap's top, and the width across the body and the unloader boss, "
    "read from the series photo (a CB13: its 27/32 width is the cap's across the photo, 44.5 its length). The end "
    "hexes 1-1/2 in. (38.1, GoVets' listing; C) x 16 +-3, the body Ø50 +-5, the cap hex 41 +-5 x 12.5 +-3, the flow "
    "axis 25.4 +-5 above the body's bottom (C, the photo); with a chamber inside to 5 mm walls the drawn valve "
    "weighs 649 g in brass (8.5 g/cm3) against the table's 1-1/4 lb, 567 g: +14 %", license="facts; the catalog and photo not reproduced")


def cb75(A=73.0, B=63.5, W=63.5, hex_af=38.1, hex_L=16.0, body_d=50.0, cap_af=41.0, cap_h=12.5, below=25.4):
    """Control Devices CB75. Frame: flow along +z; 'in' at z 0 facing -z, 'out' at z A facing +z; the lift check's
    body across the flow along x, its cap toward +x (B from the body's bottom at x -below to the cap's top); the
    plugged 1/8 NPT unloader port toward +y (the width W from the body's far side to the port's boss)."""
    zc = A / 2
    ends = [hex_prism(hex_af, hex_L, (0, 0, 0), (0, 0, 1)), hex_prism(hex_af, hex_L, (0, 0, A - hex_L), (0, 0, 1))]
    run = cyl(hex_af / 2 * 0.92, (0, 0, hex_L - 1.0), (0, 0, 1), A - 2 * hex_L + 2.0)
    x_cap = B - below
    body = cyl(body_d / 2, (-below, 0, zc), (1, 0, 0), x_cap - cap_h + below)
    cap = hex_prism(cap_af, cap_h, (x_cap - cap_h, 0, zc), (1, 0, 0))
    y_tap = W - body_d / 2
    tap = fuse([cyl(7.0, (0, 0, zc), (0, 1, 0), y_tap - 5.0), hex_prism(14.3, 5.0, (0, y_tap - 5.0, zc), (0, 1, 0))])
    sol = fuse(ends + [run, body, cap, tap])
    od = NPT[0.75][0]
    sol = sol.cut(cyl(od / 2 + 0.05, (0, 0, -0.5), (0, 0, 1), 17.0)).cut(cyl(od / 2 + 0.05, (0, 0, A - 16.5), (0, 0, 1), 17.0))
    sol = sol.cut(cyl(9.5, (0, 0, 0), (0, 0, 1), A))
    sol = sol.cut(cyl(body_d / 2 - 5.0, (-below + 5.0, 0, zc), (1, 0, 0), x_cap - cap_h + below - 5.0))   # the poppet's
    #                                                         chamber: cast walls 5 mm, so the mass is the table's
    sol = sol.cut(cyl(NPT[0.125][0] / 2, (0, y_tap - 9.0, zc), (0, 1, 0), 10.0))     # the unloader port, 1/8 NPT
    hexes = [Hex("inlet hex", (0, 0, hex_L / 2), (0, 0, 1), hex_af, hex_L),
             Hex("outlet hex", (0, 0, A - hex_L / 2), (0, 0, 1), hex_af, hex_L)]
    ports = {"in": Port((0, 0, 0), (0, 0, -1), "npt_f", 0.75), "out": Port((0, 0, A), (0, 0, 1), "npt_f", 0.75),
             "tap": Port((0, y_tap, zc), (0, 1, 0), "npt_f", 0.125)}
    return GP("cb75", {"valve": sol}, {"valve": BRASS}, ports, hexes)


# ==================================================================================================
# Dixon 1021612C, 3/4 MNPT x 1 in. hose barb, C360 brass (G3b's 1 in. hose to the HEPA)
# ==================================================================================================
src("dixon_1021612C", vendor="Dixon Valve", pn="1021612C", grade="B", read="2026-12-10",
    url="https://dixonvalve.com/en/products/male-nptf-x-hose-barb/1021612c", price="not read",
    dims="length 2.19 in. (55.6), hex 1-1/16 in. (27.0), barb length 1.19 in. (30.2), 5 barbs (Dixon's page, read "
         "in headless Chrome through the lab tunnel); barb crest Ø28.4 estimated", license="Dixon's 2D drawing not used")


def dixon_barb(npt=0.75, L=55.6, hex_af=27.0, barb_L=30.2, crest=28.4, root=25.0):
    """Frame: the pipe end at z 0 ('npt', facing -z), the barb's tip at z L ('barb', facing +z, kind hose 1.0)."""
    od = NPT[npt][0]
    thr_L = L - barb_L - 7.0
    thr = cone(od / 2 - thr_L / 32.0, od / 2, (0, 0, 0), (0, 0, 1), thr_L)
    hx = hex_prism(hex_af, 7.0, (0, 0, thr_L), (0, 0, 1))
    barbs = []
    pitch = barb_L / 5
    for k in range(5):
        z0 = thr_L + 7.0 + k * pitch
        barbs.append(cone(crest / 2, root / 2, (0, 0, z0 - 0.01), (0, 0, 1), pitch + 0.02))
    sol = fuse([thr, hx] + barbs).cut(cyl(10.0, (0, 0, -1), (0, 0, 1), L + 2))
    return GP("dixon_barb", {"barb": sol}, {"barb": BRASS},
              {"npt": Port((0, 0, 0), (0, 0, -1), "npt_m", npt), "barb": Port((0, 0, L), (0, 0, 1), "hose", 1.0)},
              [Hex("hex", (0, 0, thr_L + 3.5), (0, 0, 1), hex_af, 7.0)])


# ==================================================================================================
# McMaster 78595A5: flowmeter regulator for argon, CGA 580, 0-70 SCFH, side 5/8-18 outlet (G1: FT-0 and FT-1V)
# ==================================================================================================
src("mcm_78595A5", vendor="McMaster-Carr", pn="78595A5", grade="A", read="2026-12-10",
    url="https://www.mcmaster.com/78595A5/", price="$334.00 (parts.csv G1, 2026-11-13)",
    dims="STEP (fetched 2026-12-10; 115 solids, 510 x 203 x 246 with the coiled hose McMaster ships with it): body "
         "Ø41.0 x 44.6 and bonnet Ø42.6 x 46.2 on one axis (the flow tube's), Ø31.5 x 108.8 flow-tube guard with a "
         "Ø17.1 tube, Ø41.1 cylinder gauge (Ø44.7 bezel) on a Ø10.8 stem, 1-1/8 in. (28.7) inlet nut with its nipple to "
         "73.0 from the axis, 5/8-18 outlet 52.9 to the other side. Drawn from each solid's extents; the hose is left "
         "out (the model routes its own). The outlet is female (CGA 032: the hose's nuts are male), so its port is "
         "the seat 8 mm in from the face, bored Ø15.0 x 12.4 as McMaster's 7919A26 draws the same thread (#363)",
    license="McMaster-Carr's CAD: not redistributed (fetch_vendor.py)")


def mcm_78595A5():
    """Frame (McMaster's): the body's axis is local y (the flow tube up, +y), the inlet nut toward +x (the CGA 580
    nipple's tip at x 73.0), the outlet toward -x, the cylinder gauge facing +z. In use y is up. The outlet is a 5/8-18
    female (CGA 032; the hose that ships with it has male nuts): its face at x -52.88, 'outlet' the seat where a male
    nut's tip lands, 8 mm in (as on the 7919A26), and a Ø15.0 bore 12.4 deep as McMaster draws that thread there."""
    b = {}
    b["body"] = fuse([cyl(20.51, (0, -16.92, 0), (0, 1, 0), 44.64), cyl(21.31, (0, -61.11, 0), (0, 1, 0), 46.2),
                      hex_prism(14.22, 12.2, (0, -73.03, 0), (0, 1, 0), rot=90), cyl(4.83, (0, 0, -24.32), (0, 0, 1), 7.0)])
    b["flow_tube_guard"] = cyl(15.77, (0, 21.37, 0), (0, 1, 0), 108.81).cut(cyl(9.0, (0, 21.0, 0), (0, 1, 0), 106.0))
    b["flow_tube"] = cyl(8.55, (0, 21.37, 0), (0, 1, 0), 104.98)
    b["gauge"] = fuse([cyl(5.42, (0, 0, 14.57), (0, 0, 1), 16.6), cyl(20.55, (0, 0, 31.1), (0, 0, 1), 20.33),
                       cyl(22.35, (0, 0, 46.1), (0, 0, 1), 7.88)])
    b["inlet_nut"] = fuse([cyl(9.2, (17.34, 0, 0), (1, 0, 0), 49.4), hex_prism(28.66, 21.0, (34.29, 0, 0), (1, 0, 0)),
                           cyl(12.2, (55.0, 0, 0), (1, 0, 0), 7.87), cone(9.2, 3.6, (62.8, 0, 0), (1, 0, 0), 10.23)])
    b["outlet"] = fuse([cyl(8.43, (-52.88, 0, 0), (1, 0, 0), 35.6), hex_prism(16.86, 9.0, (-48.0, 0, 0), (1, 0, 0)),
                        cyl(10.0, (-44.45, -36.09, 0), (0, 1, 0), 24.0), cyl(7.33, (-44.45, 12.06, 0), (0, 1, 0), 12.2),
                        cyl(9.4, (-44.45, 22.99, 0), (0, 1, 0), 11.55)]).cut(cyl(7.5, (-52.98, 0, 0), (1, 0, 0), 12.5))
    colors = dict(body=BLACK, flow_tube_guard=RED, flow_tube=GLASS, gauge=BLUE, inlet_nut=BRASS, outlet=GRAY)
    ports = {"inlet": Port((73.03, 0, 0), (1, 0, 0), "cga580_nut", 0.965),
             "outlet": Port((-52.88 + 8.0, 0, 0), (-1, 0, 0), "5/8-18_f", 0.625)}
    return GP("mcm_78595A5", b, colors, ports, [Hex("inlet nut", (45.0, 0, 0), (1, 0, 0), 28.66, 21.0),
                                                  Hex("outlet", (-43.5, 0, 0), (1, 0, 0), 16.86, 9.0)])


# ==================================================================================================
# The supply's hose adapters and hoses (#363 child 3): McMaster-Carr parts whose STEP files were read (grade A)
# ==================================================================================================
src("hose_adapters", vendor="McMaster-Carr", pn="79215A713 (CGA 022 B-size 9/16-18 male x 3/8 NPT male) in 50785K66 "
    "(1/2 NPT male x 3/8 NPT female hex bushing) at FT-1's RMC-104; 7919A26 (CGA 032 5/8-18 female x 1/4 NPT female) "
    "at FT-0's and FT-1V's panel inlet", grade="A", read="2026-12-11", url="https://www.mcmaster.com/7919A26/",
    price="$7-11 each (McMaster, 2026-12-11)",
    dims="STEP (fetched 2026-12-11), each rebuilt from primitives at the measured stations (gv_verify.py): 79215A713 "
         "33.34 long: 3/8 NPT 14.7 long (Ø16.3-17.1 tapered), 11/16 in. hex 6.4, Ø12.1 neck 3.2, 9/16-18 male 9.1, bore "
         "Ø7.0; 50785K66 20.24 long: 1/2 NPT 14.4 (Ø18.9-21.0), 7/8 in. hex 5.8, 3/8 NPT female through it; 7919A26 "
         "35.18 long: Ø18.42 body, 3/4 in. hex 9.0 mid-length, 1/4 NPT female one end, 5/8-18 female 12.4 deep the "
         "other. The old class parts (a 1/4 FNPT coupling and a 5/8-18 male adapter) are gone: the 78595A5's hose ends "
         "are male, so a female adapter takes them", license="McMaster-Carr's CAD: not redistributed (fetch_vendor.py)")


def mcm_79215A713():
    """McMaster's frame: the axis z; the 3/8 NPT male end's tip at z -16.67 ('npt', facing -z), the CGA 022 (B-size
    9/16-18 RH) male end's tip at z +16.67 ('hose', facing +z)."""
    s = fuse([cone(8.16, 8.57, (0, 0, -16.67), (0, 0, 1), 14.7), hex_prism(17.46, 6.4, (0, 0, -1.97), (0, 0, 1),
                                                                            chamfer=False, rot=30),
              cyl(6.07, (0, 0, 4.4), (0, 0, 1), 3.3), cyl(7.14, (0, 0, 7.6), (0, 0, 1), 9.07)])
    s = s.cut(cyl(3.49, (0, 0, -17.0), (0, 0, 1), 34.0))
    return GP("mcm_79215A713", {"adapter": s}, {"adapter": BRASS},
              {"npt": Port((0, 0, -16.67), (0, 0, -1), "npt_m", 0.375),
               "hose": Port((0, 0, 16.67), (0, 0, 1), "9/16-18_m", 0.5625)},
              [Hex("hex (11/16 in.)", (0, 0, 1.23), (0, 0, 1), 17.46, 6.4)])


def mcm_50785K66():
    """McMaster's frame: the axis z; the 1/2 NPT male end's tip at z -10.12 ('npt', facing -z), the 3/8 NPT female
    port's face at z +10.12 ('f', facing +z)."""
    s = fuse([cone(9.45, 10.5, (0, 0, -10.12), (0, 0, 1), 14.4), hex_prism(22.22, 5.84, (0, 0, 4.28), (0, 0, 1),
                                                                            chamfer=False, rot=30)])
    s = s.cut(cyl(7.25, (0, 0, -10.2), (0, 0, 1), 11.0)).cut(cone(7.3, 8.6, (0, 0, 0.2), (0, 0, 1), 10.0))
    return GP("mcm_50785K66", {"bushing": s}, {"bushing": BRASS},
              {"npt": Port((0, 0, -10.12), (0, 0, -1), "npt_m", 0.5), "f": Port((0, 0, 10.12), (0, 0, 1), "npt_f", 0.375)},
              [Hex("hex (7/8 in.)", (0, 0, 7.2), (0, 0, 1), 22.22, 5.84)])


def mcm_7919A26():
    """McMaster's frame: the axis x; the 1/4 NPT female port's face at x -17.59 ('npt', facing -x), the CGA 032 (5/8-18
    RH) female port toward +x: 'hose' is where a male nut's tip lands, 8 mm in from the face at x +17.59."""
    s = fuse([cyl(9.21, (-17.59, 0, 0), (1, 0, 0), 35.18), hex_prism(19.05, 9.0, (-4.6, 0, 0), (1, 0, 0), chamfer=False)])
    s = s.cut(cone(6.85, 5.6, (-17.6, 0, 0), (1, 0, 0), 11.0)).cut(cyl(5.14, (-6.7, 0, 0), (1, 0, 0), 6.0)) \
        .cut(cyl(3.37, (-1.0, 0, 0), (1, 0, 0), 4.0)).cut(cone(3.84, 6.53, (3.0, 0, 0), (1, 0, 0), 2.2)) \
        .cut(cyl(7.5, (5.15, 0, 0), (1, 0, 0), 12.5))
    return GP("mcm_7919A26", {"adapter": s}, {"adapter": BRASS},
              {"npt": Port((-17.59, 0, 0), (-1, 0, 0), "npt_f", 0.25), "hose": Port((9.59, 0, 0), (1, 0, 0), "5/8-18_f", 0.625)},
              [Hex("hex (3/4 in.)", (-0.1, 0, 0), (1, 0, 0), 19.05, 9.0)])


src("supply_hose", vendor="McMaster-Carr", pn="7915A3 (FT-1: welding-gas hose, EPDM, 1/4 in. ID, 9/16 in. OD, 9/16-18 "
    "female brass nuts both ends, 12-1/2 ft); the 10 ft hose that ships with 78595A5 (FT-0, FT-1V: 3/16 in. ID, 5/8-18 "
    "male nuts)", grade="A", read="2026-12-11", url="https://www.mcmaster.com/7915A3/",
    price="$24.58 (7915A3, 12-1/2 ft); the 78595A5's hose comes with it",
    dims="7915A3 STEP (7915A32, a 382 long stub of the hose): hose Ø14.28; each end a Ø15.6 x 23.6 crimp ferrule with "
         "a Ø18.1 bead, then the nut: 11/16 in. hex (17.14 across the drawn flats) 12.0 long, 9/16-18 female 5.8 deep "
         "to the nipple's seat, 15.0 from the ferrule to the nut's face. Length 3810 (12-1/2 ft) end to end; ARPM IP-7, "
         "200 psi; McMaster doesn't rate its bend radius (55 assumed least, 3.9 x OD; laid at 55). 78595A5's hose "
         "(that file's solids): Ø10.35 (3/16 in. bore), 3048 (10 ft) end to end, each end a Ø12.56 x 58.4 ferrule and "
         "an 11/16 in. hex nut 13.5 long with a 5/8-18 male thread 8.7 long, laid at 50 (45 assumed least). "
         "Both hoses are longer than their runs: FT-1's jogs out on the floor, FT-0's hangs in a U (drawn)", license="McMaster-Carr's CAD: not redistributed (fetch_vendor.py)")


def mcm_7915A3_end():
    """One end of 7915A3: the nut's face at x +190.98 in McMaster's stub frame, moved so that the 9/16-18 male tip's seat
    is at the origin: 'tip' at x 0 facing +x (the nut toward +x, 5.8 deep), the hose leaving at x -32.8 ('hose',
    facing -x)."""
    x0 = 185.18                                                        # the seat (McMaster's frame)
    fer = fuse([cyl(7.78, (152.4 - x0, 0, 0), (1, 0, 0), 15.6), cone(7.78, 9.04, (168.0 - x0, 0, 0), (1, 0, 0), 3.9),
                cone(9.04, 7.96, (171.9 - x0, 0, 0), (1, 0, 0), 4.07)])
    nut = fuse([cyl(8.56, (175.97 - x0, 0, 0), (1, 0, 0), 1.8), hex_prism(17.14, 12.0, (177.77 - x0, 0, 0), (1, 0, 0),
                                                                           chamfer=False),
                cyl(8.56, (189.77 - x0, 0, 0), (1, 0, 0), 1.21)]).cut(cyl(7.14, (0, 0, 0), (1, 0, 0), 6.0))
    nip = cone(5.79, 3.48, (180.7 - x0, 0, 0), (1, 0, 0), 4.0).fuse(cyl(3.2, (175.97 - x0, 0, 0), (1, 0, 0), 4.8)) \
        .cut(cyl(1.9, (175.0 - x0, 0, 0), (1, 0, 0), 11.0))
    fer = fer.cut(cyl(7.14, (152.3 - x0, 0, 0), (1, 0, 0), 23.0))
    b = {"ferrule": fer, "nut": nut.fuse(nip)}
    return GP("mcm_7915A3_end", b, {"ferrule": BRASS, "nut": BRASS},
              {"tip": Port((0, 0, 0), (1, 0, 0), "9/16-18_f", 0.5625), "hose": Port((152.4 - x0, 0, 0), (-1, 0, 0), "hose", 14.28)},
              [Hex("hose nut (11/16 in.)", (183.77 - x0, 0, 0), (1, 0, 0), 17.14, 12.0)])


def mcm_7915A3_stub():
    """McMaster's 7915A32 stub as drawn here (for gv_verify.py): a 349.6 hose between two ends, frame centered."""
    h = cyl(7.14, (-174.8, 0, 0), (1, 0, 0), 349.6).cut(cyl(3.175, (-175.0, 0, 0), (1, 0, 0), 350.0))   # 1/4 in. bore
    e = mcm_7915A3_end()
    a = e.placed((185.18, 0, 0))
    b = e.placed((-185.18, 0, 0), xdir=(-1, 0, 0), zdir=(0, 0, -1))
    return GP("mcm_7915A3_stub", {"hose": h, "a": fuse(list(a.bodies.values())), "b": fuse(list(b.bodies.values()))}, {})


def mcm_78595A5_hose_end():
    """One end of the 78595A5's hose: the 5/8-18 male thread's tip at the origin ('tip', facing +x), the thread 8.7 long,
    the 11/16 in. hex 13.5, the ferrule 58.4 behind it; the hose leaves at x -80.6 ('hose', facing -x)."""
    thr = cyl(7.94, (-8.7, 0, 0), (1, 0, 0), 8.7).cut(cyl(2.4, (-9.0, 0, 0), (1, 0, 0), 10.0))
    hx = hex_prism(17.46, 13.5, (-22.2, 0, 0), (1, 0, 0), chamfer=True, rot=30)
    fer = cyl(6.28, (-80.6, 0, 0), (1, 0, 0), 58.4)
    return GP("mcm_78595A5_hose_end", {"nut": fuse([thr, hx]), "ferrule": fer}, {"nut": BRASS, "ferrule": SS},
              {"tip": Port((0, 0, 0), (1, 0, 0), "5/8-18_m", 0.625), "hose": Port((-80.6, 0, 0), (-1, 0, 0), "hose", 10.35)},
              [Hex("hose nut (11/16 in.)", (-15.45, 0, 0), (1, 0, 0), 17.46, 13.5)])


# ==================================================================================================
# Argon cylinder, size 300 (Airgas AR 300 class), with a CGA 580 valve and its screw-on cap (G2, G2b)
# ==================================================================================================
src("cylinder_300", vendor="Airgas (or the local supplier)", pn="AR 300 (size 300, DOT 3AA2400)", grade="B",
    read="2026-12-10", url="https://www.airgas.com/product/Gases/Industrial-Application-Gases/Argon---Industrial/p/AR%20300",
    price="rental (parts.csv G2, G2b)",
    dims="Ø234.95 (9.25 in.) x 1397 (55 in.) excluding the valve and cap; 62 kg tare; 49.8 L; ~336 ft3 argon "
         "(Airgas page and its specialty-gas cylinder table). Shoulder, neck ring and base shape: not published, "
         "assumed (grade D for those): ellipsoidal shoulder 120 tall, neck ring Ø80 x 45 with the 3-1/8 in. cap "
         "thread", license="no CAD exists")
src("cga580_valve", vendor="Sherwood Valve", pn="GSV58061 (GSV series, CGA 580 outlet, 3/4-14 NGT inlet, frangible-disc "
    "PRD; a class: Airgas fits Sherwood, Cavagna or Rotarex valves)", grade="B", read="2026-12-11",
    url="https://sherwoodvalve.com/wp-content/uploads/GSV-STANDARD-CYLINDER-VALVE-JULY-2024.pdf",
    price="with the rental",
    dims="GSV & GSHV Series sheet (SWD0724) p. 2, GSV58061-XX drawing: 104.1 from the inlet's end to the handwheel's "
         "top, outlet axis 47.5 and PRD axis 38.3 above the inlet's end, outlet face 33.8 and PRD end 34.3 from the "
         "valve's axis; outlet 0.965-14 NGO RH internal, inlet 3/4-14 NGT (p. 1 table and the part-number matrix). "
         "Scaled from the same drawing at 8.95 px/mm, the scale its 34.3, 33.8, 47.5 and 38.3 dimensions agree on to "
         "0.8 % (C for these): outlet boss Ø30.5, thread 15.6 deep; inlet thread 27.6 long; body 24.4 across the "
         "outlet's plane (28 the other way, from the photo); bonnet collar Ø27.4 x 18.4, stem housing Ø20.3; "
         "handwheel Ø56.8 x 12.6, six lobes (photo). The drawing's handwheel top sits at 97.5 by that scale against "
         "the labeled 104.1: drawn at 104.1, the stem housing taking the 6.6. The valve sits 13.9 down in the neck "
         "(3/4 NGT made up L1 + about 3 turns, as npt_engage(0.75) here; a cylinder valve is torqued further: +0/-5), "
         "so the outlet axis is 33.6 above the neck ring and the handwheel's top 90.2: inside the cap's Ø81 bore with "
         "3.4 to spare radially at the outlet face's corners and 29 under its top", license="maker's sheet (dimensions are facts); no CAD")


def cylinder_300(cap=False):
    """Frame: the cylinder's axis is local z, its foot on z 0; the CGA 580 outlet toward +x at the valve. 'outlet' is
    the outlet's face (a female thread: the regulator's nut screws in)."""
    R, H = 234.95 / 2, 1397.0
    sh = 120.0                                                  # shoulder height (assumed)
    pts = [(0, 0), (R - 8, 0), (R, 8), (R, H - sh)]
    for k in range(1, 9):                                        # ellipse quadrant from (R, H - sh) to (42, H - 45)
        a = k / 8 * math.pi / 2
        pts.append((max(42.0, R * math.cos(a)), H - sh + (sh - 45) * math.sin(a)))
    pts += [(40.0, H - 45), (40.0, H), (0, H)]
    body = G.revolve(pts).cut(cyl(13.4, (0, 0, H - NPT[0.75][1]), (0, 0, 1), NPT[0.75][1] + 0.1))   # 3/4 NGT bore
    b = {"cylinder": body}
    zi = H - NPT[0.75][1]                       # the valve's inlet end in the neck: 3/4 NGT made up L1 + ~3 turns
    b.update(gsv58061(zi))
    if cap:
        b["cap"] = G.revolve([(0, H - 30), (47.5, H - 30), (47.5, H + 122.0), (40.0, H + 130.0), (0, H + 130.0)]).cut(
            cyl(40.5, (0, 0, H - 31), (0, 0, 1), 150.0))
    b["label_band"] = G.revolve([(R, 900.0), (R + 0.6, 900.0), (R + 0.6, 1100.0), (R, 1100.0)])
    colors = dict(cylinder=CYL_GRAY, valve=BRASS, handwheel=ALU, cap=DARK, label_band=WHITE)
    ports = {"outlet": Port((33.8, 0, zi + 47.5), (1, 0, 0), "cga580_f", 0.965)}
    return GP("cylinder_300", b, colors, ports, [])


def gsv58061(zi):
    """Sherwood GSV58061 on the cylinder's axis (z), its inlet's end at z zi, the CGA 580 outlet toward +x and the PRD
    toward -x (the sheet's drawing): bodies 'valve' and 'handwheel'."""
    zo, zp = zi + 47.5, zi + 38.3
    thread = cone(12.5, 13.36, (0, 0, zi), (0, 0, 1), 27.6)                # 3/4-14 NGT, 1:16 on the diameter
    body = rbox(-12.2, 12.2, -14.0, 14.0, zi + 27.6, zi + 63.7, 3.0)
    prd_boss = cyl(9.6, (-11.0, 0, zp), (-1, 0, 0), 10.2)
    prd = hex_prism(15.1, 13.1, (-21.2, 0, zp), (-1, 0, 0), rot=30).cut(cyl(2.0, (-34.4, 0, zp), (1, 0, 0), 6.0))
    neck = cone(10.0, 15.25, (11.0, 0, zo), (1, 0, 0), 7.0)
    boss = cyl(15.25, (18.0, 0, zo), (1, 0, 0), 15.8)
    collar = cyl(13.7, (0, 0, zi + 63.7), (0, 0, 1), 18.4)
    stem = cyl(10.15, (0, 0, zi + 82.1), (0, 0, 1), 9.4)
    valve = fuse([thread, body, prd_boss, prd, neck, boss, collar, stem])
    valve = valve.cut(cyl(12.25, (33.81, 0, zo), (-1, 0, 0), 15.6))      # 0.965-14 NGO internal, 15.6 deep
    valve = valve.cut(cyl(3.0, (0, 0, zi - 0.01), (0, 0, 1), 40.0))       # the inlet's bore
    hw = fuse([cyl(21.0, (0, 0, zi + 91.5), (0, 0, 1), 12.6)] +
              [cyl(7.5, (21.0 * math.cos(k * math.pi / 3), 21.0 * math.sin(k * math.pi / 3), zi + 91.5), (0, 0, 1), 12.6)
               for k in range(6)])
    hw = hw.cut(cyl(15.0, (0, 0, zi + 101.1), (0, 0, 1), 3.1)).fuse(cyl(5.0, (0, 0, zi + 91.5), (0, 0, 1), 12.6))
    return {"valve": valve, "handwheel": hw}


# ==================================================================================================
# Harris 25GX-145-580 (3000540): single-stage inert-gas cylinder regulator, two 2-1/2 in. gauges (G1b)
# ==================================================================================================
src("harris_25gx", vendor="Harris (Lincoln Electric)", pn="25GX-145-580 (3000540)", grade="C", read="2026-12-10",
    url="https://ch-delivery.lincolnelectric.com/api/public/content/7c9a3f686a694d70a00400c57083b312",
    price="$149.31 sale, $166.65 regular (Baker's Gas, 2026-12-09; parts.csv G1b)",
    dims="2 x Ø63.5 gauges (catalog); CGA 580 nut and nipple inlet; 9/16-18 RH male outlet with the 5/8-18 adaptor "
         "(catalog p. 3); bonnet Ø70 (a reseller's listing for the same body); overall 197 x 187 x 175 (BZ Defense "
         "listing); gauge layout and the 6-lobe knob (Ø58) scaled from the catalog's p. 2 photo by the gauge's 63.5 "
         "(1851 x 1708 px, 3/4 perspective: low confidence). harrisproductsgroup.com returns 403, direct and through a "
         "lab Pi; neither Harris's catalogs nor its resellers publish a drawing or CAD (searched 2026-12-11), so it "
         "stays C. Fitted to Airgas's HCL3000540 photo (gv_fit_25gx.py, out/fit_25gx.json; one view, a pinhole camera "
         "of f 3103 px at 354 mm, fitted without the outlet): silhouette IoU 0.873 for the whole part, the gauge hubs "
         "within 8.1 and 19.1 px (1.0 and 2.3 mm), the knob's center 179 px (16 mm) off. Harris angles the outlet "
         "('Outlet angle improved for LP cylinder clearance', catalog p. 2): on the photo it leaves the body's "
         "underside away from the inlet, its axis matching ours at 71 deg from straight down (68.5-74 within 3 deg; "
         "other camera fits gave 70 and 74). So it is drawn at 70 deg (+8/-5), square to the body's axis (a tilt toward "
         "or away from the knob can't be seen in one view): a 5/8 in. hex 8.5 long on the body and the 9/16-18 thread "
         "9.5 long, 18 out from the body (scaled from the photo, +-3). Its base and tip land 62 and 72 px (7.5 and 8.6 "
         "mm) off, mostly the body sitting low against the gauges, as the knob does; drawn straight down and 42 long "
         "before, its tip was 80 mm off. To lift it to B: measure the delivered unit (the outlet's angle and length, "
         "the inlet nut's reach, the gauges' and knob's positions).",
    license="no CAD found")


OUTLET_25GX_DEG = 70.0                                          # from straight down toward -x (+8/-5, one photo)


def harris_25gx():
    """Frame: the inlet (CGA 580 nut) on local +x, its nipple's tip at x 0 ('inlet', facing +x): the regulator hangs off
    the cylinder valve to -x; the bonnet and knob toward -y (the operator), gauges above in a V, the outlet down and
    away from the inlet (toward -x, 20 deg below level)."""
    b = {}
    bx = -95.0                                                  # body center, 95 from the nipple's tip
    b["body"] = fuse([cyl(30.0, (bx, 25.0, 0), (0, -1, 0), 50.0), cyl(35.0, (bx, -25.0, 0), (0, -1, 0), 45.0)])
    knob = cyl(22.0, (bx, -70.0, 0), (0, -1, 0), 30.0)
    for k in range(6):
        a = k * math.pi / 3
        knob = knob.fuse(cyl(7.0, (bx + 22.0 * math.cos(a), -70.0, 22.0 * math.sin(a)), (0, -1, 0), 30.0))
    b["knob"] = knob
    gauges = []
    for sx in (-1, 1):
        cx_, cz_ = bx + sx * 33.0, 72.0
        gauges.append(fuse([cyl(5.0, (bx + sx * 15.0, 0, 20.0), (sx * 0.5, 0, 1), 45.0),
                            cyl(31.75, (cx_, 10.0, cz_), (0, -1, 0), 28.0)]))
    b["gauges"] = fuse(gauges)
    b["inlet"] = fuse([cyl(6.5, (bx + 28.0, 0, 0), (1, 0, 0), 42.0), hex_prism(28.6, 20.0, (-40.0, 0, 0), (1, 0, 0)),
                       cyl(12.1, (-20.0, 0, 0), (1, 0, 0), 9.0), cone(9.5, 4.0, (-11.0, 0, 0), (1, 0, 0), 11.0)])
    # the outlet leaves the body's underside 70 deg from straight down, away from the inlet (20 deg below level), as
    # measured on Airgas's photo (gv_fit_25gx.py): a 5/8 in. hex 8.5 long on the body and the 9/16-18 thread 9.5 long
    th = math.radians(OUTLET_25GX_DEG)
    d = (-math.sin(th), 0.0, -math.cos(th))

    def at(r):
        return (bx + d[0] * r, 0.0, d[2] * r)
    b["outlet"] = fuse([cyl(9.0, at(20.0), d, 10.5), hex_prism(15.9, 8.5, at(30.5), d), cyl(7.14, at(39.0), d, 9.5)])
    colors = dict(body=ALU, knob=BLACK, gauges=DARK, inlet=BRASS, outlet=BRASS)
    ports = {"inlet": Port((0, 0, 0), (1, 0, 0), "cga580_nut", 0.965),
             "outlet": Port(at(48.5), d, "9/16-18_m", 0.5625)}
    return GP("harris_25gx", b, colors, ports, [Hex("inlet nut (1-1/8 in.)", (-30.0, 0, 0), (1, 0, 0), 28.6, 20.0),
                                                  Hex("outlet nut", at(34.75), tuple(-v for v in d), 15.9, 8.5)])


# ==================================================================================================
# Dwyer RMC-104 Rate-Master flowmeter, 10 in. scale, 40-400 SCFH air, 1/2 NPT rear ports (G1b)
# ==================================================================================================
src("dwyer_rmc104", vendor="Dwyer (DwyerOmega)", pn="RMC-104", grade="B", read="2026-12-10",
    url="https://assets.omega.com/spec/RM-Series_spec.pdf", price="$180.54 sale, $200.60 regular (Global Test Supply, "
    "2026-12-09; parts.csv G1b)",
    dims="RM spec sheet p. 246 and Bulletin F-43 Fig. 2 (RMC column): front body 390.5 x 57.15, back 384.2 x 50.8 x "
         "36.51, depth 63.5 at the top and 50.0 at the bottom; 1/2 NPT ports in the back face 25.4 (inlet) and 336.6 "
         "(outlet) above the back's bottom; 3/8-24 tapped holes 222.3 apart (95.25 and 317.55 up); surface-mount "
         "panel holes Ø23.8 (pipe) and Ø10.3 (bolt)", license="DwyerOmega CAD on TraceParts not read: not used")


def dwyer_rmc104():
    """Frame: the back face on local z 0 (against the panel), the meter toward +z; the back's bottom at y 0, height +y;
    x centered. Ports 'in' and 'out' on the back face facing -z (through the panel)."""
    b = {}
    b["back"] = box(-25.4, 25.4, 0, 384.2, 0, 36.51)
    yb = -3.15                                                  # the front body overhangs the back by 3.15 at each end
    prof = cq.Workplane("YZ").polyline([(yb, 36.51), (yb + 390.5, 36.51), (yb + 390.5, 63.5), (yb, 50.0)]).close() \
        .extrude(57.15).val().translate(V(-28.575, 0, 0))
    b["front_body"] = prof
    b["float_tube"] = box(-9.0, 9.0, 20.0, 365.0, 51.0, 52.5)
    b["float"] = cyl(7.5, (0, 150.0, 44.0), (0, 1, 0), 12.0)
    b["scale"] = box(12.0, 22.0, 30.0, 355.0, 50.0, 56.0)
    for nm, y in (("in", 25.4), ("out", 336.6)):
        b["back"] = b["back"].cut(cyl(10.67, (0, y, -0.1), (0, 0, 1), 15.0))
    for y in (95.25, 317.55):
        b["back"] = b["back"].cut(cyl(4.76, (0, y, -0.1), (0, 0, 1), 12.0))
    colors = dict(back=DARK, front_body=GLASS, float_tube=WHITE, float=RED, scale=WHITE)
    ports = {"in": Port((0, 25.4, 0), (0, 0, -1), "npt_f", 0.5), "out": Port((0, 336.6, 0), (0, 0, -1), "npt_f", 0.5)}
    return GP("dwyer_rmc104", b, colors, ports, [])


# ==================================================================================================
# ASCO 8262G022 (8262H022): 2-way NC solenoid valve, brass, 1/4 NPT, 24 VDC, general-purpose coil housing (G7)
# ==================================================================================================
src("asco_8262", vendor="ASCO (Emerson)", pn="8262G022 (H022); the plan's 8262G002 is the 1/8 NPT one", grade="B",
    read="2026-12-10", url="https://cdn.shopify.com/s/files/1/1467/2928/files/Asco_8262_8263_Series_T.pdf",
    price="$159 a valve (parts.csv G7)",
    dims="catalog 8262_8263R1 p. 32, Const. Ref. 16: H 76 (body bottom to coil top), P 66 (port axis to coil top), K "
         "44 (port axis to the 1/2 NPT conduit hub), L 32 (port face to port face), W 43; 2 #8 thread-cutting holes "
         "16.9 apart in the body's bottom. Scaled from the same drawing (C): body 32 x 32 x 30, housing 43 x 48.6 x 38 "
         "with a 5.6 nut under it, hub 20.5 out", license="Emerson CAD not fetched: not used")


def asco_8262():
    """Frame: ports on local x ('in' at x -16 facing -x, 'out' at x +16 facing +x) at z 10.7 above the body's bottom
    (z 0); the coil housing on top, its conduit hub toward +y."""
    b = {}
    body = box(-16.0, 16.0, -16.0, 16.0, 0, 30.0)
    for sx in (-1, 1):
        body = body.cut(cyl(NPT[0.25][0] / 2 + 0.05, (sx * 16.01, 0, 10.7), (-sx, 0, 0), 12.0))   # 1/4 NPT, tapped
    for x in (-8.45, 8.45):
        body = body.cut(cyl(1.75, (x, 0, -0.01), (0, 0, 1), 8.0))
    b["body"] = body
    b["bonnet_nut"] = hex_prism(22.0, 5.6, (0, 0, 30.0), (0, 0, 1))
    b["coil_housing"] = rbox(-21.5, 21.5, -24.3, 24.3, 35.6, 76.0, 3.0)
    b["conduit_hub"] = fuse([cyl(13.0, (0, 24.3, 54.7), (0, 1, 0), 12.0), hex_prism(30.0, 8.5, (0, 36.3, 54.7), (0, 1, 0))])
    colors = dict(body=BRASS, bonnet_nut=SS, coil_housing=BLACK, conduit_hub=DARK)
    ports = {"in": Port((-16.0, 0, 10.7), (-1, 0, 0), "npt_f", 0.25), "out": Port((16.0, 0, 10.7), (1, 0, 0), "npt_f", 0.25)}
    return GP("asco_8262", b, colors, ports, [])


# ==================================================================================================
# Alpha Omega Instruments Series 3000 trace O2 analyzer, bench-top (BTP) configuration (G5)
# ==================================================================================================
src("ao3000", vendor="Alpha Omega Instruments (Process Insights)", pn="Series 3000 (used, eBay 327057111430)",
    grade="B", read="2026-12-10", url="https://core.instrumart.com/assets/Alpha-Omega-Series-3000-Manual.pdf",
    price="$650.00 listing (parts.csv G5)",
    dims="manual Rev 4.0619 App. A (BTP): box 238.8 x 165.1 x 91.4, handle to 276.9, rear sensor housing and fittings "
         "to 157.5 deep; 1/4 in. compression inlet and outlet with quarter-turn isolation valves on the back; two "
         "cord grips. Front-panel and rear layout scaled from App. A/B (grade C): LCD bezel 59.7 x 29.5, 17.3 keys, "
         "6 cover screws, sensor housing ~Ø66 at 39.5 from the left (from behind), 52 up. BTP or panel-mount: check "
         "the used unit's tag", license="no CAD")


def ao3000():
    """Frame: the box's bottom on z 0, its front (the display) facing -y at y 0, the back at y 91.4, x centered.
    Ports: 'in' and 'out' (1/4 in. tube) on the back."""
    b = {}
    W, Dp, Hh = 165.1, 91.4, 238.8
    b["enclosure"] = rbox(-W / 2 + 2.75, W / 2 - 2.75, 0, Dp, 0, Hh, 4.0)
    b["lid_hinges"] = fuse([cyl(4.0, (-W / 2 + 2.75, 0, z0), (0, 0, 1), 30.0) for z0 in (25.0, Hh - 55.0)])
    b["handle"] = fuse([box(-60.0, -50.0, 35.0, 55.0, Hh, Hh + 38.1), box(50.0, 60.0, 35.0, 55.0, Hh, Hh + 38.1),
                        box(-60.0, 60.0, 35.0, 55.0, Hh + 28.1, Hh + 38.1)])
    zc = Hh / 2
    b["display"] = fuse([box(-29.85, 29.85, -1.0, 0.01, zc + 63.9 - 14.75, zc + 63.9 + 14.75)] +
                        [box(x - 8.65, x + 8.65, -1.5, 0.01, zc + 10.7 - 8.65, zc + 10.7 + 8.65) for x in (-32, 0, 32)] +
                        [box(x - 8.65, x + 8.65, -1.5, 0.01, zc - 16.0 - 8.65, zc - 16.0 + 8.65) for x in (-16, 16)])
    b["overlay"] = box(-58.0, 58.0, -0.6, 0.01, zc - 96.0, zc + 93.0)
    # the back: sensor housing (hex on a Ø66 flange), isolation valve, fittings, cord grips (seen from behind: x flips)
    xs = W / 2 - 39.5
    sh = fuse([cyl(33.0, (xs, Dp, 52.0), (0, 1, 0), 8.0), hex_prism(44.0, 38.0, (xs, Dp + 8.0, 52.0), (0, 1, 0))])
    valve = fuse([cyl(6.0, (xs - 22.0, Dp + 30.0, 52.0), (-1, 0, 0), 70.0), box(xs - 60.0, xs - 48.0, Dp + 24.0,
                                                                                Dp + 36.0, 46.0, 58.0),
                  box(xs - 58.0, xs - 50.0, Dp + 36.0, Dp + 64.0, 50.0, 54.0)])
    fit_in = fuse([hex_prism(14.29, 12.0, (-W / 2 + 8.0 + 12.0, Dp + 30.0, 52.0), (-1, 0, 0))])
    fit_out = fuse([cyl(4.0, (xs + 22.0, Dp + 30.0, 52.0), (1, 0, 0), 12.0),
                    hex_prism(14.29, 12.0, (xs + 34.0, Dp + 30.0, 52.0), (1, 0, 0))])
    b["sensor_housing"] = sh
    b["valves_fittings"] = fuse([valve, fit_in, fit_out])
    b["cord_grips"] = fuse([fuse([cyl(9.0, (-W / 2 + 27.0, Dp, Hh - z), (0, 1, 0), 14.0),
                                  cyl(5.0, (-W / 2 + 27.0, Dp + 14.0, Hh - z), (0, 1, 0), 30.0)]) for z in (140.0, 209.0)])
    b["valves_fittings"] = b["valves_fittings"].cut(cyl(3.23, (-W / 2 + 8.0 - 1.0, Dp + 30.0, 52.0), (1, 0, 0), 16.4)).cut(
        cyl(3.23, (xs + 46.0 + 1.0, Dp + 30.0, 52.0), (-1, 0, 0), 16.4))            # the 1/4 in. tube's bores to its stop
    colors = dict(enclosure=LIGHT, lid_hinges=GRAY, handle=DARK, display="#2f4f4f", overlay="#5b7fa3",
                  sensor_housing=SS, valves_fittings=SS, cord_grips=BLACK)
    ports = {"in": Port((-W / 2 + 8.0, Dp + 30.0, 52.0), (-1, 0, 0), "tube", 0.25),
             "out": Port((xs + 46.0, Dp + 30.0, 52.0), (1, 0, 0), "tube", 0.25)}
    return GP("ao3000", b, colors, ports, [Hex("inlet nut", (-W / 2 + 14.0, Dp + 30.0, 52.0), (1, 0, 0), 14.29, 12.0),
                                             Hex("outlet nut", (xs + 40.0, Dp + 30.0, 52.0), (1, 0, 0), 14.29, 12.0)])


src("pmp24", vendor="Alpha Omega Instruments", pn="PMP-24 (sample pump, 24 VDC)", grade="D", read="2026-12-11",
    url="https://www.instrumart.com/products/45835/aoi-pmp-24-sample-pump",
    price="$0-791 (parts.csv G8: only if the box can't push the sample)",
    dims="still no dimensions anywhere (#363 child 4): Instrumart's page (45835; 31226 now redirects elsewhere) gives "
    "24 VDC, 12-14.9 psia, 25 ft of line at most and 'NEMA 1 rating when mounted to rear of instrument', with a "
    "placeholder for a photo; the Series 3000 manual (rev 4.0619) covers only the internal 3PMP and 3PMPH; the Series "
    "2000 manual's options table describes the 2PMP in the PMP-24's words and its p. 58 photo shows a cylindrical "
    "pump on an enclosure, with no scale. Drawn as a 100 x 60 x 80 envelope on the analyzer's back; not placed in any "
    "state (FIDELITY: inside the AO 3000 option). B needs AOI's outline drawing or a measurement on arrival",
    license="no CAD")


def pmp24():
    """An envelope on the AO 3000's back (frame as ao3000: it hangs behind the box, above the sensor housing)."""
    return GP("pmp24", {"pump": rbox(-50.0, 50.0, 91.4, 151.4, 110.0, 190.0, 4.0)}, {"pump": DARK}, {}, [])


# ==================================================================================================
# Macurco OX-6 O2 detector/transmitter (0-25 %), on a 4 in. square electrical box (G6)
# ==================================================================================================
src("ox6", vendor="Macurco", pn="OX-6", grade="B", read="2026-12-10",
    url="https://www.gasdetectorsusa.com/gdusa/download/Macurco_OX6_UserManual.pdf", price="$553.50-663.00 (parts.csv G6)",
    dims="4-1/2 x 4 x 2-1/8 in. (114.3 x 101.6 x 54.0; user instructions p. 5); it becomes the cover of a 4 in. "
         "square box (the box's #8-32 cover screws). Front layout scaled from the datasheet photo (6.05 px/mm, grade "
         "C): window plate 59 x 59.5, LED display 27.4 x 14, status LED, center screw, 5 sensor slots. Portrait per "
         "the photo; Kele lists it landscape (check). Macurco's dimensioned DWG and PDF on Arcat returned 403, direct "
         "and through a lab Pi: a person can download them",
    license="no CAD read")


def ox6():
    """Frame: the back of its 4 in. square box on local y 0 (the wall), the detector's face toward -y; its top at z
    114.3, bottom z 0, x centered."""
    b = {}
    b["box_4x4"] = box(-50.8, 50.8, -54.0, 0, 6.35, 107.95)          # 4 x 4 x 2-1/8 in. steel box behind it
    hous = rbox(-50.8, 50.8, -54.0 - 54.0, -54.0, 0, 114.3, 4.0)
    for sx in (-1, 1):                                                 # the chamfered top corners
        hous = hous.cut(box(-8.0, 8.0, -120, 0, -8.0, 8.0).rotate(V(0, 0, 0), V(0, 1, 0), 45).translate(
            V(sx * 50.8, 0, 114.3)))
    b["housing"] = hous
    yf = -108.0
    b["window"] = box(-29.0, 30.2, yf - 0.6, yf + 0.01, 114.3 - 66.1, 114.3 - 6.6)
    b["display"] = box(-0.85 - 13.7, -0.85 + 13.7, yf - 1.2, yf + 0.01, 114.3 - 31.8 - 7.0, 114.3 - 31.8 + 7.0)
    b["grille"] = fuse([box(-6.0, 7.0, yf - 0.5, yf + 0.01, 114.3 - z - 0.8, 114.3 - z + 0.8)
                        for z in (84.0, 88.0, 92.0, 96.0, 100.0)])
    colors = dict(box_4x4=GRAY, housing=WHITE, window="#30343a", display=RED, grille=DARK)
    return GP("ox6", b, colors, {}, [])


# ==================================================================================================
# KF hardware for FT-1V: KF16 flange, KF25-KF16 reducer, the PVG-500 Pirani gauge, the bellows hose, feedthroughs
# ==================================================================================================
src("kf_iso", vendor="Ideal Vacuum (STEP read) / MKS (table)", pn="P101227 (KF25-KF16 reducer), P101238, P101199",
    grade="A", read="2026-12-10", url="https://www.idealvac.com/files/cad/P101227.step",
    price="not read",
    dims="Ideal Vacuum's STEP (sha256 5dc89538..., 71f46c30..., defab4d8...): KF16 OD 30.0, rim 3.0, recess Ø17.3 x "
         "2.5, bore 15.7, 15 deg back taper; KF25 OD 40.0, recess Ø26.2 x 2.5; the reducer 40.0 face to face, cone "
         "Ø25.4 at 4.9 from the KF25 face to Ø19.1 at 32.95. MKS ISO-KF catalog Fig. 1 for the rim and taper",
    license="Ideal Vacuum states no license for its CAD: not redistributed (fetch_vendor.py)")
src("pvg500", vendor="Agilent (Varian)", pn="PVG500KF16 (an INFICON PSG500)", grade="B", read="2026-12-10",
    url="https://www.neyco.fr/uploads/media/product/0001/07/TDS-PSG-5xx_1633507807.pdf", price="in parts.csv E3",
    dims="INFICON PSG5xx datasheet (2019-01) p. 7: body 70.3 x 32.8 x 20.9 (stadium section), DN16 KF flange face "
         "15 below the body (85.3 overall), RJ45 8-pin at the top end with 50 (straight) or 65 (bent) for the plug; "
         "80 g. The Varian brochure's '45' width is a labeling error (its own drawing scales to 34)",
    license="no CAD")


def kf16_stub(length=12.0):
    """KF16 flange: face at z 0 facing +z, the tube (Ø19.05 x 1.65) toward -z."""
    s = G.revolve([(7.85, -length), (9.525, -length), (9.525, -4.6), (12.0, -3.0), (15.0, -3.0), (15.0, 0),
                   (8.65, 0), (8.65, -2.5), (7.85, -2.5)])
    return GP("kf16_stub", {"flange": s}, {"flange": SS},
              {"kf": Port((0, 0, 0), (0, 0, 1), "kf", 16), "tube": Port((0, 0, -length), (0, 0, -1), "tube", 0.75)}, [])


def kf16_joint(p, d, wing=(0, 0, 1)):
    """A KF16 joint: centering ring (Ø17.2 web, O-ring) and a hinged wing-nut clamp (OD 44, 12 wide), on the sealing
    plane p, axis d."""
    ring = fuse([G.revolve([(7.85, -1.95), (8.6, -1.95), (8.6, 1.95), (7.85, 1.95)])])
    orr = cq.Solid.makeTorus(10.6, 1.9, V(0, 0, 0), V(0, 0, 1))
    clamp = G.revolve([(15.1, -6.0), (22.0, -6.0), (22.0, 6.0), (15.1, 6.0), (15.1, 4.0), (17.2, 3.4), (17.2, -3.4),
                       (15.1, -4.0)])
    clamp = clamp.fuse(fuse([cyl(3.0, (22.0, -6.0, 0), (0, 1, 0), 12.0), box(18.0, 34.0, -4.0, 4.0, -5.0, 5.0)]))
    g = GP("kf16_joint", {"ring": ring, "o_ring": orr, "clamp": clamp}, {"ring": SS, "o_ring": VITON, "clamp": SS_D},
           {}, [])
    d = G.unit(d)
    w = np.array(wing, float)
    w = G.unit(w - d * (w @ d)) if np.linalg.norm(w - d * (w @ d)) > 1e-6 else G._perp(d)
    return g.placed(p, w, d)


def kf25_kf16_reducer():
    """Conical reducer (Ideal Vacuum P101227): KF25 face at z 0 facing -z ('kf25'), KF16 face at z 40 facing +z."""
    k25 = VP.kf_weld_stub(25, 4.9).rotate(V(0, 0, 0), V(1, 0, 0), 180)       # face at 0 facing -z, its tube to +z
    cone_ = cone(12.7, 9.55, (0, 0, 4.9), (0, 0, 1), 28.05)
    k16 = kf16_stub(7.05).bodies["flange"].translate(V(0, 0, 40.0))
    s = fuse([k25, cone_, k16]).cut(cone(11.25, 7.85, (0, 0, -0.1), (0, 0, 1), 40.2))
    return GP("kf25_kf16_reducer", {"reducer": s}, {"reducer": SS},
              {"kf25": Port((0, 0, 0), (0, 0, -1), "kf", 25), "kf16": Port((0, 0, 40.0), (0, 0, 1), "kf", 16)}, [])


def pvg500():
    """Frame: the KF16 flange face at z 0 facing -z ('kf16'); the body above (z 15 to 85.3), the RJ45 at its top."""
    k = kf16_stub(15.0).bodies["flange"].rotate(V(0, 0, 0), V(1, 0, 0), 180)
    body = cq.Workplane("XY").slot2D(32.8, 20.9).extrude(70.3).val().translate(V(0, 0, 15.0))
    rj = box(-8.0, 8.0, -6.5, 6.5, 85.3, 85.3 + 22.0)                          # the plug, straight (50 clearance)
    return GP("pvg500", {"flange": k, "body": body, "rj45_plug": rj}, {"flange": SS, "body": "#c7cdd3", "rj45_plug": BLACK},
              {"kf16": Port((0, 0, 0), (0, 0, -1), "kf", 16)}, [])


src("bellows_kf25", vendor="Kurt J. Lesker", pn="MH-QF-B80 (hydroformed bellows, standard unbraided wall, QF25 = KF25 "
    "flanges both ends, 80 in. OAL, 1 in. ID, 0.008 in. wall)", grade="B", read="2026-12-11",
    url="https://www.lesker.com/newweb/flanges/bellows_kf_hydraulicallyformed.cfm?pgid=standard",
    price="$335.00 (Lesker's table, 2026-12-11)",
    dims="Lesker's table: 'FLEX HOSE, SS, 80\"OAL, QF25 FLGS, 1\"ID, .008\"WALL', 80 in. (2032) face to face, the "
         "longest KF25 bellows of the three makers read (Lesker's QF25 tables stop at 80 in.; McMaster's 3497N at 39 "
         "in., 3497N25; Ideal Vacuum's at 1000 mm). Lesker gives no OD or bend radius: drawn at McMaster 3497N23's "
         "(the same 1 in. ID and 0.008 in. wall): 1-7/16 in. (36.5) OD, laid at its 7-1/2 in. (190.5) least bend "
         "radius. #363's integration: it replaces 3497N23 (24 in.), which couldn't reach the pump on the floor: the "
         "drawn route is the hose's 80 in. and the pump stands where it reaches (gv_model.cube_outside)",
    license="maker's table (facts)")
src("accuglass_9CK25", vendor="Accu-Glass Products", pn="9C-K25 (100016), 9-pin Subminiature-C on ISO NW25", grade="B",
    read="2026-12-10", url="https://api.swarm.accuglassproducts.com/sites/default/files/PDF/Partpdf/100016_2.pdf",
    price="in parts.csv E5", dims="drawing rev A 2014-08-18: Ø40 304 flange, 15.0 from the sealing face to the "
    "air-side end, 5.1 flange zone, Ø15.9 connector body, #4-40 locks; 5 A a pin. Only 9 pins: D-sub and 19-pin "
    "circular start at KF40", license="drawing: reproduction prohibited; our geometry only")
src("kf25_tube_ft", vendor="Ideal Vacuum", pn="P104210 (1/4 in. tube feedthrough on KF25); P103462 (KF25 blank bored "
    "for 3/8 in. tube) with a 3/8 x 0.035 in. 304 tube welded through", grade="A", read="2026-12-11",
    url="https://www.idealvac.com/files/cad/P104210.step", price="see parts.csv (E3)",
    dims="1/4 in. (argon, A): P104210's STEP section "
    "(gv_verify.py; the STEP bores the tube Ø4.6, the 0.035 in. wall gives Ø4.57), IoU 0.995 against it with the tube "
    "at its 231 and 167.4 mm: KF25 face Ø40, rim 2.79 then a R0.5 round and a 15 deg back taper to a Ø25.4 hub 19.0 from the "
    "face with a 1 x 45 deg chamfer; the centering ring's recess an annulus Ø19.75-26.25 x 2.5; a weld relief groove "
    "Ø7.95-14.5 x 1.0 round the tube at the face; 1/4 x 0.035 in. 304 tube (Ø6.35, bore Ø4.6) welded through, cut "
    "to length. 3/8 in. (exhaust, B): P103462's STEP (Ø40 x 5.1 blank, recess Ø26.25 x 2.5, rim 3.18 then a 15 deg "
    "taper to Ø25.6 at the back, bore Ø9.65), IoU 0.999 for the blank alone, and a 3/8 x 0.035 in. 304 tube through "
    "the bore, fillet-welded on the air side (our weldment: Ideal Vacuum stocks single tube feedthroughs in 1/4 in. "
    "only)", license="our geometry; the STEPs are fetched, not committed")

IV_FT = {0.25: dict(pn="P104210", hub=19.0, bore=None), 0.375: dict(pn="P103462", hub=5.1, bore=9.65)}


def iv_kf25_ft_flange(tube):
    """The feedthrough's flange alone, solid with its tube hole (z: the face at 0 facing -z, the air side +z)."""
    od = {0.25: 6.35, 0.375: 9.525}[tube]
    if tube == 0.25:                                   # P104210 (its STEP, x = 0 section)
        rt = od / 2
        prof = [(rt, 0.0), (3.975, 0.0), (3.975, 1.0), (7.25, 1.0), (7.25, 0.0), (9.875, 0.0), (9.875, 2.5),
                (13.125, 2.5), (13.125, 0.0), (20.0, 0.0), (20.0, 2.79), (19.897, 3.094), (19.63, 3.27), (12.70, 5.13),
                (12.70, 18.0), (11.70, 19.0), (rt, 19.0)]
    else:                                              # P103462 (its STEP): the blank, bored Ø9.65
        rb = 9.65 / 2
        prof = [(rb, 2.5), (13.125, 2.5), (13.125, 0.0), (19.746, 0.0), (19.926, 0.074), (20.0, 0.254), (20.0, 2.59),
                (19.843, 3.054), (19.435, 3.326), (12.816, 5.1), (rb, 5.1)]
    return G.revolve(prof)


def kf25_blank_feedthrough(tube=0.25, stub_out=25.0, stub_in=40.0):
    """A tube feedthrough on KF25, the sealing face at z 0 facing -z (onto the port's flange), the air side toward +z.
    1/4 in.: Ideal Vacuum P104210, the flange with a Ø25.4 x 19 hub; 3/8 in.: the P103462 blank, 5.1 thick, its tube
    welded through. The tube (0.035 in. wall) runs stub_in inside the face ('vac', facing -z) and stub_out beyond the
    hub's back ('air', facing +z)."""
    f = IV_FT[tube]
    od = {0.25: 6.35, 0.375: 9.525}[tube]
    L_air = f["hub"] + stub_out
    t = cyl(od / 2, (0, 0, -stub_in), (0, 0, 1), stub_in + L_air)
    body = fuse([iv_kf25_ft_flange(tube), t]).cut(cyl(od / 2 - TUBE_WALL[tube], (0, 0, -stub_in - 1), (0, 0, 1),
                                                       stub_in + L_air + 2.0))
    return GP(f"kf25_tube_ft_{tube:g}", {"flange": body}, {"flange": SS},
              {"kf": Port((0, 0, 0), (0, 0, -1), "kf", 25),
               "air": Port((0, 0, L_air), (0, 0, 1), "tube_end", tube),
               "vac": Port((0, 0, -stub_in), (0, 0, -1), "tube_end", tube)}, [])


src("kf25_nipple", vendor="KF hardware class (Kurt J. Lesker, MDC, Ideal Vacuum)", pn="KF25 full nipple, 4 in. face to face",
    grade="B", read="2026-12-10", url="https://www.mcmaster.com/5786N23/", price="est. under $100 (in parts.csv E3)",
    dims="two KF25 flanges with the 5786N23's measured profile (ISO 2861: Ø40 rim, 15 deg back taper) on Ø25.4 tube, "
    "101.6 face to face (FT-1V draws the 3 in., 76.2, since #363)", license="our geometry")


def kf25_nipple(L=101.6):
    """KF25 full nipple: flange faces at z 0 ('a', facing +z) and z -L ('b', facing -z), the tube between."""
    a = VP.kf_weld_stub(25, L / 2 + 0.5)
    b = VP.kf_weld_stub(25, L / 2 + 0.5).rotate(V(0, 0, 0), V(1, 0, 0), 180).translate(V(0, 0, -L))
    return GP("kf25_nipple", {"nipple": a.fuse(b).clean()}, {"nipple": SS},
              {"a": Port((0, 0, 0), (0, 0, 1), "kf", 25), "b": Port((0, 0, -L), (0, 0, -1), "kf", 25)}, [])


def accuglass_9ck25():
    """Frame: the KF25 sealing face at z 0 facing -z, the air-side connector toward +z (15.0 to its end) and its mated
    air cable's plug (Ø15.2 x 18) beyond; the vacuum-side insert inside the flange's bore."""
    k = G.revolve([(0, 0), (20.0, 0), (20.0, 3.0), (15.0, 5.1), (0, 5.1)])
    conn = cyl(7.95, (0, 0, 5.1), (0, 0, 1), 9.9)
    plug = fuse([cyl(7.6, (0, 0, 15.0), (0, 0, 1), 18.0), cyl(4.0, (0, 0, 33.0), (0, 0, 1), 25.0)])
    vac = cyl(7.6, (0, 0, -18.0), (0, 0, 1), 18.0)
    return GP("accuglass_9ck25", {"feedthrough": fuse([k, conn]), "air_plug": plug, "vacuum_plug": vac},
              {"feedthrough": SS, "air_plug": BLACK, "vacuum_plug": "#d4b26a"},
              {"kf": Port((0, 0, 0), (0, 0, -1), "kf", 25)}, [])


# ==================================================================================================
# Swagelok reducer SS-400-R-6 (1/4 in. nut x 3/8 in. stub) and caps (S1 pp. 29, 32)
# ==================================================================================================
src("swagelok_r_c", vendor="Swagelok", pn="SS-400-R-6; SS-810-C, SS-600-C", grade="B", read="2026-12-10",
    url="https://www.swagelok.com/downloads/webcatalogs/en/MS-01-140.pdf", price="not read",
    dims="MS-01-140 RevAJ p. 29: SS-400-R-6 A 1.60 in. (40.6), D 0.60, E 0.19, body hex 1/2 in.; p. 32 caps: SS-810-C "
         "A 1.21 (30.7), D 0.90; SS-600-C A 1.01 (25.7), D 0.66; SS-400-C A 0.92 (23.4), D 0.60. Stub length not "
         "printed (est. 0.9 x the port's D)", license="catalog tables (facts)")


def tube_reducer_small(nut=0.25, stub=0.375, A=40.6, hex_af=12.7, E=4.8):
    """Swagelok SS-400-R-6: the nut's back face at z 0 ('nut', facing -z), the 3/8 in. stub's end at z A ('stub')."""
    return tube_reducer(nut=nut, stub=stub, A=A, hex_af=hex_af, E=E)


CAP_A = {0.25: 23.4, 0.375: 25.7, 0.5: 30.7, 0.75: 32.3}


def tube_cap(s=0.5):
    """Swagelok cap (SS-810-C for 1/2 in.): the nut's back face at z 0 ('tube', facing -z) onto a fitting's tube end or
    a tube; the blind body to z A."""
    t = TUBE[s]
    A = CAP_A[s]
    n, h = _nut_end(s, 0.0, +1)
    hexb = hex_prism(t["nut_af"] - 1.59, A - t["C"], (0, 0, t["C"]), (0, 0, 1))
    sol = fuse([n, hexb]).cut(cyl(t["od"] / 2 + 0.05, (0, 0, -1.0), (0, 0, 1), t["D"] + 1.0))
    return GP(f"cap_{s:g}", {"cap": sol}, {"cap": SS},
              {"tube": Port((0, 0, 0), (0, 0, -1), "tube", s)},
              [h, Hex("body hex", (0, 0, (t["C"] + A) / 2), (0, 0, 1), t["nut_af"] - 1.59, A - t["C"])])


# ==================================================================================================
# Harris Series 200 two-valve header (2R) with its wall bracket, the 24 in. pigtails, and the outlet adapter (G2b)
# ==================================================================================================
src("harris_200", vendor="Harris (Lincoln Electric)", pn="9103310 header (2 cylinders, left: outlet at the left end) + 2 x "
    "9103361 pigtails + 9103308 bracket", grade="B (valve pitch, pipe, outlet, pigtails) / C (valves and bracket: "
    "scaled photos)", read="2026-12-11",
    url="https://ch-delivery.lincolnelectric.com/api/public/content/39505c6182c64bc4ad815ef6580f19dc",
    price="$150-400 with pigtails (parts.csv G2b estimate)",
    dims="Harris Gas Distribution Systems catalog p. 22: 10 in. (254) valve pitch, 1/2 in. brass pipe (OD 21.3), 1.00-11.5 "
         "NPS union outlet and an end plug, the left header (9103310) the right one's mirror image; valve 9005700 (p. "
         "25), CGA 580 inlet facing forward. Scaled from the p. 22 photo (36.0 px/in by the 10 in. pitch; the pipe checks "
         "at 21.8, so +-4 %): handwheel Ø63, its top 124 above the pipe axis, CGA 580 axis 66 above, valve body 34 wide, "
         "tee block 42 x 53, outlet nut 50 x 34 (each +-2 mm, 1-2 px at the edges). Pigtail 9103361 (p. 23): 24 in. "
         "(610) end to end, stainless-braided PTFE, CGA 580 both ends, check valve at the cylinder end; bend radius not "
         "published (76 assumed; laid at 76). Bracket 9103308 (p. 26 photo, 90 deg adjustable, black): scaled by its "
         "U-bolt for 1/2 in. pipe (1/4-20, 28.6 between the legs) and 7/16 in. nuts, so +-20 %: wall leg 102 x 38 x 4.8 "
         "with two Ø8.8 holes, a slotted leg under the pipe, the pipe's axis 50 out from the wall. Checked against the "
         "p. 22 photo it was scaled from (gv_fit_header.py, out/fit_header.json; the left two stations): silhouette "
         "IoU 0.815; the handwheels' tops and the pipe's axis within 3.5 px (2.5 mm), the CGA 580 inlets and the "
         "outlet nut 13-19 px (9-13 mm) off, where the drawn blocks are wider than the stems and the flat handwheels "
         "pull the camera's tilt. Harris publishes no "
         "drawing of the valve or the bracket (photos only), so they stay C. To lift them to B: measure them on arrival "
         "(the valve's CGA 580 height over the pipe, the bracket's legs and holes).", license="no CAD")


def harris_header_2(left=False):
    """Frame: the header pipe along x at y 0, z 0; valves at x 0 and 254, their CGA 580 inlets facing -y (toward the
    cylinders) at z 66; the outlet union at the +x end ('outlet', facing +x): a right header (9103309). left=True: the
    left header (9103310), its mirror image about x 127, the outlet at the -x end. The 9103308 bracket's wall leg
    behind the pipe, its back on z -50 (the wall: the stand's panel)."""
    b = {}
    pipe = cyl(10.65, (-40.0, 0, 0), (1, 0, 0), 340.0)
    plug = hex_prism(27.0, 12.0, (-52.0, 0, 0), (1, 0, 0))
    outlet = fuse([cyl(13.0, (300.0, 0, 0), (1, 0, 0), 6.0), hex_prism(50.0, 34.0, (300.0, 0, 0), (1, 0, 0), rot=30)])
    b["header"] = fuse([pipe, plug])
    b["outlet_union"] = outlet
    valves, wheels = [], []
    for xv in (0.0, 254.0):
        blk = box(xv - 21.0, xv + 21.0, -17.0, 17.0, -21.0, 32.0)
        body = rbox(xv - 17.0, xv + 17.0, -17.0, 17.0, 32.0, 96.0, 4.0)
        inlet = cyl(14.0, (xv, -17.0, 66.0), (0, -1, 0), 23.0).cut(cyl(12.3, (xv, -40.5, 66.0), (0, 1, 0), 14.5))
        stem = cyl(6.0, (xv, 0, 96.0), (0, 0, 1), 10.0)
        valves.append(fuse([blk, body, inlet, stem]))
        wheels.append(fuse([cyl(31.5, (xv, 0, 106.0), (0, 0, 1), 6.0).cut(cyl(25.0, (xv, 0, 105.0), (0, 0, 1), 8.0)),
                            box(xv - 26.0, xv + 26.0, -3.0, 3.0, 106.0, 112.0), box(xv - 3.0, xv + 3.0, -26.0, 26.0,
                                                                                     106.0, 112.0),
                            cyl(8.0, (xv, 0, 106.0), (0, 0, 1), 18.0)]))
    b["valves"] = fuse(valves)
    b["handwheels"] = fuse(wheels)
    b["wall_bracket"], b["u_bolt"] = harris_9103308(127.0)
    colors = dict(header=BRASS, outlet_union=BRASS, valves=BRASS, handwheels=BLACK, wall_bracket=BLACK, u_bolt=SS)
    ports = {"v1": Port((0.0, -40.0, 66.0), (0, -1, 0), "cga580_f", 0.965),
             "v2": Port((254.0, -40.0, 66.0), (0, -1, 0), "cga580_f", 0.965),
             "outlet": Port((334.0, 0, 0), (1, 0, 0), "nps_1.00", 1.0)}
    hexes = [Hex("outlet union nut", (317.0, 0, 0), (1, 0, 0), 50.0, 34.0)]
    if left:
        b = {k: v.mirror("YZ", (127.0, 0, 0)) for k, v in b.items()}
        ports["outlet"] = Port((-80.0, 0, 0), (-1, 0, 0), "nps_1.00", 1.0)
        hexes = [Hex("outlet union nut", (-63.0, 0, 0), (1, 0, 0), 50.0, 34.0)]
    return GP("harris_header_2", b, colors, ports, hexes)


HDR_WALL = 50.0                    # the header pipe's axis in front of the wall (the 9103308's slot: 20-70)


def harris_9103308(xb, zw=HDR_WALL):
    """Harris 9103308 adjustable wall bracket (90 deg, black) in the header's frame, centered on x xb: the wall leg
    against the wall at z -zw (102 x 38 x 4.8, two holes), the slotted leg along +z under the pipe, the U-bolt over the
    pipe (1/4-20, 1/2 in. pipe), its clamp plate and nuts under the leg. Scaled from the catalog photo by the U-bolt
    and nuts (C)."""
    t, w = 4.8, 38.0
    wall = box(xb - w / 2, xb + w / 2, -70.0, 32.0, -zw, -zw + t)
    for y in (-45.0, 7.0):
        wall = wall.cut(cyl(4.4, (xb, y, -zw - 1.0), (0, 0, 1), t + 2.0))
    leg = box(xb - w / 2, xb + w / 2, -10.67 - t, -10.67, -zw, 26.0)
    leg = leg.cut(box(xb - 3.4, xb + 3.4, -20.0, -5.0, -zw + 20.0, 20.0))   # the slot
    leg = leg.cut(box(xb - 22.0, xb + 22.0, -20.0, -5.0, -3.4, 3.4))         # (the U-bolt's legs pass in the slot's line)
    br = fuse([wall, leg])
    ub = [cyl(3.17, (xb, -10.67 - t - 14.0, zz), (0, 1, 0), 14.0 + t + 10.67) for zz in (-14.3, 14.3)]
    arc = G.revolve([(11.1, -3.17), (17.4, -3.17), (17.4, 3.17), (11.1, 3.17)]).rotate(V(0, 0, 0), V(1, 0, 0), 90) \
        .translate(V(xb, 0, 0))
    arc = arc.intersect(box(xb - 20.0, xb + 20.0, 0, 20.0, -20.0, 20.0))
    clamp = box(xb - 9.5, xb + 9.5, -10.67 - t - 1.6, -10.67 - t, -22.0, 22.0)
    nuts = [hex_prism(11.1, 5.6, (xb, -10.67 - t - 1.6, zz), (0, -1, 0)) for zz in (-14.3, 14.3)]
    return br, fuse(ub + [arc, clamp] + nuts)


src("cylinder_rack", vendor="Justrite", pn="35306 gas-cylinder process stand, 2 cylinders, 11-gauge steel, panel on top",
    grade="B (envelope: the maker's table) / C (members: scaled photo)", read="2026-12-11",
    url="https://www.justrite.com/gas-cylinder-process-stand-2-cylinder-capacity-steel-35306",
    price="$522 (Justrite, 2026-12-11)",
    dims="Justrite gas-cylinder brochure p. 15 table and the product page: 72 x 28 x 10.5 in. (1829 x 705 x 267; the "
         "page gives 27.75 in. wide), welded 11-gauge (3.04) steel, powder-coated; cylinders 4-12 in.; one 1.5 in. "
         "polypropylene strap a cylinder; 4 floor-anchor holes in the base, Ø0.406 in. (10.31; 'Mounting Holes: (4) "
         "0.406\"' in the maker's specs as Cal Pac Lab lists them, read 2026-12-12, #407; Global Industrial's copy: "
         "four 5/16 or 3/8 in. fasteners). Members scaled from the brochure's 35306 "
         "photo by its 72 in. height along the near upright (2.30 mm/px; a 3/4 view, so +-10 %): the control panel "
         "352 tall across the full width on the uprights' fronts, uprights 38 square, the cylinder bracket 115 tall "
         "(660-775 up) and 28 deep with its bumper, a 40 channel 240-280 up between the uprights, a base plate with "
         "end gussets 150 tall at the uprights sloping to 25 at the front. Strap slots, the bumper's section and the "
         "anchor holes' places are guessed. Fitted to that photo (gv_fit_35306.py, out/fit_35306.json; one view, a "
         "pinhole camera of f 2004 px, a capped size-300 cylinder in the left slot): silhouette IoU 0.872. The base's "
         "corners land within 1.2-1.5 px (3 mm) and the panel's within 6-9 px (14-22 mm): cast back onto its plane, "
         "the photo's panel is 746 x 363 (+-10) with its top at 1834, against 705 x 352 drawn to the maker's "
         "27.75-28 in. width, which is kept. Justrite publishes the envelope only (no drawing or CAD on its page or in "
         "the brochure), so the members stay C. To lift them to B: measure the stand on arrival (the panel's height "
         "and holes, the bracket's height and depth).", license="maker's table (facts); photo not copied")
JR = dict(W=705.0, D=267.0, H=1829.0, t=3.04, up=38.0, panel_h=352.0, br_z=(660.0, 775.0), br_d=28.0,
          anchor_d=0.406 * 25.4)   # #407: the maker's 0.406 in. mounting holes (was Ø13, guessed)


def justrite_35306(cyl_y=(-127.0, 127.0), cyl_r=117.475):
    """Frame: floor at z 0; the uprights' backs on x 0, the stand toward +x (the cylinders stand at x up + br_d +
    their radius); width centered on y 0. Straps round cylinders at cyl_y."""
    W, D, H, t, u = JR["W"], JR["D"], JR["H"], JR["t"], JR["up"]
    yo = W / 2
    b = {}
    ups = [box(0, u, sy * yo - (u if sy > 0 else 0), sy * yo + (0 if sy > 0 else u), t, H - 6.0) for sy in (-1, 1)]
    b["uprights"] = fuse(ups)
    b["panel"] = box(u, u + t, -yo, yo, H - JR["panel_h"], H)
    z0, z1 = JR["br_z"]
    xf = u + JR["br_d"]
    brk = fuse([box(u, xf - 3.0, -yo + u, yo - u, z0, z0 + t), box(u, xf - 3.0, -yo + u, yo - u, z1 - t, z1),
                box(xf - 3.0 - t, xf - 3.0, -yo + u, yo - u, z0, z1)])
    for yc in cyl_y:                                            # the strap's slots beside each cylinder
        for sy in (-1, 1):
            brk = brk.cut(box(xf - 10.0, xf, yc + sy * (cyl_r - 8.0) - 3.0, yc + sy * (cyl_r - 8.0) + 3.0, 690.0, 745.0))
    b["bracket"] = brk
    b["bumper"] = box(xf - 3.0, xf, -yo + u, yo - u, z0 + 10.0, z1 - 10.0)
    b["channel"] = fuse([box(0, u, -yo + u, yo - u, 240.0, 240.0 + t), box(0, u, -yo + u, yo - u, 280.0 - t, 280.0),
                         box(u - t, u, -yo + u, yo - u, 240.0, 280.0)])
    base = box(0, D, -yo, yo, 0, t)
    for (x, y) in ((19.0, -yo + 60.0), (19.0, yo - 60.0), (D - 25.0, -yo + 25.0), (D - 25.0, yo - 25.0)):
        base = base.cut(cyl(JR["anchor_d"] / 2, (x, y, -1.0), (0, 0, 1), t + 2.0))
    gus = []
    for sy in (-1, 1):
        g = cq.Workplane("XZ").polyline([(0, t), (D, t), (D, 25.0), (u, 150.0), (0, 150.0)]).close().extrude(t).val()
        gus.append(g.translate(V(0, sy * yo + (t if sy < 0 else 0), 0)) if sy < 0 else g.translate(V(0, yo, 0)))
    b["base"] = fuse([base] + gus)
    straps = []
    for yc in cyl_y:
        ring = cyl(cyl_r + 2.0, (xf + cyl_r, yc, 698.0), (0, 0, 1), 38.1).cut(cyl(cyl_r, (xf + cyl_r, yc, 697.0), (0, 0, 1), 40.0))
        straps.append(ring.intersect(box(xf, xf + 2 * cyl_r + 5.0, yc - cyl_r - 5.0, yc + cyl_r + 5.0, 690.0, 740.0)))
    b["straps"] = fuse(straps)
    colors = dict(uprights=GRAY, panel=GRAY, bracket=GRAY, bumper=BLACK, channel=GRAY, base=GRAY, straps=BLACK)
    return GP("justrite_35306", b, colors, {}, [])


JR_HOLES = lambda: ((19.0, -JR["W"] / 2 + 60.0), (19.0, JR["W"] / 2 - 60.0), (JR["D"] - 25.0, -JR["W"] / 2 + 25.0),  # noqa: E731
                     (JR["D"] - 25.0, JR["W"] / 2 - 25.0))


def justrite_fixings(cyl_y=(-127.0, 127.0), cyl_r=117.475):
    """#409: what holds the 35306 and its cylinders to the room. Four 3/8 in. Simpson Titen HD screw anchors
    (THD37400H, 3-1/4 in. embedment; the base's 0.406 in. holes drilled out to 1/2 in.) and, so that each cylinder is
    held twice (BYU: secured independently, double fastened; FEMA E-74 6.4.2.3: two restraints), a 3/16 in. proof coil
    chain round each cylinder at z 255, its ends on the stand's lower channel. Same frame as justrite_35306."""
    t, u = JR["t"], JR["up"]
    xf = u + JR["br_d"]
    b = {}
    anc = []
    for (x, y) in JR_HOLES():
        anc.append(fuse([cyl(9.5, (x, y, t), (0, 0, 1), 7.0), cyl(4.76, (x, y, -82.5), (0, 0, 1), 82.5 + t)]))
    b["anchors"] = fuse(anc)
    ch = []
    for yc in cyl_y:
        ring = cyl(cyl_r + 7.0, (xf + cyl_r, yc, 252.0), (0, 0, 1), 6.0).cut(cyl(cyl_r + 2.0, (xf + cyl_r, yc, 251.0), (0, 0, 1), 8.0))
        ch.append(ring.intersect(box(xf, xf + 2 * cyl_r + 8.0, yc - cyl_r - 8.0, yc + cyl_r + 8.0, 250.0, 260.0)))
        for sy in (-1, 1):
            ch.append(box(u, xf, yc + sy * (cyl_r + 4.5) - 2.5, yc + sy * (cyl_r + 4.5) + 2.5, 252.0, 258.0))
    b["chains"] = fuse(ch)
    return GP("justrite_fixings", b, dict(anchors=GRAY, chains=GRAY), {}, [])


def cga580_end(check=False):
    """A pigtail's (or adapter's) CGA 580 end: the male nut and nipple screwed into a CGA 580 outlet. Frame: the outlet's
    face at z 0, the nut's thread inside it (z -13..0) and the nipple beyond; the hex (1-1/8 in.) and the hose ferrule
    toward +z; with check=True a check-valve body between (the cylinder end). Port 'hose' where the hose starts."""
    parts_ = [cyl(12.2, (0, 0, -13.0), (0, 0, 1), 13.0), cyl(6.0, (0, 0, -18.0), (0, 0, 1), 5.0),
              hex_prism(28.6, 12.0, (0, 0, 0), (0, 0, 1), rot=30)]
    z = 12.0
    if check:
        parts_.append(cyl(11.0, (0, 0, z), (0, 0, 1), 40.0))
        z += 40.0
    parts_.append(cyl(8.0, (0, 0, z), (0, 0, 1), 28.0))
    z += 28.0
    return GP("cga580_end", {"end": fuse(parts_)}, {"end": BRASS},
              {"valve": Port((0, 0, 0), (0, 0, -1), "cga580_nut", 0.965), "hose": Port((0, 0, z), (0, 0, 1), "hose", 0.25)},
              [Hex("CGA 580 nut", (0, 0, 6.0), (0, 0, 1), 28.6, 12.0)])


src("nps_cga580_adapter", vendor="Harris (Lincoln Electric), three parts drawn as one envelope", pn="9005708 union bushing "
    "(1.00-11.5 NPS RH x 1/2 MNPT, brass) + a 1/2 NPT brass coupling + 9005700 valve (1/2 MNPT x CGA 580, the header's "
    "own station valve): the header's 1.00-11.5 NPS outlet to the 25GX's CGA 580 nut", grade="D", read="2026-12-11",
    url="https://ch-delivery.lincolnelectric.com/api/public/content/39505c6182c64bc4ad815ef6580f19dc", price="not read",
    dims="drawn as a Ø32 body 55 long with a 1-5/8 in. hex nut. No maker lists a single 1.00-11.5 NPS to CGA 580 "
    "adapter. #363's integration takes Harris's three-part route (catalog pp. 22-26): the 9005708 union bushing on the "
    "header's union outlet, a 1/2 NPT coupling and the 9005700 packed valve, whose CGA 580 takes the 25GX. It keeps "
    "child 3's fitted 25GX and its hose (Harris's 3510 line regulator, the other route, would replace both) and puts a "
    "shutoff at the header's outlet. Lengths: Airgas lists the 9005708 at 2-3/16 in. (55.6) overall, 3000 psig; Harris "
    "publishes none for the three, so the 55 envelope stays (the chain will put the 25GX further out, and the "
    "9005700's CGA 580 leaves its side, so the regulator turns 90 deg: measure on arrival, then redraw it and re-lay "
    "the 7915A3)", license="no CAD")


def nps_cga580_adapter():
    """Frame: onto the header's outlet union at z 0 ('nps', facing -z); a CGA 580 female outlet at z 55 facing +z
    ('cga'), for the 25GX's inlet nut."""
    s = fuse([hex_prism(41.3, 18.0, (0, 0, 0), (0, 0, 1), rot=30), cyl(16.0, (0, 0, 18.0), (0, 0, 1), 37.0)])
    s = s.cut(cyl(12.3, (0, 0, 55.0 - 14.5), (0, 0, 1), 15.0))
    return GP("nps_cga580_adapter", {"adapter": s}, {"adapter": BRASS},
              {"nps": Port((0, 0, 0), (0, 0, -1), "nps_1.00", 1.0), "cga": Port((0, 0, 55.0), (0, 0, 1), "cga580_f", 0.965)},
              [Hex("adapter nut", (0, 0, 9.0), (0, 0, 1), 41.3, 18.0)])


# ==================================================================================================
# Made parts: the gas panel plate (G1b/G3b/G7), the HEPA stand, the cylinder stand's chain bracket
# ==================================================================================================
src("gas_panel", vendor="made (6061 plate, 1/4 in.)", pn="(drawn here)", grade="made", read="2026-12-10", url="",
    price="in parts.csv G7's estimate", dims="our design: 380 x 460 x 6.35 plate on two 50 x 50 x 6.35 angles, "
    "standing on the bench at its front left; holes for the RMC-104's back ports", license="ours")


def gas_panel(W=380.0, H=460.0, t=6.35, holes=()):
    """Frame: the plate in the x-z plane, its front face at y 0 (parts on the front toward -y), bottom on z 0, x from
    0 to W. holes: [(x, z, d)] through-holes. Two angle feet behind it on the bench."""
    plate = box(0, W, 0, t, 0, H)
    for (x, z, d) in holes:
        plate = plate.cut(cyl(d / 2, (x, -1.0, z), (0, 1, 0), t + 2.0))
    feet = fuse([fuse([box(x0, x0 + 40.0, t, t + 6.35, 0, 50.0), box(x0, x0 + 40.0, t, t + 50.0, 0, 6.35)])
                 for x0 in (20.0, W - 60.0)])
    return GP("gas_panel", {"plate": plate, "feet": feet}, {"plate": ALU, "feet": ALU_D}, {}, [])


src("hepa_stand", vendor="made (aluminum)", pn="(drawn here)", grade="made", read="2026-12-10", url="", price="< $50",
    dims="our design: 140 x 140 x 6.35 base, two 6.35 x 40 uprights and a split clamp ring (Ø88 bore, 20 tall) holding "
         "the 5169K72 by its can, its outlet 60 above the bench", license="ours")


def hepa_stand(lift=60.0, can_r=43.9):
    """Frame: base on z 0 centered on the housing's axis (x 0, y 0); the housing's outlet boss's bottom at z lift."""
    base = box(-70.0, 70.0, -70.0, 70.0, 0, 6.35).cut(cyl(25.0, (0, 0, -1), (0, 0, 1), 9.0))
    zc = lift + 30.0
    ups = fuse([box(-70.0, -63.65, -20.0, 20.0, 6.35, zc + 10.0), box(63.65, 70.0, -20.0, 20.0, 6.35, zc + 10.0)])
    ring = cyl(can_r + 10.0, (0, 0, zc - 10.0), (0, 0, 1), 20.0).cut(cyl(can_r + 0.3, (0, 0, zc - 11.0), (0, 0, 1), 22.0))
    arms = fuse([box(-64.0, -can_r - 5.0, -10.0, 10.0, zc - 10.0, zc + 10.0),
                 box(can_r + 5.0, 64.0, -10.0, 10.0, zc - 10.0, zc + 10.0)])
    return GP("hepa_stand", {"stand": fuse([base, ups, ring, arms])}, {"stand": ALU}, {}, [])


src("dixon_barb_half", vendor="Dixon Valve", pn="1021608C, 1 in. male hose barb x 1/2-14 NPTF, C360 brass", grade="B",
    read="2026-12-11", url="https://api.dixonvalve.com/sites/default/files/dixon_dim_spec/1021608C.PDF", price="not read",
    dims="Dixon's 2D drawing (rev A): 2.19 in. (55.6) overall, the barb 1.19 (30.2) to the hex, the thread 0.75 "
    "(19.05) from the hex, so the hex 0.25 (6.35) long, 1-1/16 hex (27.0), barb crest Ø1 in. (the hose ID), bore "
    "Ø27/32 (21.4) on the barb side and Ø9/16 (14.3) on the thread side. Scaled from the drawing (marked 'do not "
    "scale', so these are C): 6 ramps, root Ø23.3 +-0.5, the bore's step 23.5 +-1 from the thread's end",
    license="drawing not reproduced; our geometry from its dimensions")


def dixon_1021608C():
    """Dixon 1021608C: the pipe end at z 0 ('npt', facing -z, 1/2 NPTF male), the hex, the barb's tip at z 55.63
    ('barb', facing +z, for 1 in. ID hose)."""
    L, thr_L, hx_L, crest, root, n = 55.63, 19.05, 6.35, 25.4, 23.3, 6
    od = NPT[0.5][0]
    thr = cone(od / 2 - thr_L / 32.0, od / 2, (0, 0, 0), (0, 0, 1), thr_L)
    hx = hex_prism(26.99, hx_L, (0, 0, thr_L), (0, 0, 1))
    z0, pitch = thr_L + hx_L, (L - thr_L - hx_L) / n
    barbs = [cone(crest / 2, root / 2, (0, 0, z0 + k * pitch - 0.01), (0, 0, 1), pitch + 0.02) for k in range(n)]
    sol = fuse([thr, hx] + barbs)
    sol = sol.cut(cyl(14.29 / 2, (0, 0, -1), (0, 0, 1), 24.5)).cut(cyl(21.43 / 2, (0, 0, 23.5), (0, 0, 1), L))
    return GP("dixon_1021608C", {"barb": sol}, {"barb": BRASS},
              {"npt": Port((0, 0, 0), (0, 0, -1), "npt_m", 0.5), "barb": Port((0, 0, L), (0, 0, 1), "hose", 1.0)},
              [Hex("hex", (0, 0, thr_L + hx_L / 2), (0, 0, 1), 26.99, hx_L)])


src("air_filter", vendor="Parker (Catalog 0650-E)", pn="EM25, sintered-bronze muffler/filter, 1/4 NPT (inlet filter on "
    "the vent valve, G-03)", grade="B", read="2026-12-11",
    url="https://catalog.jamiesonequipment.com/Asset/Parker%20EM%20Series%20Mufflers%20Brochure%20JEC.pdf",
    price="< $10", dims="Parker's table: 1/4 in. pipe thread, 1.32 in. (33.5) overall, 9/16 in. (14.29) hex. The rest "
    "scaled from the series photo beside the table, by ratio (the photo is a larger size; C): thread 10.5 (B1.20.1's "
    "L2 for 1/4 NPT is 10.2), hex 5.0 +-1, a cone-shaped element 18.0 +-1.5 tall from Ø14.9 +-1 at the hex to Ø8 "
    "+-1.5 under a rounded top", license="facts; photo not reproduced")


def breather():
    """Parker EM25: the pipe end at z 0 ('npt', facing -z), the hex, the sintered element to +z (33.5 overall)."""
    thr_L, hx_L = 10.5, 5.0
    od = NPT[0.25][0]
    z1 = thr_L + hx_L
    el = fuse([cone(7.45, 4.0, (0, 0, z1), (0, 0, 1), 16.0), cyl(4.0, (0, 0, z1 + 16.0), (0, 0, 1), 0.5),
               cq.Solid.makeSphere(4.0, V(0, 0, z1 + 16.0), angleDegrees1=0, angleDegrees2=90)])
    el = el.intersect(box(-10, 10, -10, 10, z1, 33.5))
    s = fuse([cone(od / 2 - thr_L / 32.0, od / 2, (0, 0, 0), (0, 0, 1), thr_L),
              hex_prism(14.29, hx_L, (0, 0, thr_L), (0, 0, 1)), el])
    s = s.cut(cyl(3.5, (0, 0, -1), (0, 0, 1), z1 + 1.0))
    return GP("breather", {"filter": s}, {"filter": BRASS_D},
              {"npt": Port((0, 0, 0), (0, 0, -1), "npt_m", 0.25)}, [Hex("hex", (0, 0, thr_L + hx_L / 2), (0, 0, 1), 14.29, hx_L)])


src("hex_nipple", vendor="Parker (Catalog 3501E, p. J6)", pn="216P-12-8, brass hex nipple reducer, 3/4 x 1/2 NPT "
    "(McMaster's 50785K is the same class)", grade="B", read="2026-12-11",
    url="https://www.wilson-company.com/images/document/FSC/3501E-J.pdf", price="< $15",
    dims="Parker's table: 3/4 x 1/2 NPT, 1-1/16 in. hex (26.99), L 1.80 in. (45.72), flow dia. .564 in. (14.33); the "
    "216P-12's .752 (19.10) taken for the 3/4 end's bore. Scaled from the catalog's section drawing (C): the 3/4 thread "
    "20.7 +-2 (B1.20.1's L4 is 20.2), the hex 11.1 +-3, the 1/2 thread 13.9 +-2 (L2 13.6), the bore's step in the "
    "hex", license="facts")


def hex_nipple(big=0.75, small=0.5, Lb=20.7, Ls=13.9, hex_af=26.99, L=45.72, bore_b=19.10, bore_s=14.33):
    """Parker 216P-12-8. Frame: the big end's face at z 0 ('big', facing -z), the hex, the small end's face at z L
    ('small', facing +z)."""
    ob, os_ = NPT[big][0], NPT[small][0]
    hex_h = L - Lb - Ls
    a = cone(ob / 2 - Lb / 32.0, ob / 2, (0, 0, 0), (0, 0, 1), Lb)
    h = hex_prism(hex_af, hex_h, (0, 0, Lb), (0, 0, 1))
    c = cone(os_ / 2, os_ / 2 - Ls / 32.0, (0, 0, Lb + hex_h), (0, 0, 1), Ls)
    zs = Lb + 0.53 * hex_h
    s = fuse([a, h, c]).cut(cyl(bore_b / 2, (0, 0, -1), (0, 0, 1), zs + 1)).cut(cyl(bore_s / 2, (0, 0, zs - 0.5), (0, 0, 1), L))
    return GP("hex_nipple", {"nipple": s}, {"nipple": BRASS},
              {"big": Port((0, 0, 0), (0, 0, -1), "npt_m", big), "small": Port((0, 0, L), (0, 0, 1), "npt_m", small)},
              [Hex("hex", (0, 0, Lb + hex_h / 2), (0, 0, 1), hex_af, hex_h)])


src("hepa_cradle", vendor="made (6061)", pn="(drawn here)", grade="made", read="2026-12-10", url="", price="< $30",
    dims="our design: a 6.35 mm base and two V blocks under the lying 5169K72's can", license="ours")


def hepa_cradle(he, zb):
    """Two V blocks on a base plate under a lying 5169K72 (he: the placed housing), on the bench at zb. The axis comes
    from the outlet port (on the axis, facing out of the can's bottom); the blocks sit under the can (Ø87.9), 30 and 65
    from the outlet's face, clear of the lid and its bail clips."""
    o = np.array(he.ports["out"].p, float)
    a = -np.array(he.ports["out"].d, float)                   # from the outlet into the can
    r = 87.9 / 2 + 2.0                                        # the can's rolled seams stand ~1.5 proud
    blocks = []
    pts = [o + a * 32.0, o + a * 62.0]
    ax_x = abs(a[0]) > abs(a[1])
    for q in pts:
        if ax_x:
            blk = box(q[0] - 6.0, q[0] + 6.0, q[1] - r - 8.0, q[1] + r + 8.0, zb + 6.35, q[2] - r * 0.4)
            blk = blk.cut(cyl(r, (q[0] - 7.0, q[1], q[2]), (1, 0, 0), 14.0))
        else:
            blk = box(q[0] - r - 8.0, q[0] + r + 8.0, q[1] - 6.0, q[1] + 6.0, zb + 6.35, q[2] - r * 0.4)
            blk = blk.cut(cyl(r, (q[0], q[1] - 7.0, q[2]), (0, 1, 0), 14.0))
        blocks.append(blk)
    c = (pts[0] + pts[1]) / 2
    w = (50.0, 2 * r + 16.0) if ax_x else (2 * r + 16.0, 50.0)          # under the can only (the lid's rim is lower)
    base = box(c[0] - w[0] / 2, c[0] + w[0] / 2, c[1] - w[1] / 2, c[1] + w[1] / 2, zb, zb + 6.35)
    return GP("hepa_cradle", {"cradle": fuse([base] + blocks)}, {"cradle": ALU}, {}, [])
