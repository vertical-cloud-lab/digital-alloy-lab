"""Where to bolt the UR10e down in CB 154: candidate bases compared on the cup cycle and the atomizer's other steps.

    python robot/fixed_base_r.py      # robot/out/fixed_base.{json,md}, robot/out/img/fixed_base_plan.png

In CB 154 the arm is fixed in place: no MiR250, nothing drives away (sgbaird, PR 647, 2026-12-24). This compares
floor pedestals in front of the cone, to its front left and front right, to its left and right, a wall mount and an
overhead (inverted) mount. For each it solves the cup cycle of the fixed cell (params_r.LID_STATION, POT_STAND),
with ur_reach_r's kinematics, link capsules and gravity torques, and reports:

- whether every pose solves, the reach used, the most static torque on each joint against UR's ratings;
- the closest link to the machine, the lid station, the pot stand and its own pedestal;
- whether the arm can reach the atomizer's other steps (furnace lid knob, latch lever, chamber door handle,
  touchscreen), each as a tool pose with a set approach, rolled about it until one solves;
- what its pedestal or mount, and the arm parked over it, stand in: the operator's place at the cup, the door's
  swing, the touchscreen, the tower, the way out;
- the loads on the floor or structure: static wrench at the base along the cycle, and UR's rule for the mounting
  surface (10 x the base joint's rated torque, 5 x the arm's weight).

Every position near the machine is params_r.ROOM and MACHINE: since 2026-12-31 byu-vcl's refined model at
repowder_ref.py's pin, where each dimension is marked measured, video, vendor or assumed (out/refined_compare.md).
out/fixed_base.md is still the Dec 24 study on the old estimates (params_r.ROOM_DEC24, MACHINE_DEC24); the new base
study waits on the free floor beside the atomizer (F1, measuring_sheet_visit2.pdf).
"""

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
import params_r as R  # noqa: E402
import repowder_ref as RW  # noqa: E402
import ur_reach_r as U  # noqa: E402

OUT = HERE / "out"
G = 9.81
ARM_KG = 33.3          # UR10e with its cable (UR data sheet, Dec 2026); the links in U.LINK_M are 29.1 kg of it
BASE_HOUSING_KG = ARM_KG - sum(U.LINK_M)


# --------------------------------------------------------------------------------------------- frames
def Rx(t):
    c, s = math.cos(t), math.sin(t)
    return np.array([[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1.0]])


def Ry(t):
    c, s = math.cos(t), math.sin(t)
    return np.array([[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1.0]])


def base_T(cand):
    """The base frame (m) of a candidate: floor (z up), wall (z along the wall's normal) or ceiling (z down)."""
    x, y, z = (np.array(cand["base"]) / 1000.0)
    T = U.Tr(x, y, z)
    if cand["mount"] == "ceiling":
        T = T @ Rx(math.pi)
    elif cand["mount"] == "wall":
        n = np.array(cand["wall_normal"], float)               # the wall's normal, into the room
        z_ = n / np.linalg.norm(n)
        x_ = np.array([0, 0, 1.0])                              # base x up the wall
        y_ = np.cross(z_, x_)
        T[:3, :3] = np.column_stack([x_, y_, z_])
    return T


# ---------------------------------------------------------------------------------------------- the path
def _lerp(a, b, t):
    return [x + (y - x) * t for x, y in zip(a, b)]


def _ang(a):
    return (a + 180.0) % 360.0 - 180.0


def arc(base_xy, p0, p1, psi0, psi1, m):
    """m points (pot position, psi) from p0 to p1 on an arc round the base's axis: radius, angle about the base and
    height go linearly, so the tool never swings in toward the base."""
    bx, by = base_xy
    r0, r1 = math.hypot(p0[0] - bx, p0[1] - by), math.hypot(p1[0] - bx, p1[1] - by)
    a0, a1 = math.atan2(p0[1] - by, p0[0] - bx), math.atan2(p1[1] - by, p1[0] - bx)
    da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
    out = []
    for t in np.linspace(0, 1, m)[1:]:
        r, a = r0 + (r1 - r0) * t, a0 + da * t
        out.append(((bx + r * math.cos(a), by + r * math.sin(a), p0[2] + (p1[2] - p0[2]) * t),
                    psi0 + _ang(psi1 - psi0) * t))
    return out


def radial_psi(base_xy, p, yaw):
    """The pot's turn (deg) that points the tool straight out from the base's axis at p."""
    a = math.degrees(math.atan2(p[1] - base_xy[1], p[0] - base_xy[0]))
    return _ang(a - 90.0 - yaw)


def cup_path(cand, n=6, short=False):
    """The fixed cell's cup cycle as ur_reach_r frames (machine frame, mm), for a candidate's base and pot stand.

    Remove: tool in, up, close; unlock; drop; slide out under the raised lid station (short=True: slide only 125 mm,
    rise 115 mm in front of the cone, then go forward, for when only ~160 mm is clear); rise into the lid; lock it;
    slide the lidded pot out of the station toward the arm; carry it on an arc round the base to the stand's 'full'
    nest; set it in; let go. Refit: take the clean pot from the 'clean' nest, carry it to the lane in front of the
    station, lower it to the slide height, slide it in under the station to the cone, rise and lock; let go
    (short=True: come in under the station at the short path's height, then down in front of the cone and slide in
    125 mm)."""
    import cad_r as C
    f, c = R.FINGERTIP, R.COL
    tw = c["twist_deg"]
    ls = R.LID_STATION
    yl, zl = ls["y"], ls["z"]
    bxy = cand["base"][:2]
    frames = []
    phase = ["remove"]

    def add(seg, pot, psi, twist, yaw, dyl, dzt, gap, lidded, carrying=True):
        frames.append(dict(seg=seg, phase=phase[0], pot=[float(v) for v in pot], psi=float(psi), twist=float(twist),
                           tool=dict(yaw=float(yaw), dyl=float(dyl), dzt=float(dzt), gap=float(gap)),
                           lid="on" if lidded else "station", carrying=carrying))

    def grab(pot, psi, twist, lidded, reverse=False):
        seq = []
        for t in np.linspace(0, 1, n):
            seq.append(("tool in" if not reverse else "tool out", pot, psi, twist, twist - 22.5, R.TOOL_IN * (1 - t),
                        -f["engage_dz"], f["open_gap"], lidded, False))
        for t in np.linspace(0, 1, 3)[1:]:
            seq.append(("tool up" if not reverse else "let go", pot, psi, twist, twist - 22.5, 0,
                        -f["engage_dz"] * (1 - t), f["open_gap"], lidded, False))
        for t in np.linspace(0, 1, 3)[1:]:
            seq.append(("close" if not reverse else "let go", pot, psi, twist, twist - 22.5, 0, 0,
                        f["open_gap"] + (f["closed_gap"] - f["open_gap"]) * t, lidded, False))
        for s_ in (seq[::-1] if reverse else seq):
            add(*s_)

    def line(seg, p0, p1, m, psi, twist, lidded):
        for t in np.linspace(0, 1, m)[1:]:
            add(seg, _lerp(p0, p1, t), psi, twist, twist - 22.5, 0, 0, f["closed_gap"], lidded)

    z0 = C.pot_dz(0.0)
    # ---- remove
    grab((0, 0, 0), 0, tw, False)
    for phi in np.linspace(tw, 0, 2 * n + 1)[1:]:
        add("unlock", (0, 0, C.pot_dz(float(phi))), 0, phi, phi - 22.5, 0, 0, f["closed_gap"], False)
    line("drop", (0, 0, z0), (0, 0, -R.DROP), n, 0, 0, False)
    if not short:
        line("slide out", (0, 0, -R.DROP), (0, yl, -R.DROP), n, 0, 0, False)
        line("rise to the lid", (0, yl, -R.DROP), (0, yl, zl - R.DROP), 2 * n, 0, 0, False)
    else:
        ys, zr = ls["short_slide"], -R.DROP + ls["short_rise"]
        line("slide out", (0, 0, -R.DROP), (0, ys, -R.DROP), n, 0, 0, False)
        line("rise in front of the cone", (0, ys, -R.DROP), (0, ys, zr), n, 0, 0, False)
        line("forward under the lid", (0, ys, zr), (0, yl, zr), n, 0, 0, False)
        line("rise to the lid", (0, yl, zr), (0, yl, zl - R.DROP), n, 0, 0, False)
    line("up into lid", (0, yl, zl - R.DROP), (0, yl, zl + z0), n, 0, 0, False)
    for phi in np.linspace(0, tw, 2 * n + 1)[1:]:
        add("lock lid", (0, yl, zl + C.pot_dz(float(phi))), 0, phi, phi - 22.5, 0, 0, f["closed_gap"], True)
    ye = yl - ls["exit"]
    line("lidded out", (0, yl, zl + ls["lift"]), (0, ye, zl + ls["lift"]), n, 0, tw, True)
    # carry on an arc round the base to above the full nest, turning the pot so the tool points straight out from
    # the base there; then down into the nest
    sf = np.array(cand["stand_full"], float)
    zc = cand["z_carry"]
    psi_f = radial_psi(bxy, sf, tw - 22.5)
    p_up = (0.0, ye, zc)
    line("carry to stand", (0, ye, zl + ls["lift"]), p_up, n, 0, tw, True)
    for pos, psi in arc(bxy, p_up, (sf[0], sf[1], zc), 0.0, psi_f, 4 * n):
        add("carry to stand", pos, psi, tw, tw - 22.5, 0, 0, f["closed_gap"], True)
    line("into the nest", (sf[0], sf[1], zc), tuple(sf), n, psi_f, tw, True)
    grab(tuple(sf), psi_f, tw, True, reverse=True)
    # ---- refit: the clean pot (collar at home, 0 deg) from the clean nest to the cone
    phase[0] = "refit"
    sc = np.array(cand["stand_clean"], float)
    psi_c = radial_psi(bxy, sc, -22.5)
    grab(tuple(sc), psi_c, 0.0, False)
    y_in = yl - ls["approach"]
    line("carry to the cone", tuple(sc), (sc[0], sc[1], zc), n, psi_c, 0.0, False)
    for pos, psi in arc(bxy, (sc[0], sc[1], zc), (0.0, y_in, zc), psi_c, 0.0, 4 * n):
        add("carry to the cone", pos, psi, 0.0, -22.5, 0, 0, f["closed_gap"], False)
    if not short:
        line("down to the lane", (0, y_in, zc), (0, y_in, -R.DROP), 2 * n, 0, 0.0, False)
        line("slide in", (0, y_in, -R.DROP), (0, 0, -R.DROP), 2 * n, 0, 0.0, False)
    else:                       # over the low obstacle: in under the station high, down in front of the cone
        ys, zr = ls["short_slide"], -R.DROP + ls["short_rise"]
        line("down to the lane", (0, y_in, zc), (0, y_in, zr), 2 * n, 0, 0.0, False)
        line("in under the station", (0, y_in, zr), (0, ys, zr), 2 * n, 0, 0.0, False)
        line("down in front of the cone", (0, ys, zr), (0, ys, -R.DROP), n, 0, 0.0, False)
        line("slide in", (0, ys, -R.DROP), (0, 0, -R.DROP), n, 0, 0.0, False)
    line("rise", (0, 0, -R.DROP), (0, 0, z0), n, 0, 0.0, False)
    for phi in np.linspace(0, tw, 2 * n + 1)[1:]:
        add("lock", (0, 0, C.pot_dz(float(phi))), 0, phi, phi - 22.5, 0, 0, f["closed_gap"], False)
    grab((0, 0, 0), 0, tw, False, reverse=True)
    return frames


# ----------------------------------------------------------------------------------------- the solver
def pot_capsule(fr):
    """The carried pot as a segment and radius (m): up to the collar, or to the check valve's top when lidded."""
    pT = U.pot_T(fr)
    top = R.LID_TOP_Z if fr.get("lid") == "on" else -0.030 * 1000.0
    r = (R.LID["flange_d"] if fr.get("lid") == "on" else R.COL["wall_od"]) / 2000.0
    a = (pT @ np.array([0, 0, R.POT["z_bot"] / 1000.0, 1]))[:3]
    b = (pT @ np.array([0, 0, top / 1000.0, 1]))[:3]
    return a, b, r


def seg_seg_dist(p0, p1, q0, q1, n=12):
    ps = p0[None, :] + (p1 - p0)[None, :] * np.linspace(0, 1, n)[:, None]
    qs = q0[None, :] + (q1 - q0)[None, :] * np.linspace(0, 1, n)[:, None]
    return float(np.min(np.linalg.norm(ps[:, None, :] - qs[None, :, :], axis=2)))


def clearance(q, fr, bx, own):
    """Each link's smallest gap (m) to the boxes, and to the pot it carries; 'own' names the boxes a link may touch
    (the base on its pedestal)."""
    segs, _ = U.link_segments(q)
    pa, pb, pr = pot_capsule(fr)
    out = {}
    for ln, (a, b, r) in segs.items():
        best = (1e9, "")
        for bn, (lo, hi) in bx.items():
            if (ln, bn) in own:
                continue
            d = U.seg_box_dist(a, b, lo, hi) - r
            if d < best[0]:
                best = (d, bn)
        if ln not in ("wrist 3",) and fr.get("carrying", True):
            d = seg_seg_dist(a, b, pa, pb) - r - pr
            if d < best[0]:
                best = (d, "the pot it carries")
        out[ln] = best
    return out


def payload(fr, hc):
    """Payload (kg) and its CoG in the flange frame (m) for a frame: the pot (with a 1.6 kg charge, and its lid when
    lidded) on the tool, or the tool alone."""
    pay = hc["payload"]["cases"]["1.6 kg (a heavy charge)"]
    m_tool = pay["total_kg"] - pay["pot_on_2F85_kg"] + hc["mass_kg"]["fingertips_pair"]
    cog = (0.0, pay["cog_from_flange_mm"]["below_axis"] / 1000.0, pay["cog_from_flange_mm"]["along_tool"] / 1000.0)
    if not fr.get("carrying", True):
        return m_tool, (0.0, 0.0, 0.11)
    m = pay["total_kg"] + (hc["mass_kg"]["lid"] if fr.get("lid") == "on" else 0.0)
    return m, cog


def base_wrench(q, m_pay, cog_f):
    """Static force and moment the arm puts on its mount (N, N m), in the base frame: links, base housing, payload."""
    Ts = U.fk(q)
    o = [T[:3, 3] for T in Ts]
    z = [T[:3, 2] for T in Ts]
    cogs = [o[1] + 0.03 * z[1], o[1] + U.OFF_UA * z[1] + 0.38 * (o[2] - o[1]),
            o[2] + U.OFF_FA * z[2] + 0.58 * (o[3] - o[2]), o[3] + 0.10 * z[3], o[4] + 0.06 * z[4], o[5] + 0.09 * z[5]]
    masses = list(U.LINK_M)
    cogs.append((Ts[6] @ np.array([cog_f[0], cog_f[1], cog_f[2], 1.0]))[:3])
    masses.append(m_pay)
    cogs.append(o[0] + 0.05 * z[0])
    masses.append(BASE_HOUSING_KG)
    F = np.zeros(3)
    M = np.zeros(3)
    for c_, m in zip(cogs, masses):
        f = np.array([0, 0, -m * G])
        F += f
        M += np.cross(c_ - o[0], f)
    Rb = Ts[0][:3, :3]
    Fb, Mb = Rb.T @ F, Rb.T @ M                         # in the base frame: z along the base's axis
    return dict(Fz=float(Fb[2]), Fxy=float(np.hypot(Fb[0], Fb[1])), Mz=float(Mb[2]), Mxy=float(np.hypot(Mb[0], Mb[1])))


def solve(cand, frames, bx, own, n_seeds=80):
    """IK along the frames from the best of several start branches (most clearance over the whole path)."""
    U.BASE_T = base_T(cand)
    rng = np.random.default_rng(3)
    seeds = [np.radians(s) for s in ([90, -60, 110, -50, -90, 0], [-90, -120, -110, 230, -90, 0],
                                     [90, -80, 120, 50, 90, 0], [-90, -100, -110, 30, 90, 0],
                                     [0, -90, 90, -90, -90, 0], [180, -90, 90, -90, -90, 0])]
    seeds += [rng.uniform(-math.pi, math.pi, 6) for _ in range(n_seeds)]
    T0 = U.flange_target(frames[0])
    starts = []
    for s in seeds:
        q, ep, eo = U.ik(T0, s)
        if ep < 1e-4 and eo < 1e-4:
            cl = min(v[0] for v in clearance(q, frames[0], bx, own).values())
            if all(np.linalg.norm(q - s2) > 0.2 for s2, _ in starts):
                starts.append((q, cl))
    starts.sort(key=lambda t: -t[1])
    best = None
    for q0, _ in starts[:6]:
        q = q0
        sol, ok, worst = [], True, 1e9
        for fr in frames:
            q, ep, eo = U.ik(U.flange_target(fr), q, reg=0.02)
            if ep > 1e-3 or eo > 1e-3:
                ok = False
            cl = min(v[0] for v in clearance(q, fr, bx, own).values())
            worst = min(worst, cl)
            sol.append((q.copy(), ep, eo))
        steps = [float(np.max(np.abs(np.degrees(sol[i][0] - sol[i - 1][0])))) for i in range(1, len(sol))]
        score = (ok, max(steps) < 40.0, worst)
        if best is None or score > best[0]:
            best = (score, sol, steps)
    return best


# ------------------------------------------------------------------------------------------ the cell
# The concrete under the arm: the refined model's floor (the cone's face measured 246 up, so z -244 in this frame).
# The cup's design keeps params.Z_FLOOR (-238, Gage's 240); its pot only rides higher off the floor here.
ZF = RW.z_floor_cad()


def stand_nests(cand):
    """The pot stand's two nests (pot-frame origins, mm) and the pot's turn there (deg) so the tool points along the
    line from the base out to the stand."""
    bx, by, bz = cand["base"]
    a = math.radians(cand["stand_deg"])
    d = cand.get("stand_r", 750.0)
    cx, cy = bx + d * math.cos(a), by + d * math.sin(a)
    t = np.array([-math.sin(a), math.cos(a)]) * R.POT_STAND["pitch"] / 2
    zn = cand["nest_z"] - R.POT["z_bot"]                  # the pot's frame origin when it stands in a nest
    full = (cx + t[0], cy + t[1], zn)
    clean = (cx - t[0], cy - t[1], zn)
    ang = math.degrees(a)
    tw = R.COL["twist_deg"]
    return dict(full=full, clean=clean, psi_full=_ang(ang - 90.0 - (tw - 22.5)), psi_clean=_ang(ang - 90.0 + 22.5),
                center=(cx, cy))


def cell_boxes(cand, lid_in_station=False, obstacle=False):
    """Obstacles (m) for a candidate: the machine near the cone (ur_reach_r's, without the cart and its fork), the
    rest of the atomizer (params_r.ROOM, estimates), the lid station, the pot stand and the candidate's own mount;
    with obstacle=True, also the 160 mm case's low obstacle in front of the cone (cad_r.obstacle())."""
    m = R.MACHINE
    rm = R.ROOM
    b = {
        "floor": ((-4000, -4000, ZF - 1), (4000, 4000, ZF)),
        "chamber (estimated)": rm["chamber"],
        "cone's toggle latch L": rm["cone_latches"][0],
        "cone's toggle latch R": rm["cone_latches"][1],
        "blue cabinet": rm["cabinet"],
        "cone, adapter and KF clamp": ((-60, -60, -60), (60, 60, 182)),
        "water couplings": ((m["couplings"]["r_in"], -m["couplings"]["y_half"], m["couplings"]["z_bot"]),
                            (m["couplings"]["r_in"] + m["couplings"]["x_extent"], m["couplings"]["y_half"],
                             m["couplings"]["z_top"])),
        "door and stack": rm["stack"],
        "heat exchanger (schematic)": rm["heat_exchanger"],
        "vacuum pump (schematic)": rm["vacuum_pump"],
    }
    fu = rm["furnace"]
    b["furnace and lid"] = ((fu["c"][0] - fu["r"], fu["c"][1] - fu["r"], fu["z"][0]),
                            (fu["c"][0] + fu["r"], fu["c"][1] + fu["r"], fu["lid_top"]))
    h = rm["hmi"]
    hx, hy, hz = h["c"]
    hw = h["w"] / 2 * math.cos(math.radians(h["turn_deg"]))
    b["touchscreen"] = ((hx - hw, hy - 30, hz - h["h"] / 2), (hx + hw, hy + 30, hz + h["h"] / 2))
    for x in m["rails_x"]:
        b[f"base rail x={x:.0f}"] = ((x - 20, m["rails_y0"], m["rails_z"][0]), (x + 20, 665, m["rails_z"][1]))
    # the lid station: fork plates (the lid hangs in them), the lid and its valve, the post left of the lane, its foot
    ls, yl, zl = R.LID_STATION, R.LID_STATION["y"], R.LID_STATION["z"]
    zt = zl + R.AD["z_floor"] + R.LID["top_t"]
    px = ls["post_x"]
    b["lid station fork"] = ((min(-90, px - ls["post"][0] / 2), yl - 85, zt - R.LID["flange_t"] - R.FORK["plate_t"]),
                             (90, yl + 85, zt + R.FORK["top_gap"] + R.FORK["plate_t"]))
    if lid_in_station:
        b["lid in the station, with its valve"] = ((-62.5, yl - 62.5, zl + R.AD["z_bottom"]),
                                                   (62.5, yl + 62.5, zl + R.LID_TOP_Z))
    b["lid station post"] = ((px - ls["post"][0] / 2, yl - ls["post"][1] / 2, ZF),
                             (px + ls["post"][0] / 2, yl + ls["post"][1] / 2, zt - R.LID["flange_t"] - R.FORK["plate_t"]))
    b["lid station foot"] = ((px - ls["foot"][0] / 2, yl - ls["foot"][1] / 2, ZF),
                             (px + ls["foot"][0] / 2, yl + ls["foot"][1] / 2, ZF + ls["foot"][2]))
    if obstacle:
        oy, oh = ls["short_obstacle"]
        b["low obstacle (160 mm case)"] = ((-300, -700, ZF), (300, oy, ZF + oh))
    # the pot stand: a plate under the two nests on a bracket (as a box under the plate)
    st = stand_nests(cand)
    cx, cy = st["center"]
    pz = cand["nest_z"]
    b["pot stand"] = ((cx - 210, cy - 210, pz - 40), (cx + 210, cy + 210, pz))
    # the mount
    bx_, by_, bz_ = cand["base"]
    if cand["mount"] == "floor":
        b["pedestal"] = ((bx_ - 110, by_ - 110, ZF), (bx_ + 110, by_ + 110, bz_))
        b["pedestal foot"] = ((bx_ - 225, by_ - 225, ZF), (bx_ + 225, by_ + 225, ZF + 25))
    elif cand["mount"] == "wall":
        n = np.array(cand["wall_normal"], float)
        w = np.array([bx_, by_, bz_]) - 20 * n
        b["wall"] = (tuple(w - 2000 * (1 - np.abs(n)) - 5 * np.abs(n)), tuple(w + 2000 * (1 - np.abs(n)) + 5 * np.abs(n)))
    elif cand["mount"] == "ceiling":
        b["overhead beam"] = ((bx_ - 1500, by_ - 110, bz_), (bx_ + 1500, by_ + 110, bz_ + 200))
    out = {k: (np.array(lo, float) / 1000.0, np.array(hi, float) / 1000.0) for k, (lo, hi) in b.items()}
    own = {("base", "pedestal"), ("base", "pedestal foot"), ("base", "wall"), ("base", "overhead beam"),
           ("shoulder", "pedestal"), ("shoulder", "wall"), ("shoulder", "overhead beam")}
    return out, own


CANDIDATES = [
    dict(key="front", name="Floor pedestal in front of the cone (where the cart's base was)", mount="floor",
         xy=(0.0, -900.0), stand_deg=0.0),
    dict(key="front_left", name="Floor pedestal to the front left", mount="floor", xy=(-650.0, -900.0),
         stand_deg=180.0),
    dict(key="front_right", name="Floor pedestal to the front right", mount="floor", xy=(650.0, -900.0),
         stand_deg=0.0),
    dict(key="far_front", name="Floor pedestal further out in front", mount="floor", xy=(0.0, -1250.0),
         stand_deg=0.0),
    dict(key="far_front_right", name="Floor pedestal further out, right of center", mount="floor",
         xy=(350.0, -1200.0), stand_deg=0.0),
    dict(key="front_left_out", name="Floor pedestal to the front left, further out", mount="floor",
         xy=(-450.0, -1050.0), stand_deg=180.0),
    dict(key="front_right_out", name="Floor pedestal to the front right, further out", mount="floor",
         xy=(450.0, -1050.0), stand_deg=0.0),
    dict(key="left", name="Floor pedestal on the left, past the door", mount="floor", xy=(-1150.0, -350.0),
         stand_deg=225.0),
    dict(key="right", name="Floor pedestal on the right, past the touchscreen", mount="floor", xy=(950.0, -300.0),
         stand_deg=-45.0),
    dict(key="wall_right", name="Wall or column mount on the right, the arm horizontal", mount="wall",
         xy=(1150.0, -300.0), wall_normal=(-1.0, 0.0, 0.0), stand_deg=-120.0, stand_r=520.0),
    dict(key="overhead", name="Overhead, hanging from a frame over the front", mount="ceiling", xy=(0.0, -650.0),
         stand_deg=0.0, stand_r=700.0),
]
HEIGHTS = dict(floor=(400.0, 600.0, 800.0), wall=(700.0, 900.0, 1100.0), ceiling=(1700.0, 1900.0, 2100.0))


def make(c, h):
    """A candidate at one mounting height (mm above the floor): its base, nests' height and carry height."""
    c = dict(c)
    x, y = c["xy"]
    c["h"] = h
    c["base"] = (x, y, ZF + h)
    if c["mount"] == "floor":
        c["nest_z"] = ZF + h - 150.0                # a shelf on the pedestal, 150 under its top
    elif c["mount"] == "wall":
        c["nest_z"] = ZF + 700.0                    # a wall shelf at bench height
    else:
        c["nest_z"] = ZF + 700.0                    # a bench under the frame
    c["z_carry"] = max(R.LID_STATION["z"] + 80.0, c["nest_z"] - R.POT["z_bot"] + 80.0)
    st = stand_nests(c)
    c["stand_full"], c["stand_clean"] = st["full"], st["clean"]
    c["psi_stand"] = st["psi_full"]
    c["psi_clean"] = st["psi_clean"]
    return c


# ------------------------------------------------------------------------------------ the other steps
TOOL_L = 0.20      # flange to the point the tool works at (2F-85 fingertip center, or a stylus tip), m


def task_targets():
    """The atomizer's other steps an arm would do (byu-vcl PR 353's atomizer_automation.md), as points (mm) with the
    directions a tool can come in along. Positions are params_r.ROOM's estimates."""
    rm = R.ROOM
    out = []
    k = np.array(rm["lid_knob"])
    hx, hz = rm["lid_hinge"]["x"], rm["lid_hinge"]["z"]
    for deg in (0.0, 50.0, rm["lid_hinge"]["open_deg"]):
        a = math.radians(deg)
        rx, rz = k[0] - hx, k[2] - hz
        p = (hx + rx * math.cos(a) - rz * math.sin(a), k[1], hz + rx * math.sin(a) + rz * math.cos(a))
        name = "furnace lid: knob, closed" if deg == 0 else f"furnace lid: knob, lid {deg:.0f}° open"
        out.append(dict(task="lid", name=name, p=p, dirs=[(0, 1, 0), (0, 0, -1), (0.7071, 0.7071, 0)]))
    out.append(dict(task="latch", name="latch lever, on the furnace's right face", p=rm["latch"]["grip"],
                    dirs=[(-1, 0, 0), (-0.7071, 0.7071, 0)]))
    for i, kn in enumerate(rm["door_knobs"]):
        out.append(dict(task="door", name=f"door: swing bolt's knob {i + 1}", p=kn, dirs=[(0, 1, 0), (1, 0, 0)]))
    d = rm["door"]
    hxd, hyd = d["hinge"]
    for deg in (45.0, 90.0):
        a = math.radians(deg)
        rx, ry = -403.0 - hxd, -118.0 - hyd                 # the door's front edge, about its back hinge
        p = (hxd + rx * math.cos(a) + ry * math.sin(a), hyd - rx * math.sin(a) + ry * math.cos(a), 707.0)
        out.append(dict(task="door", name=f"door: front edge, {deg:.0f}° open", p=p,
                        dirs=[(0, 1, 0), (1, 0, 0), (0.7071, 0.7071, 0)]))
    h = rm["hmi"]
    t = math.radians(h["turn_deg"])
    nrm = np.array([math.sin(t), -math.cos(t), 0.0])        # the screen faces front, turned toward -x
    u = np.array([math.cos(t), math.sin(t), 0.0])
    c = np.array(h["c"])
    for name, du, dz in (("center", 0, 0), ("left edge", -0.42, 0), ("right edge", 0.42, 0), ("top", 0, 0.4),
                         ("bottom", 0, -0.4)):
        p = c + du * h["w"] * u + np.array([0, 0, dz * h["h"]])
        out.append(dict(task="touchscreen", name=f"touchscreen: {name}", p=tuple(p), dirs=[tuple(-nrm)]))
    return out


def flange_pose(p_mm, a, roll):
    """Flange target (m) with its z-axis along the approach a, TOOL_L behind the point p, rolled about a."""
    a = np.asarray(a, float) / np.linalg.norm(a)
    ref = np.array([0, 0, 1.0]) if abs(a[2]) < 0.9 else np.array([1.0, 0, 0])
    x = np.cross(ref, a)
    x /= np.linalg.norm(x)
    y = np.cross(a, x)
    c, s = math.cos(roll), math.sin(roll)
    x, y = c * x + s * y, -s * x + c * y
    T = np.eye(4)
    T[:3, :3] = np.column_stack([x, y, a])
    T[:3, 3] = np.asarray(p_mm, float) / 1000.0 - a * TOOL_L
    return T


def reach_task(cand, tgt, bx, own, rng):
    """Best solution for one target: (solved, clearance m, to what, shoulder-to-wrist m)."""
    U.BASE_T = base_T(cand)
    p = np.asarray(tgt["p"]) / 1000.0
    near = {k for k, (lo, hi) in bx.items() if np.all(p > lo - 0.04) and np.all(p < hi + 0.04)}
    best = None
    for a in tgt["dirs"]:
        for roll in np.radians(np.arange(0, 360, 45)):
            T = flange_pose(tgt["p"], a, roll)
            for s in [np.radians([0, -90, 90, -90, -90, 0]), np.radians([0, -60, 120, -150, -90, 0])] + \
                    [rng.uniform(-math.pi, math.pi, 6) for _ in range(6)]:
                q, ep, eo = U.ik(T, s)
                if ep > 1e-3 or eo > 1e-3:
                    continue
                segs, Ts = U.link_segments(q)
                cl, to = 1e9, ""
                for ln, (s0, s1, r) in segs.items():
                    for bn, (lo, hi) in bx.items():
                        if (ln, bn) in own or (bn in near and ln in ("wrist 2", "wrist 3")):
                            continue
                        d = U.seg_box_dist(s0, s1, lo, hi) - r
                        if d < cl:
                            cl, to = d, f"{ln} to {bn}"
                reach = float(np.linalg.norm(Ts[3][:3, 3] - Ts[1][:3, 3]))
                if best is None or cl > best[1]:
                    best = (True, cl, to, reach)
                if cl > 0.03:
                    break
            if best and best[1] > 0.03:
                break
        if best and best[1] > 0.03:
            break
    return best or (False, None, "", None)


# ---------------------------------------------------------------------------- what it stands in, and loads
def footprints(cand):
    """Plan rectangles (x0, y0, x1, y1, mm) of what the candidate puts on the floor or at head height."""
    x, y, z = cand["base"]
    st = stand_nests(cand)
    cx, cy = st["center"]
    out = []
    if cand["mount"] == "floor":
        out.append(("pedestal and the arm parked over it", (x - 300, y - 300, x + 300, y + 300)))
        out.append(("pot stand", (cx - 210, cy - 210, cx + 210, cy + 210)))
    elif cand["mount"] == "wall":
        out.append(("the arm parked against the wall, 0.4-1.6 m up", (x - 450, y - 300, x, y + 300)))
        out.append(("pot stand (a wall shelf)", (cx - 210, cy - 210, cx + 210, cy + 210)))
    else:
        out.append(("the arm parked under its frame, down to head height", (x - 300, y - 300, x + 300, y + 300)))
        out.append(("the frame's two posts", (x - 1550, y - 100, x - 1350, y + 100)))
        out.append(("", (x + 1350, y - 100, x + 1550, y + 100)))
        out.append(("pot stand", (cx - 210, cy - 210, cx + 210, cy + 210)))
    return out


def overlap_area(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    return max(w, 0.0) * max(h, 0.0)


REACH_L = abs(R.UR["a2"]) + abs(R.UR["a3"])   # upper arm + forearm, m
REACH_OK = 93.0    # % of it the arm may use: beyond that the elbow is within ~30 deg of straight, near its singularity
BLOCK_M2 = 0.05    # less overlap than this (a strip under ~10 cm wide) only touches a zone's edge: the zones are estimates


def blocks(cand, edge=False):
    """The zones the candidate stands in (m² of overlap); edge=True gives those it only touches instead."""
    res = {}
    for zn, zr in R.ZONES.items():
        area = sum(overlap_area(r, zr) for _, r in footprints(cand)) / 1e6
        if area > 0 and ((area < BLOCK_M2) == edge):
            res[zn] = round(area, 3)
    return res


# ------------------------------------------------------------------------------------------------ main
def evaluate(c, hc, short=False):
    """Solve the cup cycle for one candidate at one height; the metrics."""
    frames = cup_path(c, short=short)
    bx, own = cell_boxes(c, lid_in_station=True)
    best = solve(c, frames, bx, own)
    if best is None:
        return dict(ok=False, reason="no IK solution at the first pose")
    (ok, smooth, worst), sol, steps = best
    tau_max = [0.0] * 6
    reach = 0.0
    worst_by = {}
    wr = dict(Fz=0.0, Fxy=0.0, Mz=0.0, Mxy=0.0)
    U.BASE_T = base_T(c)
    for fr, (q, ep, eo) in zip(frames, sol):
        m, cog = payload(fr, hc)
        tau = U.torques(q, m, cog)
        tau_max = [max(a, abs(b)) for a, b in zip(tau_max, tau)]
        Ts = U.fk(q)
        reach = max(reach, float(np.linalg.norm(Ts[3][:3, 3] - Ts[1][:3, 3])))   # shoulder to wrist 1, in-plane
        for k, v in clearance(q, fr, bx, own).items():
            if k not in worst_by or v[0] < worst_by[k][0]:
                worst_by[k] = (v[0], v[1], fr["seg"])
        w = base_wrench(q, m, cog)
        wr = {k: max(wr[k], abs(w[k])) for k in wr}
    tight = min(worst_by.items(), key=lambda kv: kv[1][0])
    return dict(ok=bool(ok), smooth=bool(smooth), frames=len(frames), max_step_deg=round(max(steps), 1),
                min_clear_mm=round(tight[1][0] * 1000, 1), tightest=f"{tight[0]} to {tight[1][1]} ({tight[1][2]})",
                torque_pct=[round(100 * t / r) for t, r in zip(tau_max, U.UR["torque_Nm"])],
                torque_Nm=[round(t, 1) for t in tau_max], reach_m=round(reach, 3),
                reach_pct=round(100 * reach / REACH_L),
                wrench_static=dict(Fz_N=round(wr["Fz"]), Fxy_N=round(wr["Fxy"]), Mz_Nm=round(wr["Mz"], 1),
                                   Mxy_Nm=round(wr["Mxy"], 1)),
                links={k: dict(mm=round(v[0] * 1000, 1), to=v[1], at=v[2]) for k, v in worst_by.items()},
                q_deg=[[round(math.degrees(x), 2) for x in q] for q, _, _ in sol])


def main(keys=None):
    import time
    t0 = time.time()
    hc = json.loads((OUT / "handcalcs_r.json").read_text())
    rng = np.random.default_rng(7)
    tasks = task_targets()
    res = dict(candidates=[], tasks=[t["name"] for t in tasks], zones=R.ZONES,
               ur_rule=dict(Mz_Nm=10 * U.UR["torque_Nm"][0], Fz_N=round(5 * ARM_KG * G)))
    for c0 in CANDIDATES:
        if keys and c0["key"] not in keys:
            continue
        runs = []
        for h in HEIGHTS[c0["mount"]]:
            c = make(c0, h)
            r = evaluate(c, hc)
            r["h"] = h
            runs.append((c, r))
            print(f"{c0['key']:12s} h {h:5.0f}: ok {r.get('ok')} smooth {r.get('smooth')} clear "
                  f"{r.get('min_clear_mm')} ({r.get('tightest')}) torque {r.get('torque_pct')} "
                  f"({time.time() - t0:.0f} s)", flush=True)
        # the other steps, at every height where the cup cycle passes (or at the best one if none does)
        def passes(r):
            return bool(r.get("ok") and r.get("smooth") and (r.get("min_clear_mm") or -1) >= 10.0
                        and (r.get("reach_pct") or 999) <= 95.0)
        todo = [x for x in runs if passes(x[1])] or [max(runs, key=lambda x: (bool(x[1].get("ok")),
                                                                               x[1].get("min_clear_mm") or -1e9))]
        for c, r in todo:
            bx, own = cell_boxes(c, lid_in_station=True)
            r["tasks"] = []
            for tgt in tasks:
                ok, cl, to, reach = reach_task(c, tgt, bx, own, rng)
                r["tasks"].append(dict(task=tgt["task"], name=tgt["name"],
                                       reachable=bool(ok and cl is not None and cl > 0),
                                       clear_mm=None if cl is None else round(cl * 1000, 1), tightest=to,
                                       reach_m=None if reach is None else round(reach, 3)))
            r["n_tasks"] = sum(t["reachable"] for t in r["tasks"])
        # the height: the cup cycle passes, the arm under 93 % stretched, then the most other steps, then clearance
        # up to 30 mm, then the least stretched
        c, r = max(todo, key=lambda x: (passes(x[1]), (x[1].get("reach_pct") or 999) <= REACH_OK, x[1]["n_tasks"],
                                        min(x[1].get("min_clear_mm") or -1e9, 30.0), -(x[1].get("reach_pct") or 999)))
        tr = r.pop("tasks")
        res["candidates"].append(dict(key=c["key"], name=c["name"], mount=c["mount"], base_mm=c["base"], h_mm=c["h"],
                                      stand_full=c["stand_full"], stand_clean=c["stand_clean"],
                                      cup=r, heights={str(x[1]["h"]): {k: x[1].get(k) for k in (
                                          "ok", "smooth", "min_clear_mm", "tightest", "torque_pct", "reach_pct",
                                          "n_tasks")} for x in runs},
                                      tasks=tr, blocks=blocks(c), edges=blocks(c, edge=True),
                                      footprints=footprints(c)))
        print(f"   tasks: {sum(t['reachable'] for t in tr)}/{len(tr)}; blocks {blocks(c)} ({time.time() - t0:.0f} s)",
              flush=True)
    if keys and (OUT / "fixed_base.json").exists():      # re-ran some: keep the others from the last full run
        old = json.loads((OUT / "fixed_base.json").read_text())
        new = {c["key"]: c for c in res["candidates"]}
        order = [c0["key"] for c0 in CANDIDATES]
        merged = {c["key"]: c for c in old["candidates"] if c["key"] in order}
        merged.update(new)
        res["candidates"] = [merged[k] for k in order if k in merged]
    for c in res["candidates"]:
        c["verdict"], c["why"] = judge(c)
    good = [c for c in res["candidates"] if c["verdict"] == "good"]
    pool = good or [c for c in res["candidates"] if c["verdict"] == "fair"]
    rec = None
    if pool:   # the most of the four other steps (each counted as a whole), less one for each place it stands in
        rec = max(pool, key=rec_key)["key"]
    res["recommended"] = rec
    OUT.mkdir(exist_ok=True)
    slim = json.loads(json.dumps(res, default=float))
    for c in slim["candidates"]:
        c["cup"].pop("q_deg", None)
    (OUT / "fixed_base.json").write_text(json.dumps(slim, indent=1))
    write_md(res, rec)
    plan_figure(res, rec)
    print("recommended:", rec)
    return res


# ------------------------------------------------------------------------------------------- the report
ZONE_NAMES = {"cup_by_hand": "the cup by hand", "lid_and_window": "the lid and its window",
              "touchscreen": "the touchscreen", "door_and_stack": "the door and the stack"}
TASK_GROUPS = [("lid", "Furnace lid (knob, opening it)"), ("latch", "Latch lever"),
               ("door", "Chamber door (knobs, opening it)"), ("touchscreen", "Touchscreen (center and edges)")]


def step_score(c):
    """The other steps as four, each the share of its poses reached (the touchscreen's five count as one step)."""
    return sum(sum(t["reachable"] for t in c["tasks"] if t["task"] == g) /
               max(1, sum(1 for t in c["tasks"] if t["task"] == g)) for g, _ in TASK_GROUPS)


ROBUST = dict(clear_mm=25.0, reach_pct=90.0)   # the cup cycle with margin: what the recommendation asks first


def robust(c):
    cup = c["cup"]
    return bool(cup.get("ok") and cup.get("smooth") and (cup.get("min_clear_mm") or -1) >= ROBUST["clear_mm"]
                and (cup.get("reach_pct") or 999) <= ROBUST["reach_pct"])


def rec_key(c):
    """The cup cycle with margin first; then the other steps (four, each counted as a whole) less one for each place
    a person works that the base stands in; then clearance up to 30 mm; then the least stretched."""
    return (robust(c), round(step_score(c) - len(c["blocks"]), 2), min(c["cup"]["min_clear_mm"], 30.0),
            -c["cup"]["reach_pct"])


def judge(c):
    """good / fair / fails, and why, from the cup cycle, the other steps and what it stands in."""
    cup = c["cup"]
    if not (cup.get("ok") and cup.get("smooth")) or (cup.get("min_clear_mm") or -1) < 10:
        return "fails", "the cup cycle doesn't solve, or a link hits something"
    if (cup.get("reach_pct") or 999) > 95.0:
        return "fails", f"the arm is {cup['reach_pct']} % stretched at the cone, too near its elbow's singularity"
    n_ok = {g: sum(t["reachable"] for t in c["tasks"] if t["task"] == g) for g, _ in TASK_GROUPS}
    n_all = {g: sum(1 for t in c["tasks"] if t["task"] == g) for g, _ in TASK_GROUPS}
    missing = [g for g, _ in TASK_GROUPS if n_ok[g] < n_all[g]]
    bl = c["blocks"]
    why = []
    if bl:
        why.append("stands in " + ", ".join(ZONE_NAMES[k] for k in bl))
    if missing:
        why.append("can't reach all of " + ", ".join(dict(TASK_GROUPS)[g].split(" (")[0].lower() for g in missing))
    if c["mount"] != "floor":
        why.append("needs a structure that may not be there")
    if (cup.get("reach_pct") or 0) > REACH_OK:
        why.append(f"{cup['reach_pct']} % stretched at the cone")
    if not why:
        return "good", "does the cup cycle and every other step checked, and stands in no one's way"
    return ("fair" if len(why) <= 1 or not bl else "fair"), "; ".join(why)


def write_md(res, rec):
    L = ["# Where to bolt down the UR10e in CB 154", "", "Written by `robot/fixed_base_r.py`. Every position near the "
         "machine except the cone and its cup is an estimate (`params_r.ROOM`, from DAL PR 189's and byu-vcl PR 318's "
         "whole-machine models); the measuring sheet's items 10-13 and F1-F7 measure them.", "",
         "Each candidate was solved over the fixed cell's whole cup cycle: remove (unlock, drop, slide out under the "
         "raised lid station, rise into the lid, lock it, out of the station, carry to the pot stand's 'full' nest) "
         "and refit (the clean pot from the 'clean' nest to the cone, slid in under the station, locked). Each was "
         "tried at three mounting heights; the table gives the best. Links are capsules round UR's DH skeleton; "
         "obstacles are boxes round the machine, the lid station (with a lid in it), the pot stand and the mount.",
         "", "**How one is picked.** A candidate *works* when every pose of the cup cycle solves without a flip, every "
         "link stays 10 mm clear and the arm is under 95 % stretched; at each height that works, the other steps are "
         "tried too, and the height kept is the one with the arm under 93 % stretched that reaches the most. The "
         f"recommendation asks first for the cup cycle with margin ({ROBUST['clear_mm']:.0f} mm of clearance, the arm "
         f"at most {ROBUST['reach_pct']:.0f} % stretched), then for the most of the four other steps (each counted "
         "as a whole: the touchscreen's five poses are one step), less one for each place a person works that its "
         f"pedestal and parked arm stand in (more than {BLOCK_M2} m² of it), then clearance.", "",
         "![plan](img/fixed_base_plan.png)", "",
         "| Candidate | Height (mm) | Cup cycle | Closest link | Most reach used (of 1.18 m) | Most torque (% of rated) | "
         "Other steps reached | Stands in | Static load on the mount | Verdict |",
         "|---|---:|---|---|---:|---:|---|---|---|---|"]
    for c in res["candidates"]:
        cup = c["cup"]
        if cup.get("reason"):
            okc, cl = "fails", cup["reason"]
        else:
            solved = cup.get("ok") and cup.get("smooth")
            hit = (cup.get("min_clear_mm") or -1) < 0
            okc = ("every pose solves, but a link hits" if solved and hit else "every pose solves, all links clear"
                   if solved else "not every pose solves")
            cl = f"{cup.get('min_clear_mm')} mm: {cup.get('tightest')}"
        tq = max(cup.get("torque_pct") or [0])
        reached = "; ".join(f"{dict(TASK_GROUPS)[g].split(' (')[0]} {sum(t['reachable'] for t in c['tasks'] if t['task'] == g)}"
                            f"/{sum(1 for t in c['tasks'] if t['task'] == g)}" for g, _ in TASK_GROUPS)
        bl = ", ".join(f"{ZONE_NAMES[k]} ({v} m²)" for k, v in c["blocks"].items()) or "nothing"
        if c.get("edges"):
            bl += "; touches the edge of " + ", ".join(ZONE_NAMES[k] for k in c["edges"])
        w = cup.get("wrench_static") or {}
        ld = f"Mxy {w.get('Mxy_Nm')} N·m, Fz {w.get('Fz_N')} N" if w else ""
        name = ("**" + c["name"] + "** (recommended)") if c["key"] == rec else c["name"]
        rp = f"{cup['reach_pct']} %" if cup.get("reach_pct") is not None else ""
        L.append(f"| {name} | {c['h_mm']:.0f} | {okc} | {cl} | {rp} | {tq} | {reached} | {bl} | {ld} | "
                 f"{c['verdict']}: {c['why']} |")
    L += ["", "## Each of the other steps, from each base", "",
          "A step counts as reached when a tool pose solves (the tool 200 mm long, coming in along one of the listed "
          "directions, rolled about it in 45° steps) with every link clear of the machine.", "",
          "| Step | " + " | ".join(c["key"] for c in res["candidates"]) + " |",
          "|---|" + "---|" * len(res["candidates"])]
    for i, name in enumerate(res["tasks"]):
        row = []
        for c in res["candidates"]:
            t = c["tasks"][i]
            row.append("yes" if t["reachable"] else ("no" if t["clear_mm"] is None else f"hits ({t['clear_mm']} mm)"))
        L.append(f"| {name} | " + " | ".join(row) + " |")
    L += ["", "## Heights tried", "", "| Candidate | " + " | ".join(f"h = {h}" for h in ("1st", "2nd", "3rd")) + " |",
          "|---|---|---|---|"]
    for c in res["candidates"]:
        cells = []
        for h, v in c["heights"].items():
            cells.append(f"{float(h):.0f} mm: {'solves' if v['ok'] and v['smooth'] else 'fails'}, "
                         f"{v['min_clear_mm']} mm" + (f", {v.get('reach_pct')} % reach" if v.get("reach_pct") else "")
                         + (f", {v['n_tasks']}/{len(res['tasks'])} other steps" if v.get("n_tasks") is not None
                            else ""))
        L.append(f"| {c['key']} | " + " | ".join(cells) + " |")
    L += ["", "The wall mount was also tried with its pot stand at four other spots round it (straight in front of it, "
          "toward the cone, further right, behind it); the cup cycle failed each time (a link into the wall or the "
          "carried pot).", "",
          "**Loads.** The static load column is gravity only (the arm, 33.3 kg with its cable, and the heaviest "
          "payload). Design the pedestal and its anchors for what the arm does when it stops hard, not for these. "
          f"UR's rule for the mounting surface (its 'important deployment points' article): at least ten times the "
          f"base joint's full torque ({res['ur_rule']['Mz_Nm']} N·m) and five times the arm's weight "
          f"({res['ur_rule']['Fz_N']} N). UR's manuals give each arm's stand loads under 'Dimensioning the Stand'; "
          "the UR10e's table wasn't found online, so the README sizes the pedestal to the nearest one published, the "
          "UR10 g-series' (stop: Mxy 1,690 N·m, Fz 2,240 N, Fxy 1,380 N, Mz 1,310 N·m), and to UR's ten-times rule for "
          "Mz. Check against the UR10e manual before anything is built.", ""]
    (OUT / "fixed_base.md").write_text("\n".join(L))


# ------------------------------------------------------------------------------------------- the plan
def plan_figure(res, rec=None, fn="fixed_base_plan.png"):
    """Plan of the atomizer (estimates), the zones people work in, the lid station and each candidate's base and pot
    stand, colored by how it did."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Arc, Circle, Polygon, Rectangle, Wedge
    rm = R.ROOM
    fig, ax = plt.subplots(figsize=(11.5, 9.6))
    ax.set_aspect("equal")
    zc = {"cup_by_hand": "#f4d03f", "lid_and_window": "#f5b041", "touchscreen": "#5dade2", "door_and_stack": "#af7ac5"}
    zl = {"cup_by_hand": "the cup by hand", "lid_and_window": "lid, window", "touchscreen": "touchscreen",
          "door_and_stack": "door and stack"}
    for k, (x0, y0, x1, y1) in R.ZONES.items():
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=zc[k], ec=zc[k], alpha=0.16, lw=1.0, zorder=1))
        ax.text(x0 + 12, y0 + 14, zl[k], fontsize=8, color="0.25", zorder=2, va="bottom")
    gray = (0.80, 0.81, 0.83)

    def rect(box, fc=gray, ec="0.3", ls="-", alpha=1.0, z=3, label=None, fs=8):
        (x0, y0, _), (x1, y1, _) = box
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=fc, ec=ec, ls=ls, lw=0.8, alpha=alpha, zorder=z))
        if label:
            ax.text((x0 + x1) / 2, (y0 + y1) / 2, label, ha="center", va="center", fontsize=fs, zorder=z + 1)
    rect(rm["cabinet"], fc=(0.75, 0.83, 0.93), label="blue cabinet")
    rect(rm["heat_exchanger"], fc=(0.92, 0.92, 0.92), ls="--", label="heat\nexchanger\n(schematic)")
    rect(rm["vacuum_pump"], fc=(0.92, 0.92, 0.92), ls="--", label="vacuum pump\n(schematic)", fs=7)
    # chamber: flat part and the half-round end
    ch = [(-403, -120), (-58, -120)] + [(-58 + 120 * math.cos(a), 120 * math.sin(a))
                                        for a in np.linspace(-math.pi / 2, math.pi / 2, 30)] + [(-403, 120)]
    ax.add_patch(Polygon(ch, closed=True, fc=gray, ec="0.3", lw=0.8, zorder=3))
    fu = rm["furnace"]
    ax.add_patch(Circle(fu["c"], fu["r"], fc=(0.88, 0.86, 0.82), ec="0.3", lw=0.8, zorder=4))
    ax.text(fu["c"][0], fu["c"][1] + 20, "furnace\n(on top)", ha="center", va="center", fontsize=7.5, zorder=5)
    kx, ky, _ = rm["lid_knob"]
    ax.plot(kx, ky, "ko", ms=4, zorder=6)
    ax.annotate("lid knob", (kx, ky), (kx + 60, ky - 70), fontsize=7.5, arrowprops=dict(arrowstyle="-", lw=0.5),
                zorder=6)
    lx, ly, _ = rm["latch"]["grip"]
    ax.plot(lx, ly, "ks", ms=4, zorder=6)
    ax.annotate("latch", (lx, ly), (lx + 60, ly + 40), fontsize=7.5, arrowprops=dict(arrowstyle="-", lw=0.5), zorder=6)
    # door and stack and the door's swing
    d = rm["door"]
    ax.plot([d["x"], d["x"]], [d["y"][0], d["y"][1]], color="#6c3483", lw=3, zorder=5)
    hx, hy = d["hinge"]
    ax.add_patch(Wedge((hx, hy), 250, 180, 270, fc="#af7ac5", alpha=0.2, ec="#6c3483", lw=0.6, zorder=2))
    rect(rm["stack"], fc=(0.70, 0.62, 0.78), label="stack", fs=7)
    for kn in rm["door_knobs"]:
        ax.plot(kn[0], kn[1], "o", color="#6c3483", ms=4, zorder=6)
    ax.text(-560, 180, "door (left face)\nswings out", fontsize=7.5, color="#6c3483", ha="center", zorder=6)
    # the touchscreen
    h = rm["hmi"]
    t = math.radians(h["turn_deg"])
    u = np.array([math.cos(t), math.sin(t)]) * h["w"] / 2
    cx, cy = h["c"][:2]
    ax.plot([cx - u[0], cx + u[0]], [cy - u[1], cy + u[1]], color="#1f618d", lw=4, zorder=6)
    ax.text(cx + 40, cy + 70, "touchscreen\n(1.45 m up)", fontsize=7.5, color="#1f618d", ha="center", zorder=6)
    for x in R.MACHINE["rails_x"]:
        ax.add_patch(Rectangle((x - 20, R.MACHINE["rails_y0"]), 40, 665 - R.MACHINE["rails_y0"], fc="0.55",
                               ec="none", zorder=3))
    ax.add_patch(Circle((0, 0), 55.5, fc=(0.86, 0.6, 0.28), ec="k", lw=0.7, zorder=7))
    ax.text(70, -25, "cone and\nthe cup", fontsize=7.5, zorder=7)
    # lid station
    ls = R.LID_STATION
    ax.add_patch(Rectangle((-90, ls["y"] - 85), 180, 170, fc=(0.45, 0.47, 0.5), ec="k", lw=0.6, alpha=0.75, zorder=7))
    ax.add_patch(Rectangle((ls["post_x"] - 100, ls["y"] - 100), 200, 200, fc="none", ec="k", lw=0.6, ls=":",
                           zorder=7))
    ax.add_patch(Rectangle((ls["post_x"] - 15, ls["y"] - 20), 30, 40, fc="k", zorder=8))
    ax.text(105, ls["y"] - 10, "lid station\n(raised)", fontsize=7.5, va="center", zorder=7)
    # candidates
    col = {"good": "#1e8449", "fair": "#d68910", "fails": "#c0392b"}
    for c in res["candidates"]:
        v = c.get("verdict", "fair")
        bx, by, _ = c["base_mm"]
        is_rec = bool(rec and c["key"] == rec)
        lw = 2.6 if is_rec else 1.2
        if v != "fails" or is_rec:          # footprints and nests only where the cup cycle works
            for lab, (x0, y0, x1, y1) in c["footprints"]:
                ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="none", ec=col[v], lw=lw * 0.6, ls="--",
                                       zorder=8))
        ax.add_patch(Circle((bx, by), 95, fc=col[v], ec="k", lw=lw, alpha=0.85 if v != "fails" else 0.5, zorder=9))
        lab = c["label"] if "label" in c else c["key"]
        up = c["mount"] == "ceiling" or c["key"] == "front_right_out"
        ax.text(bx, by + 140 if up else by - 150, lab, ha="center", va="center", fontsize=8.5,
                fontweight="bold" if rec and c["key"] == rec else "normal", color=col[v], zorder=10)
        if v != "fails" or is_rec:
            for nest in (c["stand_full"], c["stand_clean"]):
                ax.add_patch(Circle(nest[:2], 46, fc="white", ec=col[v], lw=1.0, zorder=9))
    ax.set_xlim(-1750, 1650)
    ax.set_ylim(-1650, 900)
    ax.set_xlabel("x (mm): to the operator's right")
    ax.set_ylabel("y (mm): into the machine")
    ax.grid(alpha=0.25)
    ax.set_title("Where the fixed UR10e could stand (seen from above; the operator at the bottom).\n"
                 "Filled circles: the arm's base (bold: recommended); dashed, where the cup cycle works: its pedestal "
                 "and parked arm, and its pot stand's two nests.\nEvery position except the cone is an estimate.",
                 fontsize=9.5)
    from matplotlib.lines import Line2D
    ax.legend(handles=[Line2D([0], [0], marker="o", color="w", markerfacecolor=col[k], ms=11, label=l) for k, l in
                       (("good", "does the cup cycle and most other steps, stands in no one's way"),
                        ("fair", "works, with a catch (see the table)"), ("fails", "can't do the cup cycle"))],
              loc="upper center", bbox_to_anchor=(0.5, -0.07), ncol=3, fontsize=8.5, framealpha=0.95)
    (OUT / "img").mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "img" / fn, dpi=110, bbox_inches="tight")
    plt.close(fig)


def report():
    """Rewrite fixed_base.md and the plan from out/fixed_base.json, without solving again."""
    res = json.loads((OUT / "fixed_base.json").read_text())
    for c in res["candidates"]:
        c["verdict"], c["why"] = judge(c)
    good = [c for c in res["candidates"] if c["verdict"] == "good"]
    pool = good or [c for c in res["candidates"] if c["verdict"] == "fair"]
    res["recommended"] = max(pool, key=rec_key)["key"] if pool else None
    (OUT / "fixed_base.json").write_text(json.dumps(res, indent=1))
    write_md(res, res["recommended"])
    plan_figure(res, res["recommended"])
    print("recommended:", res["recommended"])


if __name__ == "__main__":
    if sys.argv[1:] == ["report"]:
        report()
    else:
        main(sys.argv[1:] or None)
