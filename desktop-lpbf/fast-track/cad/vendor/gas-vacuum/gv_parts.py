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
from gv_core import GP, Hex, IN, Port, V, box, comp, cone, cyl, fuse, hex_prism, rbox, revolve  # noqa: E402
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
              [Hex("wing nut (by hand)", (32.6 * wx, 32.6 * wy, 0), (-wy, wx, 0), 0.0, 0.0)])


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
              [Hex("lever (by hand)", (62.1, 0, 70.0), (0, 0, 1), 0.0, 0.0)])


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
src("mcm_4396K21", vendor="McMaster-Carr", pn="4396K21", grade="C", read="2026-11-20 (vendor_parts.py)",
    url="https://www.mcmaster.com/4396K21/", price="$587.53 each (2026-11-17)",
    dims="overall 14-1/2 x 5-5/8 x 12 in. to the handle (listing); layout (motor, pump block, handle, flare intake on "
         "top) scaled from the catalog photo by the listed length; 1/4, 3/8 and 1/2 in. male flare intakes; 1/2 NPT "
         "male exhaust (listing); no CAD offered", license="no CAD")


def mcm_4396K21():
    """Frame (vendor_parts): centered in x and y, feet on z 0, length along x (motor +x, pump block -x); the flare
    intake on top of the block at (-89.2, 30, 245) pointing +z."""
    s = VP.mcm_4396K21()
    return GP("mcm_4396K21", {"pump": s}, {"pump": BLUE},
              {"intake": Port((-89.15, 30.0, 245.0), (0, 0, 1), "flare_m", 0.375)}, [])
