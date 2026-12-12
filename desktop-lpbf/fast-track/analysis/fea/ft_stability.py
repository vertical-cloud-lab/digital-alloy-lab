"""Stability of the fast-track machine and what stands around it (#409): tip-over and sliding under IEC 61010-1's
tilt and push, earthquake anchoring by ASCE 7-22 chapter 13 at the Clyde Building, and BYU's cylinder rules.
Each check is a hand calculation with its inputs written out; run `python ft_stability.py` to rewrite
`analysis/out/fea/stability.json` and print the verdict table (markdown). The cabinet stand's plates and bolts are read
from cad/ft_electrical.py (STAND_PLATE, LEG_PLATE), so it needs CadQuery on the path, as the CAD does.

Rules used (read 2026-12-12; links in SOURCES):
- IEC 61010-1:2010+A1:2016 clause 7.4 (it was 7.3 in the 2001 edition): (a) a 10 deg tilt in any direction, all but
  hand-held equipment; (b) a horizontal force of 250 N or 20 % of the weight, whichever is less, at the top (or at
  2 m if taller), for equipment at least 1 m tall and 25 kg, or floor-standing; it must not overbalance. Doors and
  lids: the clause tests them closed unless a test says otherwise; Sterling asked for them open too, so both are run.
  There is no "50 N or 10 %" test in 61010-1; that figure does not appear in 62368-1 either (its 50 N is a
  wall-mount pull).
- ASCE 7-22 13.3.1: Fp = 0.4 SDS Ip Wp (Hf / Rmu)(CAR / Rpo), 0.3 SDS Ip Wp <= Fp <= 1.6 SDS Ip Wp; vertical
  +-0.2 SDS Wp. At grade Hf = 1 and Rmu = 1 (CB 154 is taken to be on the Clyde Building's ground floor: its number
  and the facility record suggest so, but neither says it; the upper bound, a roof-level Hf of 3.5 with Rmu 1.3, is
  run too). 13.1.4: positively attached components of 400 lb or less with the center of mass 4 ft or less above the
  floor, flexible connections and Ip = 1 are exempt in SDC D; the machine's bench is heavier, so it is not.
  Friction may not resist seismic forces (13.4). Anchors in concrete take Omega_0p = 2.0 (Table 13.6-1, 7-22).
- ASD combinations for the anchors (ASCE 7-22 2.4.5): uplift (0.6 - 0.14 SDS) D against 0.7 Omega_0p Fp, so the
  allowable anchor values (Simpson's ESR-2713 tables) apply directly.
- BYU Laboratory and Chemical Safety Program (reviewed Dec 2020) p. 62: uncapped cylinders secured independently to
  a solid element of the lab structure; BYU's chemical storage sheet: cylinders double fastened to the wall or to a
  cabinet bolted to the floor. IFC 2024 5303.5.3 (Utah's code from 2026-07-01): secured against falling from contact,
  vibration or seismic activity.
"""
from __future__ import annotations

import json
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "out" / "fea"
G = 9.81
IN, LB = 25.4, 4.44822

SOURCES = {
    "usgs": "https://earthquake.usgs.gov/ws/building-codes/asce7-22/calculate?latitude=40.2470&longitude=-111.6480"
            "&riskCategory=III&siteClass=Default&title=x",
    "iec61010": "IEC 61010-1:2010+A1:2016 clause 7.4, read in the IECEE test report form inside a public SGS CB report "
                "(https://storage.mtender.gov.md/get/cb9dcdd1-c59e-43c3-89dd-cbe55fab4ba9-1753440070412, checklist "
                "pp. 30-31)",
    "asce7": "ASCE 7-22 13.3.1 and Table 13.6-1, as printed in FEMA P-2192-V1 p. 305 (https://nibs.org/wp-content/uploads/"
             "2025/04/fema_nehrp_design-examples-and-training-materials_volume01.pdf) and the 2020 NEHRP Provisions",
    "titen": "Simpson Titen HD, ICC-ES ESR-2713 (https://icc-es.org/wp-content/uploads/report-directory/ESR-2713.pdf), "
             "3/8 in. in cracked 2,500 psi concrete: allowable tension 575 lb static and 420 lb seismic at 2-1/2 in. "
             "embedment, 1,255 and 920 lb at 3-1/4 in.",
    "byu": "https://web.archive.org/web/20240724021509/https://risk.byu.edu/00000177-ac92-d076-ab7f-aed6c1b00001/"
           "laboratory-and-chemical-safety-program (p. 62)",
    "byu_storage": "https://web.archive.org/web/20211106235743/https://risk.byu.edu/0000017a-0b5f-d24c-affb-fbffae7c0001/"
                   "chemical-storage-and-compatibility",
    "ucb": "https://web.archive.org/web/20241031132124/http://ehs.berkeley.edu/sites/default/files/publications/"
           "non-structural_earthquake_seismic_bracing_safety_program.pdf",
    "nds": "AWC NDS 2018 12.2.2: wood screw withdrawal W = 2850 G^2 D lb per inch of thread in the main member; "
           "hard maple G = 0.63 (NDS Table 12.3.3A)",
    "justrite": "https://www.cplabsafety.com/gas-cylinder-process-stand-2-cylinder-capacity-steel-justrite/jp-35306",
}

SDS = 1.05                    # USGS ASCE 7-22, Risk Category III, site class Default: Ss 1.50, S1 0.56, SMS 1.58, SM1 1.16,
#                               SDS 1.05, SD1 0.77, SDC D (read 2026-12-12)
IP = 1.0                      # argon is inert; nothing here is needed for life safety after an earthquake
OMEGA = 2.0
MU = 0.30                     # friction, steel or rubber glides on sealed concrete, and feet on maple (est.)
FLOOR_TOP = 36 * IN           # the bench top above the floor (ef_fixture.BENCH height)


def fp(W, car=1.0, rpo=1.5, hf=1.0, rmu=1.0):
    """ASCE 7-22 13.3.1 horizontal seismic force (N) on a component of weight W (N)."""
    f = 0.4 * SDS * IP * W * (hf / rmu) * (car / rpo)
    return min(max(f, 0.3 * SDS * IP * W), 1.6 * SDS * IP * W)


UPPER = dict(hf=3.5, rmu=1.3)     # the bound if CB 154 were at the roof of the building


def tip_tilt(h_cm, d):
    """10 deg tilt: the center of mass h_cm over the base must stay inside the tipping edge d away. Margin = d / (h tan 10)."""
    return d / (h_cm * math.tan(math.radians(10.0)))


def push(W, h_top, d, tall_and_heavy=True):
    """IEC 61010-1 7.4 b: F = min(250 N, 0.2 W) at the top (2 m at most). Returns (F, h, overturning margin, sliding
    margin)."""
    F = min(250.0, 0.2 * W)
    h = min(h_top, 2000.0)
    return F, h, W * d / (F * h), MU * W / F


def anchors_uplift(W, h_cm, d_rest, lever, n_t, F):
    """ASD tension per anchor (N): the anchors n_t on the far side, lever from the tipping edge, against the weight's
    arm d_rest, under 0.7 Omega_0p F at h_cm with (0.6 - 0.14 SDS) D."""
    t = (0.7 * OMEGA * F * h_cm - (0.6 - 0.14 * SDS) * W * d_rest) / lever
    return max(t, 0.0) / n_t


def _hull(pts):
    """Convex hull of 2D points, counter-clockwise (Andrew's monotone chain)."""
    pts = sorted(set(pts))
    if len(pts) <= 2:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def _dist(p, a, b):
    """Distance from p to the line through a and b, positive on the left of a -> b (inside a counter-clockwise hull)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    return (dx * (p[1] - a[1]) - dy * (p[0] - a[0])) / math.hypot(dx, dy)


def interaction(t, ta, v, va):
    return (t / ta) ** (5 / 3) + (v / va) ** (5 / 3)


def rows():
    R = []

    def add(item, check, value, limit, margin, note="", verdict=None):
        R.append(dict(item=item, check=check, value=value, limit=limit, margin=round(margin, 2),
                      verdict=verdict or ("pass" if margin >= 1.0 else "fail"), note=note))

    # ---------------------------------------------------------------- the machine on its bench (the whole assembly)
    # masses (kg) and centers (world mm, z over the bench top); the bench's from its parts (maple 705 kg/m3, 14 ga steel)
    items = {
        "bench (Global 606987BL, maple top, frame, B3781742 shelf; est.)": (110.6, (48.4, 97.2, 600.0 - FLOOR_TOP)),
        "machine: gantry, base frame, box, head, stages (est. from the CAD's members)": (48.0, (-28.0, 45.0, 322.0)),
        "IPG laser, 6U chassis (lo_parts)": (50.0, (-613.7, 120.0, 133.0)),
        # #408's inventory (FT-1) and the uprights, 43.6 kg at z 700; with #408's table and B9's four plates (1.7 + 2.3 kg,
        # est., low down) since the merge, 47.6 kg (as ft_fixture.EQUIP)
        "control cabinet on its stand and table (#408's inventory, FT-1)": (47.6, (514.8, 105.5, 652.4)),
        "PC (est.)": (10.0, (547.0, 116.0, 190.0)),
        "gas panel (est.)": (6.0, (-570.0, -272.0, 230.0)),
        "trace O2 analyzer (est.)": (6.0, (-60.0, 311.0, 120.0)),
        "fiber mast, boom, drop and reel (ft_mast)": (4.1, (-342.9, 394.2, 800.0)),
    }
    M = sum(m for m, _ in items.values())
    cx = sum(m * c[0] for m, c in items.values()) / M
    cy = sum(m * c[1] for m, c in items.values()) / M
    cz = sum(m * c[2] for m, c in items.values()) / M + FLOOR_TOP      # over the floor
    W = M * G
    # tipping lines: the legs' centers (ef_fixture: 38 mm in from the edges, 2 in. legs)
    x0, x1, y0, y1 = -866.0 + 38 + 25.4, -866.0 + 72 * IN - 38 - 25.4, -360.0 + 38 + 25.4, -360.0 + 36 * IN - 38 - 25.4
    # doors and lid open: the cabinet's door (est. 7.5 kg of its 22.7 kg) swung 90 deg moves 300 mm out (+x) and
    # 300 mm along y; the box's door and lid (est. 3 kg) move 150 mm forward (-y)
    cxo = cx + (7.5 * 300.0) / M
    cyo = cy + (7.5 * -300.0 - 3.0 * 150.0) / M
    d_front, d_front_open = cy - y0, cyo - y0
    d_min = min(d_front, y1 - cy, cx - x0, x1 - cx)
    d_min_open = min(d_front_open, y1 - cyo, cxo - x0, x1 - cxo)
    h_top = FLOOR_TOP + 894.1 + 272.6                                   # the mast's boom top over the floor
    add("machine on its bench", "10 deg tilt, doors closed", f"CoM {cz:.0f} mm high, {d_min:.0f} mm in from the "
        f"nearest leg line", "stays inside", tip_tilt(cz, d_min))
    add("machine on its bench", "10 deg tilt, doors and lid open", f"{d_min_open:.0f} mm in", "stays inside",
        tip_tilt(cz, d_min_open))
    F, h, mo, ms = push(W, h_top, d_min_open)
    add("machine on its bench", f"push {F:.0f} N at {h / 1000:.1f} m (7.4 b), doors open, unanchored",
        f"{F * h / 1000:.0f} N m against {W * d_min_open / 1000:.0f} N m", "does not overbalance", mo)
    add("machine on its bench", f"sliding under the {F:.0f} N push, unanchored", f"{F:.0f} N against mu W = {MU * W:.0f} N",
        "does not slide", ms, "mu 0.3 (est.)")
    f_ = fp(W)
    add("machine on its bench", "ASCE 7 13.1.4 exemption", f"{M / 0.4536:.0f} lb, CoM {cz / 304.8:.1f} ft",
        "<= 400 lb and <= 4 ft", 400.0 / (M / 0.4536), "so it must be anchored", verdict="not exempt")
    rest = (1 - 0.2 * SDS) * W * d_min
    add("machine on its bench", "earthquake, unanchored: overturning", f"Fp {f_:.0f} N ({f_ / W:.3f} W) at {cz:.0f} mm",
        f"(1 - 0.2 SDS) W d = {rest / 1000:.0f} N m", rest / (f_ * cz), "and friction may not count (13.4)")
    lev = y1 - y0
    t = anchors_uplift(W, cz, d_min, lev, 2, f_)
    v = 0.7 * OMEGA * f_ / 4
    ta, va = 420 * LB, 420 * LB                    # Titen HD 3/8 x 2-1/2 in. seismic tension; shear taken as equal
    add("machine on its bench", "earthquake, 4 x 3/8 in. Titen HD (2-1/2 in.) through clips on the legs",
        f"T {t:.0f} N, V {v:.0f} N an anchor", f"T {ta:.0f} N, V {va:.0f} N (ESR-2713, seismic)",
        1 / max(interaction(t, ta, v, va), 1e-9) ** 0.6, "B7")
    fu = fp(W, **UPPER)
    tu = anchors_uplift(W, cz, d_min, lev, 2, fu)
    vu = 0.7 * OMEGA * fu / 4
    add("machine on its bench", "the same anchors if CB 154 were at roof level (Hf 3.5, Rmu 1.3)",
        f"T {tu:.0f} N, V {vu:.0f} N", f"T {ta:.0f} N, V {va:.0f} N", 1 / max(interaction(tu, ta, vu, va), 1e-9) ** 0.6,
        f"Fp {fu / W:.3f} W")
    # the clip (3 x 3 x 3/8 in. A36, 2-1/2 in. wide): its floor leg bends between the vertical leg's face and the
    # anchor 47.5 mm out; the 3/8 in. bolt bears on both 14 ga walls of the leg (AISC J3.10, 2.4 d t Fu)
    t_cl = max(tu, t)
    sig_cl = t_cl * (47.5 - 9.525) / (63.5 * 9.525 ** 2 / 6.0)
    add("machine on its bench", "the clips (B7) at the upper bound: the floor leg's bending", f"{sig_cl:.0f} MPa",
        "0.6 Fy = 149 MPa (A36, ASD)", 149.0 / sig_cl)
    v_cl = math.hypot(tu, vu)
    brg = 2 * 2.4 * 9.525 * 1.9 * 310.0 / 2.0           # two walls, A513 tube Fu 310 MPa (est.), Omega 2.0
    add("machine on its bench", "the clip's bolt bearing on the leg's walls, upper bound", f"{v_cl:.0f} N",
        f"{brg:.0f} N (2 x 2.4 d t Fu / 2.0)", brg / v_cl)
    assembly = dict(M=M, com=(cx, cy, cz), com_open=(cxo, cyo), legs=(x0, x1, y0, y1), Fp=f_, Fp_upper=fu)

    # ---------------------------------------------------------------- the laser on the bench
    m, h_l, hw = 50.0, 133.0, 224.0                # mass, CoM over the top, half its 448 mm width
    Wl = m * G
    add("IPG laser on the bench", "10 deg tilt", f"CoM {h_l:.0f} mm, {hw:.0f} mm in", "stays inside", tip_tilt(h_l, hw))
    F, h, mo, ms = push(Wl, 266.0, hw)
    add("IPG laser on the bench", f"push {F:.0f} N at its top (7.4 b does not require it: < 1 m tall)",
        f"{F * h / 1000:.1f} N m against {Wl * hw / 1000:.0f} N m", "does not overbalance", mo)
    add("IPG laser on the bench", f"sliding under {F:.0f} N, no chocks", f"{F:.0f} N against {MU * Wl:.0f} N",
        "does not slide", ms)
    fl = fp(Wl)
    add("IPG laser on the bench", "earthquake, no chocks: sliding", f"Fp {fl:.0f} N",
        f"(1 - 0.2 SDS) mu W = {(1 - 0.2 * SDS) * MU * Wl:.0f} N", (1 - 0.2 * SDS) * MU * Wl / fl,
        "and friction may not count (13.4)")
    # chocks: 6 angles; in any one direction two of them bear, each on 2 x 1/4-20 screws into E-Z Lok 400-4 inserts
    v_ch = 0.7 * OMEGA * fp(Wl, **UPPER) / 4       # per screw, at the upper bound
    add("IPG laser on the bench", "earthquake, the six chocks (B4), at the upper bound",
        f"{v_ch:.0f} N a screw (two chocks, four screws)", "E-Z Lok 400-4 pull-out 700 lb in mahogany / 4 = 778 N",
        778.0 / v_ch, "lateral taken as a quarter of the published pull-out (est.)")

    # ---------------------------------------------------------------- the fiber mast (L12)
    mm_, h_m = 4.1, 1086.0                         # the push at 2 m over the floor: 1,086 mm over the top
    Fm = 250.0
    Mb = Fm * h_m                                  # N mm at the mast's foot
    w_screw = 2850 * 0.63 ** 2 * 0.19 * 1.0 * LB * 1.6     # #10 in maple, 1 in. of thread, C_D 1.6 (N)
    t_drawn = Mb / 50.0                            # the screw 20 mm out from the face, the pivot the far face: 50 mm
    add("fiber mast, as drawn (2 brackets, one #10 wood screw each)",
        "250 N push at 2 m (61010's cap; the mast is part of the bench's assembly)",
        f"screw {t_drawn:.0f} N", f"withdrawal {w_screw:.0f} N (NDS, C_D 1.6)", w_screw / t_drawn)
    t_plate = Mb / 110.0 / 2                       # the plate's 4 x M8: rows 110 mm apart in y (122 in x), two in tension
    washer = math.pi / 4 * (32.0 ** 2 - 8.4 ** 2) * 10.1       # fender washer on maple across the grain, Fc_perp 1,470 psi
    add("fiber mast on its base plate (B5)", "the same push", f"bolt {t_plate:.0f} N",
        f"washer bearing {washer:.0f} N (Fc_perp 10.1 MPa)", washer / t_plate)
    sig = Mb / 1832.0
    add("fiber mast on its base plate (B5)", "the same push: the mast's bending at its foot", f"{sig:.0f} MPa",
        "241 MPa (6105-T5 yield)", 241.0 / sig)
    fm = fp(mm_ * G, **UPPER)
    add("fiber mast, as drawn", "earthquake at the upper bound", f"screw {0.7 * OMEGA * fm * 800 / 50:.0f} N",
        f"{w_screw:.0f} N", w_screw / (0.7 * OMEGA * fm * 800 / 50))

    # ---------------------------------------------------------------- the cylinder stand (Justrite 35306, G10b)
    mc, ms_ = 2 * (62.0 + 16.0), 20.0             # two size-300 argon cylinders (tare + gas), the stand (est.)
    Wc = (mc + ms_) * G
    hc = (mc * 650.0 + ms_ * 900.0) / (mc + ms_)   # over the floor
    dc = (mc * 83.5 + ms_ * 133.5) / (mc + ms_)    # from the near edge (gv_parts: the cylinders 83.5 mm in)
    add("argon cylinder stand, loose", "10 deg tilt", f"CoM {hc:.0f} mm, {dc:.0f} mm in", "stays inside", tip_tilt(hc, dc))
    F, h, mo, ms = push(Wc, 1829.0, dc)
    add("argon cylinder stand, loose", f"push {F:.0f} N at its top (floor-standing: 7.4 b applies)",
        f"{F * h / 1000:.0f} N m against {Wc * dc / 1000:.0f} N m", "does not overbalance", mo)
    lev_c = 267.0 - 25.0                           # the tipping edge to the far anchors (holes 25 mm in, est.)
    t_push = max(F * h - Wc * dc, 0) / lev_c / 2
    add("argon cylinder stand, 4 x 3/8 in. Titen HD (B6)", f"the same push", f"{t_push:.0f} N an anchor",
        f"{575 * LB:.0f} N (static, 2-1/2 in.)", 575 * LB / t_push)
    fc = fp(Wc)
    t_c = anchors_uplift(Wc, hc, dc, lev_c, 2, fc)
    add("argon cylinder stand, 4 x 3/8 in. Titen HD (B6)", "earthquake, at grade", f"{t_c:.0f} N an anchor",
        f"{420 * LB:.0f} N (seismic, 2-1/2 in.)", 420 * LB / t_c)
    fcu = fp(Wc, **UPPER)
    t_cu = anchors_uplift(Wc, hc, dc, lev_c, 2, fcu)
    add("argon cylinder stand, 4 x 3/8 in. Titen HD (B6)", "earthquake, upper bound, 2-1/2 in. embedment",
        f"{t_cu:.0f} N an anchor", f"{420 * LB:.0f} N", 420 * LB / t_cu)
    add("argon cylinder stand, 4 x 3/8 in. Titen HD (B6)", "earthquake, upper bound, 3-1/4 in. embedment (specified)",
        f"{t_cu:.0f} N an anchor", f"{920 * LB:.0f} N", 920 * LB / t_cu, "THD37400H; drill the stand's 0.406 in. "
                                                                         "base holes out to 1/2 in.")
    add("argon cylinders", "BYU: each secured independently, double fastened", "as drawn: one strap each, stand loose",
        "two restraints each, stand bolted", 0.5, "BYU program p. 62; BYU storage sheet")
    add("argon cylinders", "BYU, fixed (B6)", "strap + a chain each, stand anchored", "two restraints each", 1.0)
    st = 1138 * LB
    add("argon cylinders, fixed (B6)", "a cylinder's strap at the upper bound",
        f"{0.7 * fp(78 * G, **UPPER):.0f} N", f"{st:.0f} N (Justrite's strap rating)", st / (0.7 * fp(78 * G, **UPPER)))

    # ---------------------------------------------------------------- the cabinet on its stand (C6, C6b, B9)
    Wk = 43.6 * G                                  # the cabinet and its uprights (#408's inventory, FT-1); the table and
    hk = 690.0                                     # the plates (about 4 kg, all low) are left out: they only steady it
    xk, xk_open = 513.0, 513.0 + 7.5 * 300.0 / 43.6
    yk, yk_open = 106.0, 106.0 - 7.5 * 300.0 / 43.6        # the door swings about its hinge on the -y side
    add("control cabinet stand, as drawn before #408 and #409 (6 mm plates, no fasteners)", "standing on its own",
        f"CoM x {xk:.0f}, plates end at x 467", "CoM over the plates", (467.0 - 377.0) / (xk - 377.0),
        "it tips forward under its own weight")
    # #408 x #409 (the merge): the uprights on B9 plates (heels back to x 310, bolts at x 322 and 372) and #408's table,
    # its two legs on the same plates turned end for end (heels forward to x 721.5, bolts at x 659.5 and 709.5). The
    # cabinet's center of mass now stands between the plates, so the stand no longer tips forward on its own: its weight
    # bears on the legs. The checks below take the twelve bolts as one group about each edge of the four plates' hull.
    import sys as _sys
    _sys.path.insert(0, str(HERE.parents[1] / "cad"))
    import ft_electrical as E  # noqa: PLC0415
    plates, bolts = [], []
    for yc in E.STAND["y"]:
        x0p, x1p = E.STAND_PLATE["x"]
        plates.append((x0p, x1p, yc - E.STAND_PLATE["w"] / 2, yc + E.STAND_PLATE["w"] / 2))
        bolts += [(bx, yc + dy) for bx, dy in E.STAND_PLATE["bolts"]]
    for lp in E.LEG_PLATE["legs"]:
        plates.append(lp["plate"])
        bolts += list(lp["bolts"])
    hull = _hull([(x, y) for x0p, x1p, y0p, y1p in plates for x in (x0p, x1p) for y in (y0p, y1p)])

    def worst(m_over, d_key):
        """The far bolt's tension (N) when a horizontal moment m_over(edge) tips the stand about each hull edge, against
        the weight's arm to that edge; returns (tension, edge, arm) of the worst edge."""
        out = (0.0, None, None)
        for e0, e1 in zip(hull, hull[1:] + hull[:1]):
            d_cm = _dist(d_key, e0, e1)
            m = m_over(d_cm)
            ls = [_dist(b_, e0, e1) for b_ in bolts]
            t = max(m, 0.0) * max(ls) / sum(v * v for v in ls)
            if out[1] is None or t > out[0]:
                out = (t, (e0, e1), d_cm)
        return out

    d_cl = min(_dist((xk, yk), e0, e1) for e0, e1 in zip(hull, hull[1:] + hull[:1]))
    d_op = min(_dist((xk_open, yk_open), e0, e1) for e0, e1 in zip(hull, hull[1:] + hull[:1]))
    add("control cabinet on its stand and table (#408 x #409: B9 plates under the uprights and the legs)",
        "standing on its own, before bolting: 10 deg tilt, door open",
        f"CoM ({xk_open:.0f}, {yk_open:.0f}), {d_op:.0f} mm in from the plates' hull ({d_cl:.0f} with the door shut)",
        "stays inside", tip_tilt(hk, d_op), "the legs' plates carry its weight forward of the uprights")
    F, h, mo, ms = push(Wk, hk + 333.0, d_op)
    add("control cabinet on its stand and table (#408 x #409: B9 plates under the uprights and the legs)",
        f"push {F:.0f} N at its top, door open, not bolted", f"{F * h / 1000:.0f} N m against "
        f"{Wk * d_op / 1000:.0f} N m", "does not overbalance", mo, "so the plates are bolted down (B9)",
        verdict=None if mo >= 1.0 else "bolts needed")
    t_p, edge, _ = worst(lambda d: F * h - Wk * d, (xk_open, yk_open))
    add("control cabinet on its stand and table (#408 x #409: B9 plates under the uprights and the legs)",
        f"push {F:.0f} N at its top, door open, bolted (12 x M8)", f"{t_p:.0f} N the far bolt",
        "M8 8.8 through the top: 22 kN proof; washer 7.4 kN", 7400.0 / max(t_p, 1.0))
    # each post's foot joint (B9's gusseted 30-4336 with two M6 in the post's slot, slip 2.5 kN each: an M6 8.8 at
    # about 10 N m clamps about 8 kN, mu 0.3; est.; over the post's 30 mm, the M8 flat head in its end bore (8 kN, est.)
    # over 15 mm, and a 30-4302 on each side face (one M6 each) over 15 mm; the left leg has one side bracket)
    m_joint = 2 * 2500.0 * 30.0 + 8000.0 * 15.0 + 2 * 2500.0 * 15.0
    m_joint_ll = 2 * 2500.0 * 30.0 + 8000.0 * 15.0 + 1 * 2500.0 * 15.0
    for tag, kw in (("at grade (Hf 1)", {}), ("upper bound (Hf 3.5, Rmu 1.3)", UPPER)):
        fk = fp(Wk, car=1.4, rpo=2.0, **kw)
        t_e, edge, d_e = worst(lambda d: 0.7 * OMEGA * fk * hk - (0.6 - 0.14 * SDS) * Wk * d, (xk_open, yk_open))
        add("control cabinet on its stand and table (#408 x #409: B9 plates under the uprights and the legs)",
            f"earthquake, {tag}, door open: the far bolt", f"{t_e:.0f} N", "7.4 kN (washer on maple)",
            7400.0 / max(t_e, 1.0))
        m_e = 0.7 * OMEGA * fk * hk                # the whole overturning moment, no credit for the weight
        add("control cabinet on its stand and table (#408 x #409: B9 plates under the uprights and the legs)",
            f"earthquake, {tag}: each post's foot joint, the four sharing the overturning moment as cantilevers (the "
            "table's frame carries most of it as axial load, so this is an upper bound)",
            f"{m_e / 4 / 1000:.0f} N m", f"{m_joint_ll / 1000:.0f} N m (the left leg's joint, one side bracket; "
            "slip of the brackets' T-nuts, est.)", m_joint_ll / (m_e / 4))
    stand = dict(cabinet_x=xk, cabinet_x_open=xk_open, cabinet_y_open=yk_open, plates=plates, bolts=bolts,
                 hull=hull)
    return R, dict(assembly=assembly, items={k: dict(kg=v[0], com=v[1]) for k, v in items.items()}, stand=stand)


def markdown(R):
    lines = ["| Item | Check | Value | Limit | Margin | Verdict |", "|---|---|---|---|---:|---|"]
    for r in R:
        note = f" ({r['note']})" if r["note"] else ""
        lines.append(f"| {r['item']} | {r['check']} | {r['value']} | {r['limit']}{note} | {r['margin']:.2f} | "
                     f"**{r['verdict']}** |")
    return "\n".join(lines)


def main():
    R, extra = rows()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "stability.json").write_text(json.dumps(dict(rows=R, extra=extra, inputs=dict(SDS=SDS, Ip=IP, Omega0p=OMEGA,
                                                                                         mu=MU, upper=UPPER),
                                                        sources=SOURCES), indent=1))
    print(markdown(R))
    a = extra["assembly"]
    print(f"\nassembly: {a['M']:.0f} kg, CoM ({a['com'][0]:.0f}, {a['com'][1]:.0f}) at {a['com'][2]:.0f} mm over the floor; "
          f"Fp {a['Fp']:.0f} N, upper {a['Fp_upper']:.0f} N")


if __name__ == "__main__":
    main()
