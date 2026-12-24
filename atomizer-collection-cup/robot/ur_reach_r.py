"""UR10e reach, clearance and joint torques along the whole cup cycle, with the arm bolted down in CB 154.

    python robot/ur_reach_r.py           # writes robot/out/ur_reach.{json,md} and robot/out/ur_path.json
    python robot/ur_reach_r.py --short   # the same for the 160 mm case (ur_reach_short.*, ur_path_short.json)

The arm: UR's DH table for the UR10e (params_r.UR); link masses from UR's ROS 2 description
(config/ur10e/physical_parameters.yaml: 7.369, 13.051, 3.989, 2.1, 1.98, 0.615 kg), centers of mass placed along the
links as there (upper arm 38 % of the way to the elbow, forearm 58 % to the wrist). The physical offsets of the
links from the DH plane (upper arm 176 mm, forearm 39 mm, wrist 1 at 174 mm) are from UR's drawing, rounded. The
tooling and pot: cad_r.py's gripper envelope and handcalcs_r.py's payload.

The base and the cycle come from fixed_base_r.py (its recommended candidate, out/fixed_base.json): remove = tool in,
up, close; unlock (45 -> 0 deg); drop; slide out under the raised lid station; rise into the lid; lock it (0 -> 45
deg); out of the station; carry to the pot stand's 'full' nest; let go. Refit = the clean pot from the 'clean' nest,
carried to the lane in front of the station, slid in under it to the cone, raised and locked; let go.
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


BASE_T = Tr(*(np.array(R.PEDESTAL["base"]) / 1000.0))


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
def main(short=False):
    """The cup cycle at the recommended fixed base (fixed_base_r's study, out/fixed_base.json): every frame's joints,
    each link's clearance, the static joint torques, and the path for render_r.py's animation."""
    import fixed_base_r as F
    global BASE_T
    fb = json.loads((OUT / "fixed_base.json").read_text())
    key = fb["recommended"]
    cr = next(c for c in fb["candidates"] if c["key"] == key)
    c = F.make(next(c for c in F.CANDIDATES if c["key"] == key), cr["h_mm"])
    hc = json.loads((OUT / "handcalcs_r.json").read_text())
    frames = F.cup_path(c, short=short)
    bx, own = F.cell_boxes(c, lid_in_station=True, obstacle=short)
    (ok, smooth, _), sol, steps = F.solve(c, frames, bx, own)
    BASE_T = F.base_T(c)
    rows, worst_cl, tau_max, reach_max = [], {}, [0.0] * 6, 0.0
    for fr, (q, ep, eo) in zip(frames, sol):
        cl = F.clearance(q, fr, bx, own)
        m, cog = F.payload(fr, hc)
        tau = torques(q, m, cog)
        Ts = fk(q)
        reach_max = max(reach_max, float(np.linalg.norm(Ts[3][:3, 3] - Ts[1][:3, 3])))   # shoulder to wrist 1
        for k, v in cl.items():
            if k not in worst_cl or v[0] < worst_cl[k][0]:
                worst_cl[k] = (v[0], v[1], fr["seg"])
        tau_max = [max(a, abs(b)) for a, b in zip(tau_max, tau)]
        t = min(cl.items(), key=lambda kv: kv[1][0])
        rows.append(dict(seg=fr["seg"], phase=fr["phase"], q_deg=[round(math.degrees(x), 2) for x in q],
                         ik_err_mm=round(ep * 1000, 3), min_clear_mm=round(t[1][0] * 1000, 1),
                         tightest=f"{t[0]} to {t[1][1]}", tau_Nm=[round(x, 1) for x in tau]))
    pay = hc["payload"]["cases"]["1.6 kg (a heavy charge)"]
    res = dict(candidate=key, name=c["name"], base_mm=list(c["base"]), h_mm=c["h"], short_case=short,
               stand_full_mm=list(c["stand_full"]), stand_clean_mm=list(c["stand_clean"]),
               payload_kg=pay["total_kg"], frames=len(rows), all_solved=bool(ok), smooth=bool(smooth),
               ik_max_err_mm=max(r["ik_err_mm"] for r in rows), max_joint_step_deg=round(max(steps), 2),
               reach_shoulder_to_wrist_max_m=round(reach_max, 3), reach_limit_m=round(abs(UR["a2"]) + abs(UR["a3"]), 3),
               worst_clearance_mm={k: dict(mm=round(v[0] * 1000, 1), to=v[1], at=v[2]) for k, v in worst_cl.items()},
               max_static_torque_Nm=[round(t, 1) for t in tau_max], rated_torque_Nm=list(UR["torque_Nm"]),
               torque_use_pct=[round(100 * t / r, 0) for t, r in zip(tau_max, UR["torque_Nm"])], per_segment={})
    for r in rows:
        s_ = res["per_segment"].setdefault(f"{r['phase']}: {r['seg']}", dict(frames=0, min_clear_mm=1e9, tightest=""))
        s_["frames"] += 1
        if r["min_clear_mm"] < s_["min_clear_mm"]:
            s_["min_clear_mm"], s_["tightest"] = r["min_clear_mm"], r["tightest"]
    OUT.mkdir(exist_ok=True)
    tag = "_short" if short else ""
    (OUT / f"ur_reach{tag}.json").write_text(json.dumps(res, indent=1))
    (OUT / f"ur_path{tag}.json").write_text(json.dumps(dict(base_mm=list(c["base"]), mount=c["mount"],
                                                            base_T=np.asarray(BASE_T).round(6).tolist(),
                                                            stand_full=list(c["stand_full"]),
                                                            stand_clean=list(c["stand_clean"]),
                                                            stand_center=list(F.stand_nests(c)["center"]),
                                                            stand_deg=c["stand_deg"], nest_z=c["nest_z"],
                                                            frames=frames, q_deg=[r["q_deg"] for r in rows]),
                                                       indent=0))
    write_md(res, tag)
    print(json.dumps({k: v for k, v in res.items() if k != "per_segment"}, indent=1))
    return res


def write_md(res, tag=""):
    L = ["# UR10e reach, clearance and joint torques at the fixed base" + (" (160 mm case)" if tag else ""), "",
         "Written by `robot/ur_reach_r.py` from the base `robot/fixed_base_r.py` recommends "
         f"(`out/fixed_base.md`): **{res['name']}**, its base flange at {[round(v) for v in res['base_mm']]} mm "
         f"(machine frame), {res['h_mm']:.0f} mm above the floor. Payload while carrying: {res['payload_kg']} kg (the "
         "pot with a 1.6 kg charge, fingertips, 2F-85, camera, tool changer), plus the 0.5 kg lid once it is on.", "",
         f"- {res['frames']} frames, " + ("every one solved" if res["all_solved"] else "**not all solved**") +
         f" (largest IK error {res['ik_max_err_mm']} mm); the largest joint step between frames is "
         f"{res['max_joint_step_deg']}°" + (", so the path has no flips." if res["smooth"] else "."),
         f"- Shoulder to wrist 1, in the arm's plane: at most {res['reach_shoulder_to_wrist_max_m']} m of the "
         f"{res['reach_limit_m']} m the upper arm and forearm give "
         f"({100 * res['reach_shoulder_to_wrist_max_m'] / res['reach_limit_m']:.0f} %).",
         "- Static joint torques (gravity, links and payload), the most along the path, against UR's ratings:", "",
         "| Joint | Base | Shoulder | Elbow | Wrist 1 | Wrist 2 | Wrist 3 |", "|---|---:|---:|---:|---:|---:|---:|",
         "| Most (N m) | " + " | ".join(str(x) for x in res["max_static_torque_Nm"]) + " |",
         "| Rated (N m) | " + " | ".join(str(x) for x in res["rated_torque_Nm"]) + " |",
         "| Use (%) | " + " | ".join(f"{x:.0f}" for x in res["torque_use_pct"]) + " |", "",
         "## Smallest clearance of each link along the cycle", "",
         "Links are capsules round UR's DH skeleton with the drawing's offsets; obstacles are boxes round the machine "
         "(the parts near the cone from the CAD, the rest from `params_r.ROOM`'s estimates), the lid station with a "
         "lid in it, the pot stand, the pedestal, and the pot itself" + (
             f" (here also the 160 mm case's low obstacle, {R.LID_STATION['short_obstacle'][1]:.0f} mm tall from "
             f"y = {R.LID_STATION['short_obstacle'][0]:.0f} forward)" if res["short_case"] else "") +
         ". The gripper and pot are in `cad_r.py`'s sweeps.",
         "", "| Link | Clearance (mm) | To | During |", "|---|---:|---|---|"]
    for k, v in res["worst_clearance_mm"].items():
        L.append(f"| {k} | {v['mm']} | {v['to']} | {v['at']} |")
    L += ["", "## By step", "", "| Step | Frames | Tightest (mm) | Where |", "|---|---:|---:|---|"]
    for k, v in res["per_segment"].items():
        L.append(f"| {k} | {v['frames']} | {v['min_clear_mm']} | {v['tightest']} |")
    L.append("")
    (OUT / f"ur_reach{tag}.md").write_text("\n".join(L))


if __name__ == "__main__":
    main(short="--short" in sys.argv)
