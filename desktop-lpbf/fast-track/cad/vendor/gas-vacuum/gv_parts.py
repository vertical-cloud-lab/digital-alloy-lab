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
    hexes = [Hex("body flats (backup)", (0, 0, 0), (1, 0, 0), flats, flats)]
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


def tube_reducer(nut=0.5, stub=0.75, A=53.8, hex_af=22.2, stub_L=25.0, E=10.4):
    """Brennan N2406-08-12 (1/2 in. nut end x 3/4 in. tube stub; Swagelok SS-810-R-12): the nut's back face at z 0
    ('nut', facing -z), the stub's end at z A ('stub', facing +z; it goes into a 3/4 in. port to that port's tube
    stop)."""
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
    (0.5, 0.5): dict(pn="N2404-08-08-SS", A=49.0, F=22.23, B=19.1, E=10.4)}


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
src("cb75", vendor="Control Devices (GoVets)", pn="CB75", grade="C", read="2026-12-10",
    url="https://www.portlandcompressor.com/store/34-bronze-check-valve",
    price="$81.61 regular (GoVets, 2026-12-09; parts.csv G3b)",
    dims="3/4 FNPT in line, plugged 1/8 NPT side tap (Portland Compressor); 1-1/2 in. hex x 2-7/8 in. long (Zoro "
         "listing, seen only in a search summary: unverified); cast brass, vertical or horizontal; the body's waist "
         "is an estimate. Measure on arrival.", license="no CAD found (controldevices.net errors)")


def cb75():
    """Frame: flow along +z; 'in' at z 0 facing -z, 'out' at z 73.0 facing +z; the 1/8 NPT tap toward +y."""
    L, af = 73.0, 38.1
    ends = [hex_prism(af, 19.0, (0, 0, 0), (0, 0, 1)), hex_prism(af, 19.0, (0, 0, L - 19.0), (0, 0, 1))]
    waist = cyl(17.5, (0, 0, 18.0), (0, 0, 1), L - 36.0)
    tap = fuse([cyl(7.0, (0, 0, L / 2), (0, 1, 0), 20.0), hex_prism(14.3, 5.0, (0, 20.0, L / 2), (0, 1, 0))])
    sol = fuse(ends + [waist, tap])
    od = NPT[0.75][0]
    sol = sol.cut(cyl(od / 2 + 0.05, (0, 0, -0.5), (0, 0, 1), 17.0)).cut(cyl(od / 2 + 0.05, (0, 0, L - 16.5), (0, 0, 1), 17.0))
    sol = sol.cut(cyl(9.5, (0, 0, 0), (0, 0, 1), L))
    hexes = [Hex("inlet hex", (0, 0, 9.5), (0, 0, 1), af, 19.0), Hex("outlet hex", (0, 0, L - 9.5), (0, 0, 1), af, 19.0)]
    ports = {"in": Port((0, 0, 0), (0, 0, -1), "npt_f", 0.75), "out": Port((0, 0, L), (0, 0, 1), "npt_f", 0.75)}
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
