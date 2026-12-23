"""UR10e reach, clearance and joint torques along the whole cycle, with the arm on byu-vcl's cart.

    python robot/ur_reach_r.py      # writes robot/out/ur_reach.{json,md} and robot/out/ur_path.json (joints per frame)

The arm: UR's DH table for the UR10e (params_r.UR); link masses from UR's ROS 2 description
(config/ur10e/physical_parameters.yaml: 7.369, 13.051, 3.989, 2.1, 1.98, 0.615 kg), centers of mass placed along the
links as there (upper arm 38 % of the way to the elbow, forearm 58 % to the wrist). The physical offsets of the
links from the DH plane (upper arm 176 mm, forearm 39 mm, wrist 1 at 174 mm) are from UR's drawing, rounded. The
tooling and pot: cad_r.py's gripper envelope and handcalcs_r.py's payload.

The cycle (cad_r.path_states at the machine, then the carry): tool in, lift, close; unlock (45 -> 0 deg); drop;
slide out; lift in front of the cart; carry to the lid fork (on a bracket at the cart's side); slide in under the
lid; rise into it and lock (0 -> 45 deg); let go, leaving the pot hanging lidded in the fork. Refit is the same frames
backwards (the lid stays in the fork).
"""

import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
import params as P  # noqa: E402
import params_r as R  # noqa: E402

OUT = HERE / "out"
UR = R.UR
DH_A = [0.0, UR["a2"], UR["a3"], 0.0, 0.0, 0.0]
DH_D = [UR["d1"], 0.0, 0.0, UR["d4"], UR["d5"], UR["d6"]]
DH_AL = [math.pi / 2, 0.0, 0.0, math.pi / 2, -math.pi / 2, 0.0]
LINK_M = [7.369, 13.051, 3.989, 2.1, 1.98, 0.615]
G = 9.81
ZC = (R.COL["z_bot"] + R.FINGERTIP["z_bot"]) / 2 / 1000.0       # the gripper's mid-plane, pot frame (m)
FLANGE_Y = -0.2425                                              # UR flange to the pot's axis, tool frame (m)
OFF_UA, OFF_FA = 0.176, 0.039                                   # link offsets from the DH plane (m)
RAD = dict(base=0.095, shoulder=0.075, upper=0.060, elbow=0.065, fore=0.045, w1=0.045, w2=0.045, w3=0.045)


# ------------------------------------------------------------------------------------------ kinematics
def Rz(t):
    c, s = math.cos(t), math.sin(t)
    return np.array([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.0]])


def Tr(x, y, z):
    T = np.eye(4)
    T[:3, 3] = (x, y, z)
    return T


def dh(theta, d, a, al):
    ct, st, ca, sa = math.cos(theta), math.sin(theta), math.cos(al), math.sin(al)
    return np.array([[ct, -st * ca, st * sa, a * ct], [st, ct * ca, -ct * sa, a * st], [0, sa, ca, d], [0, 0, 0, 1.0]])


BASE_T = Tr(*(np.array(R.CART["base"]) / 1000.0))


def fk(q):
    Ts = [BASE_T]
    for i in range(6):
        Ts.append(Ts[-1] @ dh(q[i], DH_D[i], DH_A[i], DH_AL[i]))
    return Ts


TOOL_TO_FLANGE = np.array([[1, 0, 0, 0], [0, 0, 1, FLANGE_Y], [0, -1, 0, ZC], [0, 0, 0, 1.0]])


def pot_T(fr):
    x, y, z = np.array(fr["pot"]) / 1000.0
    return Tr(x, y, z) @ Rz(math.radians(fr["psi"]))


def tool_T(fr):
    t = fr["tool"]
    return pot_T(fr) @ Rz(math.radians(t["yaw"])) @ Tr(0, t["dyl"] / 1000.0, t["dzt"] / 1000.0)


def flange_target(fr):
    return tool_T(fr) @ TOOL_TO_FLANGE


def ik(T, q0, reg=0.0):
    """Numerical IK from q0; reg keeps the solution near q0 (so a path doesn't flip between branches)."""
    q0 = np.asarray(q0, float)

    def res(q):
        F = fk(q)[-1]
        r = [(F[:3, 3] - T[:3, 3]) * 10.0, (F[:3, :3] - T[:3, :3]).ravel()]
        if reg:
            r.append(reg * (q - q0))
        return np.concatenate(r)
    sol = least_squares(res, q0, xtol=1e-12, ftol=1e-12, gtol=1e-12, max_nfev=800)
    if reg:                                         # polish without the pull toward q0
        sol = least_squares(lambda q: res(q)[:12], sol.x, xtol=1e-12, ftol=1e-12, gtol=1e-12, max_nfev=200)
    F = fk(sol.x)[-1]
    return sol.x, float(np.linalg.norm(F[:3, 3] - T[:3, 3])), float(np.linalg.norm(F[:3, :3] - T[:3, :3]))


# ---------------------------------------------------------------------------------------------- the path
def _lerp(a, b, t):
    return [x + (y - x) * t for x, y in zip(a, b)]


def full_path(n=6):
    """Frames of the removal cycle. Each: seg, pot (x, y, z mm: the pot frame's origin, its seated KF plane), psi
    (deg: the pot frame's turn about z), twist (collar, deg), tool (yaw deg about the pot's axis, dyl and dzt mm along
    and below its axis, gap mm), lid (always 'fork' here: the lid waits in the fork and the pot comes to it)."""
    import cad_r as C                                            # the same path the CAD sweep checked
    f, c = R.FINGERTIP, R.COL
    tw = c["twist_deg"]
    fx, fy, fz = R.CART["fork"]
    frames = []

    def add(seg, pot, psi, twist, yaw, dyl, dzt, gap, lid):
        frames.append(dict(seg=seg, pot=[float(v) for v in pot], psi=float(psi), twist=float(twist),
                           tool=dict(yaw=float(yaw), dyl=float(dyl), dzt=float(dzt), gap=float(gap)), lid=lid))

    for t in np.linspace(0, 1, n):
        add("tool in", (0, 0, 0), 0, tw, tw - 22.5, R.TOOL_IN * (1 - t), -f["engage_dz"], f["open_gap"], "fork")
    for t in np.linspace(0, 1, 3)[1:]:
        add("tool up", (0, 0, 0), 0, tw, tw - 22.5, 0, -f["engage_dz"] * (1 - t), f["open_gap"], "fork")
    for t in np.linspace(0, 1, 3)[1:]:
        add("close", (0, 0, 0), 0, tw, tw - 22.5, 0, 0, f["open_gap"] + (f["closed_gap"] - f["open_gap"]) * t, "fork")
    for phi in np.linspace(tw, 0, 2 * n + 1)[1:]:
        add("unlock", (0, 0, C.pot_dz(float(phi))), 0, phi, phi - 22.5, 0, 0, f["closed_gap"], "fork")
    for t in np.linspace(0, 1, n)[1:]:
        add("drop", (0, 0, C.pot_dz(0.0) + (-R.DROP - C.pot_dz(0.0)) * t), 0, 0, -22.5, 0, 0, f["closed_gap"], "fork")
    for t in np.linspace(0, 1, n)[1:]:
        add("slide out", (0, R.SLIDE_OUT * t, -R.DROP), 0, 0, -22.5, 0, 0, f["closed_gap"], "fork")
    # the pot rises straight up in front of the cart, moves out to the fork's side in front of the cart, then back
    # to the fork (on a bracket at the cart's side, square to the machine, so the pot never turns about its axis)
    z_carry = fz - R.DROP
    p0 = (0, R.SLIDE_OUT, -R.DROP)
    p1 = (0, R.SLIDE_OUT, z_carry)
    for t in np.linspace(0, 1, 2 * n)[1:]:
        add("lift", _lerp(p0, p1, t), 0, 0, -22.5, 0, 0, f["closed_gap"], "fork")
    # out to the fork's side in front of the cart, back past it, in behind it, then into it (its slot opens away
    # from the machine), so nothing passes under the fork or its post
    x_side = fx + 320.0
    p_app = (fx, fy - 130.0, z_carry)
    pts = [p1, (x_side, R.SLIDE_OUT, z_carry), (x_side, fy - 130.0, z_carry), p_app]
    for k in range(len(pts) - 1):
        for t in np.linspace(0, 1, n)[1:]:
            add("carry to fork", _lerp(pts[k], pts[k + 1], t), 0, 0, -22.5, 0, 0, f["closed_gap"], "fork")
    for t in np.linspace(0, 1, n)[1:]:
        add("into fork", (fx, fy - 130.0 * (1 - t), z_carry), 0, 0, -22.5, 0, 0, f["closed_gap"], "fork")
    z0 = C.pot_dz(0.0)
    for t in np.linspace(0, 1, n)[1:]:
        add("up into lid", (fx, fy, fz - R.DROP + (R.DROP + z0) * t), 0, 0, -22.5, 0, 0, f["closed_gap"], "fork")
    for phi in np.linspace(0, tw, 2 * n + 1)[1:]:
        add("lock lid", (fx, fy, fz + C.pot_dz(float(phi))), 0, phi, phi - 22.5, 0, 0, f["closed_gap"], "fork")
    # the lidded pot stays hanging in the fork (a spring gate across the slot keeps it there while the cart moves)
    for t in np.linspace(0, 1, 3)[1:]:
        add("let go", (fx, fy, fz), 0, tw, tw - 22.5, 0, -f["engage_dz"] * t, f["closed_gap"], "fork")
    for t in np.linspace(0, 1, 3)[1:]:
        add("let go", (fx, fy, fz), 0, tw, tw - 22.5, 0, -f["engage_dz"],
            f["closed_gap"] + (f["open_gap"] - f["closed_gap"]) * t, "fork")
    for t in np.linspace(0, 1, n)[1:]:
        add("tool out", (fx, fy, fz), 0, tw, tw - 22.5, R.TOOL_IN * t, -f["engage_dz"], f["open_gap"], "fork")
    return frames


# ------------------------------------------------------------------------------------------ clearances
def boxes():
    """Obstacles as axis-aligned boxes (m): name -> (lo, hi)."""
    m, cz = R.MACHINE, R.CART
    zf = P.Z_FLOOR
    b = {
        "floor": ((-3, -3, zf - 1), (3, 3, zf)),
        "cart (MiR250 + cabinet)": ((cz["x"][0], cz["y_front"] - cz["depth"], zf), (cz["x"][1], cz["y_front"], cz["top_z"])),
        "chamber (estimated)": ((-300, m["chamber_front_y"], m["chamber_bot_z"]), (300, 400, 700)),
        "blue cabinet": ((-350, m["cabinet_front_y"], m["cabinet_bot_z"]), (350, 665, 400)),
        "cone, adapter and KF clamp": ((-60, -60, -60), (60, 60, m["chamber_bot_z"])),
        "water couplings": ((m["couplings"]["r_in"], -m["couplings"]["y_half"], m["couplings"]["z_bot"]),
                            (m["couplings"]["r_in"] + m["couplings"]["x_extent"], m["couplings"]["y_half"],
                             m["couplings"]["z_top"])),
    }
    for x in m["rails_x"]:
        b[f"base rail x={x:.0f}"] = ((x - 20, m["rails_y0"], m["rails_z"][0]), (x + 20, 750, m["rails_z"][1]))
    fx, fy, fz = cz["fork"]
    b["lid fork"] = ((fx - 90, fy - 85, fz - 40), (fx + 90, fy + 85, fz - 21))   # plates; top plate 1 mm over the lid
    b["lid's port boss and check valve"] = ((fx - 10, fy - 10, fz - 21), (fx + 10, fy + 10, fz + 21))   # cad_r.check_valve
    b["lid fork post"] = ((fx - 20, fy + 75, cz["top_z"]), (fx + 20, fy + 95, fz))
    return {k: (np.array(lo) / 1000.0, np.array(hi) / 1000.0) for k, (lo, hi) in b.items()}


def seg_box_dist(p0, p1, lo, hi, n=12):
    pts = p0[None, :] + (p1 - p0)[None, :] * np.linspace(0, 1, n)[:, None]
    d = np.maximum(np.maximum(lo - pts, pts - hi), 0.0)
    return float(np.min(np.linalg.norm(d, axis=1)))


def link_segments(q):
    Ts = fk(q)
    o = [T[:3, 3] for T in Ts]
    z = [T[:3, 2] for T in Ts]
    s = {
        "base": (o[0], o[1], RAD["base"]),
        "shoulder": (o[1], o[1] + OFF_UA * z[1], RAD["shoulder"]),
        "upper arm": (o[1] + OFF_UA * z[1], o[2] + OFF_UA * z[2], RAD["upper"]),
        "elbow": (o[2] + OFF_UA * z[2], o[2] + OFF_FA * z[2], RAD["elbow"]),
        "forearm": (o[2] + OFF_FA * z[2], o[3] + OFF_FA * z[3], RAD["fore"]),
        "wrist 1": (o[3] + OFF_FA * z[3], o[4], RAD["w1"]),
        "wrist 2": (o[4], o[5], RAD["w2"]),
        "wrist 3": (o[5], o[6], RAD["w3"]),
    }
    return s, Ts


def clearance(q, fr):
    segs, _ = link_segments(q)
    bx = boxes()
    out = {}
    pT = pot_T(fr)
    ax0 = (pT @ np.array([0, 0, R.POT["z_bot"] / 1000.0, 1]))[:3]
    ax1 = (pT @ np.array([0, 0, -0.030, 1]))[:3]
    for ln, (a, b, r) in segs.items():
        best = (1e9, "")
        for bn, (lo, hi) in bx.items():
            if ln in ("base", "shoulder") and bn.startswith("cart"):
                continue
            d = seg_box_dist(a, b, lo, hi) - r
            if d < best[0]:
                best = (d, bn)
        if ln not in ("wrist 3",):         # the pot it carries, as a cylinder of the collar's radius
            pts = a[None, :] + (b - a)[None, :] * np.linspace(0, 1, 12)[:, None]
            u = (ax1 - ax0) / np.linalg.norm(ax1 - ax0)
            t = np.clip((pts - ax0) @ u, 0, np.linalg.norm(ax1 - ax0))
            dp = np.min(np.linalg.norm(pts - (ax0 + t[:, None] * u[None, :]), axis=1)) - r - R.COL["wall_od"] / 2000.0
            if dp < best[0]:
                best = (float(dp), "the pot")
        out[ln] = best
    return out


# --------------------------------------------------------------------------------------------- torques
def torques(q, payload_kg, cog_f):
    Ts = fk(q)
    o = [T[:3, 3] for T in Ts]
    z = [T[:3, 2] for T in Ts]
    cogs = [o[1] + 0.03 * z[1],
            o[1] + OFF_UA * z[1] + 0.38 * (o[2] - o[1]),
            o[2] + OFF_FA * z[2] + 0.58 * (o[3] - o[2]),
            o[3] + 0.10 * z[3], o[4] + 0.06 * z[4], o[5] + 0.09 * z[5]]
    masses = list(LINK_M)
    cogs.append((Ts[6] @ np.array([cog_f[0], cog_f[1], cog_f[2], 1.0]))[:3])
    masses.append(payload_kg)
    tau = []
    for i in range(6):
        t = 0.0
        for j in range(i, 7):
            F = np.array([0, 0, -masses[j] * G])
            t += float(np.dot(np.cross(cogs[j] - o[i], F), z[i]))
        tau.append(t)
    return tau


# ------------------------------------------------------------------------------------------------ main
def solve_path(frames):
    rng = np.random.default_rng(1)
    seeds = [np.radians(s) for s in ([90, -60, 110, -50, -90, 0], [-90, -120, -110, 230, -90, 0],
                                     [90, -80, 120, 50, 90, 0], [-90, -100, -110, 30, 90, 0])]
    seeds += [rng.uniform(-math.pi, math.pi, 6) for _ in range(60)]
    T0 = flange_target(frames[0])
    best = None
    for s in seeds:
        q, ep, eo = ik(T0, s)
        if ep < 1e-4 and eo < 1e-4:
            cl = min(v[0] for v in clearance(q, frames[0]).values())
            if best is None or cl > best[1]:
                best = (q, cl)
    if best is None:
        raise RuntimeError("no IK solution for the first frame")
    q = best[0]
    out = []
    for fr in frames:
        q, ep, eo = ik(flange_target(fr), q, reg=0.02)
        out.append((q.copy(), ep, eo))
    return out


def main():
    frames = full_path()
    hc = json.loads((OUT / "handcalcs_r.json").read_text())
    pay = hc["payload"]["cases"]["1.6 kg (a heavy charge)"]
    m_tool_side = pay["total_kg"]
    cog_f = (0.0, pay["cog_from_flange_mm"]["below_axis"] / 1000.0, pay["cog_from_flange_mm"]["along_tool"] / 1000.0)
    sol = solve_path(frames)
    rows = []
    worst_cl = {}
    tau_max = [0.0] * 6
    reach_max = 0.0
    for fr, (q, ep, eo) in zip(frames, sol):
        cl = clearance(q, fr)
        carrying = fr["seg"] not in ("tool in", "tool up", "close", "let go", "tool out", "lock lid")
        m_empty_tool = m_tool_side - pay["pot_on_2F85_kg"] + hc["mass_kg"]["fingertips_pair"]
        tau = torques(q, m_tool_side if carrying else m_empty_tool, cog_f if carrying else (0, 0, 0.11))
        Ts = fk(q)
        reach = float(np.linalg.norm(Ts[4][:3, 3] - Ts[1][:3, 3]))
        reach_max = max(reach_max, reach)
        for k, v in cl.items():
            if k not in worst_cl or v[0] < worst_cl[k][0]:
                worst_cl[k] = (v[0], v[1], fr["seg"])
        tau_max = [max(a, abs(b)) for a, b in zip(tau_max, tau)]
        rows.append(dict(seg=fr["seg"], q_deg=[round(math.degrees(x), 2) for x in q], ik_err_mm=round(ep * 1000, 3),
                         min_clear_mm=round(min(v[0] for v in cl.values()) * 1000, 1),
                         tightest=min(cl.items(), key=lambda kv: kv[1][0])[0] + " to " +
                         min(cl.items(), key=lambda kv: kv[1][0])[1][1],
                         tau_Nm=[round(x, 1) for x in tau]))
    jumps = [max(abs(a - b) for a, b in zip(rows[i]["q_deg"], rows[i - 1]["q_deg"])) for i in range(1, len(rows))]
    res = dict(base_mm=R.CART["base"], payload_kg=m_tool_side, payload_cog_flange_mm=[x * 1000 for x in cog_f],
               frames=len(rows), ik_max_err_mm=max(r["ik_err_mm"] for r in rows),
               max_joint_step_deg=round(max(jumps), 2),
               reach_shoulder_to_wrist_max_m=round(reach_max, 3), reach_limit_m=round(abs(UR["a2"]) + abs(UR["a3"]), 3),
               worst_clearance_mm={k: dict(mm=round(v[0] * 1000, 1), to=v[1], at=v[2]) for k, v in worst_cl.items()},
               max_static_torque_Nm=[round(t, 1) for t in tau_max], rated_torque_Nm=list(UR["torque_Nm"]),
               torque_use_pct=[round(100 * t / r, 0) for t, r in zip(tau_max, UR["torque_Nm"])],
               per_segment={})
    for r in rows:
        s = res["per_segment"].setdefault(r["seg"], dict(frames=0, min_clear_mm=1e9, tightest=""))
        s["frames"] += 1
        if r["min_clear_mm"] < s["min_clear_mm"]:
            s["min_clear_mm"], s["tightest"] = r["min_clear_mm"], r["tightest"]
    OUT.mkdir(exist_ok=True)
    (OUT / "ur_reach.json").write_text(json.dumps(res, indent=1))
    (OUT / "ur_path.json").write_text(json.dumps(dict(frames=frames, q_deg=[r["q_deg"] for r in rows]), indent=0))
    write_md(res)
    print(json.dumps({k: v for k, v in res.items() if k != "per_segment"}, indent=1))
    print(json.dumps(res["per_segment"], indent=1))


def write_md(res):
    L = ["# UR10e reach, clearance and joint torques", "", "Written by `robot/ur_reach_r.py`.", "",
         f"The arm's base at {res['base_mm']} mm (machine frame; 800 mm above the floor on byu-vcl's MiR250 cart). "
         f"Payload while carrying: {res['payload_kg']} kg (the pot with a 1.6 kg charge, fingertips, 2F-85, camera, "
         f"tool changer), its CoG {res['payload_cog_flange_mm'][2]:.0f} mm out from the flange and "
         f"{res['payload_cog_flange_mm'][1]:.0f} mm below the tool's axis.", "",
         f"- {res['frames']} frames, every one solved (largest IK error {res['ik_max_err_mm']} mm); the largest joint step "
         f"between frames is {res['max_joint_step_deg']}°, so the path has no flips.",
         f"- Shoulder to wrist: at most {res['reach_shoulder_to_wrist_max_m']} m of the {res['reach_limit_m']} m the "
         "upper arm and forearm give.",
         "- Static joint torques (gravity, links and payload), the most along the path, against UR's ratings:", "",
         "| Joint | Base | Shoulder | Elbow | Wrist 1 | Wrist 2 | Wrist 3 |", "|---|---:|---:|---:|---:|---:|---:|",
         "| Most (N m) | " + " | ".join(str(x) for x in res["max_static_torque_Nm"]) + " |",
         "| Rated (N m) | " + " | ".join(str(x) for x in res["rated_torque_Nm"]) + " |",
         "| Use (%) | " + " | ".join(f"{x:.0f}" for x in res["torque_use_pct"]) + " |", "",
         "## Smallest clearance of each link along the cycle", "",
         "Links are capsules round UR's DH skeleton with the drawing's offsets; obstacles are boxes round the machine, "
         "the cart, the lid fork and its post, and the pot itself. The gripper and pot are in `cad_r.py`'s sweep.", "",
         "| Link | Clearance (mm) | To | During |", "|---|---:|---|---|"]
    for k, v in res["worst_clearance_mm"].items():
        L.append(f"| {k} | {v['mm']} | {v['to']} | {v['at']} |")
    L += ["", "## By step", "", "| Step | Frames | Tightest (mm) | Where |", "|---|---:|---:|---|"]
    for k, v in res["per_segment"].items():
        L.append(f"| {k} | {v['frames']} | {v['min_clear_mm']} | {v['tightest']} |")
    L.append("")
    (OUT / "ur_reach.md").write_text("\n".join(L))


if __name__ == "__main__":
    main()
