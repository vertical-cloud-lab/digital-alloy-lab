"""The powder station's UR3e, checked pose by pose (decisions.md item 17, modules.md section 3.1): a first layout of the argon
glovebox, every grasp of the station's 15 steps solved with the UR3e's closed-form IK (ur_arm.py, byu-vcl PR 318's, the same
module the printer's robot jobs use), each solution checked for collisions with the box, its fixtures and the arm itself's
pedestal (FCL on the UR's own link meshes and the 2F-85's), and for the static joint torques with the part it holds.

What this is and is not. It is a reach, clearance and torque check of the poses: where the gripper has to be to take hold
of each thing, and the approach 60 mm back from it. It is not a motion plan: the paths between poses are not searched (the
printer's jobs in ops.py are), the cradle, slide and doser are boxes, and the layout is the first one that passes, not an
optimized one. The parts' sizes and masses are this folder's model (the reservoir, the bin) or PR 331's pot, and estimates
where marked.

UR3e: 3 kg payload, 500 mm reach; joint torque maxima 54, 54, 28, 9, 9, 9 N m (joint sizes 2, 2, 1, 0, 0, 0: Universal
Robots, "Max joint torques (CB3 and e-Series)", read 2026-12-09: the values are the joint's own, "you cannot use the full
value in your application", so a pose passes at up to 80 %). Link masses and centers of mass: UR's "DH parameters for
calculations of kinematics and dynamics", UR3e column. The gripper, its coupling and the wrist camera count as 1.3 kg at
the flange, as cell.py does for the printer's arm.

Run (from the repo root): UR_ARM_CACHE=/tmp/robot/ur_arm_cache python desktop-lpbf/analysis/robot/station_reach.py [--png]
Writes analysis/out/robot/station_reach.json and .md (and, with --png, station_reach.png).
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import fcl
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "out" / "robot"
sys.path.insert(0, str(HERE))
import ur_arm  # noqa: E402

MODEL = "ur3e"
UR3E = dict(payload_kg=3.0, reach_mm=500.0, tau_max=(54.0, 54.0, 28.0, 9.0, 9.0, 9.0), tau_ok=0.80,
            src="universal-robots.com/articles/ur/robot-care-maintenance/max-joint-torques-cb3-and-e-series/ (sizes 2, 2, 1, 0, 0, 0)")
UR3E_DYN = dict(m=[1.98, 3.4445, 1.437, 0.871, 0.805, 0.261], ua_com_offset=115.7)    # kg; mm along the upper arm's joint axis
TOOL_KG = 1.3
CLEAR_OK = 5.0          # mm: the arm and gripper at least this far from anything they are not holding or touching
BACK = 60.0             # mm: the approach pose, back along the approach axis

# ------------------------------------------------------------------------------------------------------------- the box
# Frame: the box's inside floor, at its center. x to the right (the antechamber's side), y to the back (away from the glove
# ports), z up. A common single glovebox's inside: 1200 x 760 x 900 mm (two glove ports at the front).
BOX = dict(x=1200.0, y=760.0, z=900.0)
BASE = (100.0, 150.0, 300.0)           # the UR3e's base on a pedestal (160 x 160 mm, 300 mm tall), back of center
BASE_YAW = 0.0

# Fixtures (name: center x, y, z of the box's middle, size dx, dy, dz). The cradle tips the pot over a grate into a light
# transfer cup on the deck, and the arm pours the cup into the doser's hopper: the pot, the grate and the doser no longer
# stack in one column, which put the pot's top out of the arm's reach in the first layout.
FIX = {
    "pedestal": ((100, 150, 150), (160, 160, 300)),
    # F1: the antechamber's inner port on the right wall (a Ø400 bore at z 420: its rim, as two bars), its slide tray inside
    "F1 port rim top": ((585, 0, 640), (30, 460, 40)), "F1 port rim bottom": ((585, 0, 200), (30, 460, 40)),
    "F1 tray": ((500, 0, 240), (180, 240, 20)),
    # F2: the tipping cradle; its V-clamp holds the pot upright (z 250-416: PR 331's 136 mm tube, the ferrule, clamp and cap)
    "F2 cradle frame": ((330, -60, 230), (140, 140, 40)),
    "F2 pot": ((330, -60, 333), (92, 92, 166)),
    "F2 V-clamp": ((330, -60, 300), (110, 110, 30)),
    # F3: the grate (the puck and liner stay on it) over the transfer cup on its stand
    "F3 grate": ((230, -60, 210), (100, 100, 20)),
    "F3 cup stand": ((230, -60, 35), (100, 100, 70)),
    "F3 transfer cup": ((230, -60, 120), (80, 80, 100)),
    # F4: the doser with its hopper on top; its outlet flap sends powder to the screens (left) or to a reservoir's funnel (right)
    "F4 hopper": ((135, -240, 400), (110, 110, 80)),
    "F4 doser": ((135, -240, 320), (150, 150, 80)),
    "F4 outlet funnel": ((215, -240, 235), (60, 60, 90)),
    # F5: the screen stack (No. 60 over No. 230, 3 in frames, ultrasonic ring) over the lot jar
    "F5 screens": ((55, -240, 235), (110, 110, 90)),
    # F6: the balance (0.01 g, >= 3 kg; a 300 x 220 pan at z 60): the lot jar's nest under the screens, the fill nest under the funnel
    "F6 balance": ((135, -240, 30), (300, 220, 60)),
    "F6 lot jar": ((55, -240, 115), (80, 80, 110)),
    "F6 reservoir": ((215, -240, 115), (70, 70, 110)),
    # F7: the reservoir nest with the NFC writer, in the open at the front left, where the lid and its screws are worked
    "F7 nest": ((-180, -200, 30), (140, 140, 60)),
    "F7 reservoir": ((-180, -200, 115), (70, 70, 110)),
    # F8: racks at the back left (caps and clamps, funnels, jars, the oversize jar, vials, the screwdriver's dock)
    "F8 rack shelf": ((-380, 220, 150), (400, 280, 20)),
    "F8 oversize jar": ((-260, 140, 215), (80, 80, 110)),
    "F8 screwdriver dock": ((-200, 290, 260), (60, 60, 200)),
    # F8 also holds the drying pan: its rest by the antechamber's inner door, where the bin is emptied into it
    "F8 drying-pan rest": ((470, 240, 190), (160, 120, 20)),
}

# Grasps: (step, what, TCP point, approach (the tool's z, into the part), the fingers' closing axis (tool x), the part's
# width between the pads (mm), payload kg, fixtures the gripper may touch here, freedom). Freedom says which other grasps of
# the same part are as good, and the check tries them nearest first when the nominal one fails:
#   "az": any turn about the vertical through the grasp point (a round part, or a nest whose direction is ours to choose);
#   "az60": the same, up to 60 deg either way (a flat tab, taken from roughly its free end);
#   "tilt": the approach turned about the closing axis, up to 45 deg (a tab, rim or handle that the fingers close across);
#   "": none (the screwdriver on a screw, the wing nut on its bolt).
D = -1.0
GRASPS = [
    (4, "wing nut on the pot's clamp (turned two turns by wrist 3 about the bolt's axis)", (290, -12, 386), (0, D, 0), (0, 0, 1), 20, 0.03,
     ("F2 pot", "F2 V-clamp"), ""),
    (4, "clamp half, lifted off sideways", (280, -60, 386), (1, 0, 0), (0, 0, 1), 12, 0.30, ("F2 pot", "F2 V-clamp"), "tilt"),
    (4, "the pot's cap (B27) by its rim", (290, -60, 416), (0, 0, D), (1, 0, 0), 6, 0.30, ("F2 pot",), "tilt"),
    (4, "cap and clamp onto the rack", (-330, 240, 200), (0, 0, D), (1, 0, 0), 6, 0.60, ("F8 rack shelf",), "az"),
    (6, "liner off the grate (across its Ø72 outside)", (230, -60, 256), (0, 0, D), (1, 0, 0), 72, 0.30, ("F3 grate",), "az"),
    (6, "puck off the grate (across its Ø70)", (230, -60, 228), (0, 0, D), (1, 0, 0), 70, 0.25, ("F3 grate",), "az"),
    (6, "liner back into the pot (pot upright again)", (330, -60, 450), (0, 0, D), (1, 0, 0), 72, 0.30, ("F2 pot",), "az"),
    (7, "transfer cup from under the grate (Ø80, from the side)", (190, -60, 140), (1, 0, 0), (0, 1, 0), 80, 0.60,
     ("F3 transfer cup", "F3 cup stand", "F3 grate"), "az"),
    (7, "cup tipped into the doser's hopper", (135, -180, 500), (0, D, 0), (1, 0, 0), 80, 0.60, ("F4 hopper",), "az"),
    (8, "the No. 60 screen (on top) by its tab, on the stack's left side, to tip into the oversize jar", (-5, -240, 262), (1, 0, 0), (0, 0, 1), 8, 0.35,
     ("F5 screens",), "az60"),
    (8, "the No. 230 screen by its tab, under the No. 60's on the stack's left side", (-5, -240, 222), (1, 0, 0), (0, 0, 1), 8, 0.35,
     ("F5 screens",), "az60"),
    (8, "the screen tipped over the oversize jar", (-260, 140, 340), (0, 0, D), (1, 0, 0), 8, 0.35, ("F8 oversize jar",), "az"),
    (9, "lot jar off the balance, from the side (Ø80 can)", (55, -195, 120), (0, D, 0), (1, 0, 0), 80, 0.80, ("F6 lot jar", "F6 balance"), "az"),
    (9, "lot jar into the cradle to blend (end over end)", (330, -60, 330), (0, 0, D), (1, 0, 0), 80, 0.80, ("F2 pot", "F2 V-clamp"), "az"),
    (10, "sample vial by its cap, into the antechamber's tray", (470, 80, 290), (0, 0, D), (1, 0, 0), 25, 0.05, ("F1 tray",), "az"),
    (11, "empty reservoir off the tray by its tab", (500, 60, 350), (0, 0, D), (0, 1, 0), 8, 0.35, ("F1 tray",), "tilt"),
    (11, "reservoir onto the nest F7, by its tab", (-180, -200, 180), (0, 0, D), (0, 1, 0), 8, 0.35, ("F7 reservoir", "F7 nest"), "az"),
    (11, "electric screwdriver from its dock (Ø40 grip)", (-200, 290, 375), (0, 0, D), (1, 0, 0), 40, 0.55, ("F8 screwdriver dock",), "az"),
    (11, "lid screw, driven from above with the screwdriver (its bit 195 mm below the grip)", (-180, -175, 365), (0, 0, D), (1, 0, 0), 40, 0.55,
     ("F7 reservoir",), "az"),
    (11, "lid off and onto the rack", (-180, -200, 175), (0, 0, D), (1, 0, 0), 8, 0.05, ("F7 reservoir",), "az"),
    (11, "reservoir onto the fill nest under the doser's funnel, by its tab (the nest turned to suit)", (215, -170, 156), (0, D, 0), (0, 0, 1), 8,
     0.35, ("F6 reservoir", "F6 balance", "F4 outlet funnel"), "az"),
    (11, "filled reservoir (L, 251 g) back to the tray", (500, 60, 350), (0, 0, D), (0, 1, 0), 8, 0.85, ("F1 tray",), "tilt"),
    (14, "overflow bin by its grip block, off the tray", (500, 40, 360), (0, 0, D), (1, 0, 0), 30, 1.00, ("F1 tray",), "tilt"),
    (14, "bin held upside down over the drying pan on its rest, to empty it", (470, 240, 330), (1, 0, 0), (0, 0, 1), 30, 1.00, (), "az"),
    (14, "drying pan by its handle, off its rest and into the antechamber", (470, 185, 215), (0, 0, D), (0, 1, 0), 10, 1.00, ("F8 drying-pan rest",),
     "tilt"),
    (15, "pan tipped over the grate", (230, -10, 330), (1, 0, 0), (0, 0, 1), 10, 1.00, ("F3 grate",), "az"),
]


def candidates(a, fx, free):
    """the nominal grasp first, then the others its freedom allows, nearest first: (label, approach, closing axis)"""
    a, fx = np.asarray(a, float), np.asarray(fx, float)
    out = [("as drawn", a, fx)]
    if "az" in free:
        lim = 60 if "az60" in free else 180
        for deg in sorted(range(-lim, lim + 1, 15), key=abs)[1:]:
            R = _rz(math.radians(deg))[:3, :3]
            out.append((f"turned {deg:+d} deg about the vertical", R @ a, R @ fx))
    if "tilt" in free:
        k = fx / np.linalg.norm(fx)
        for deg in sorted(range(-45, 46, 15), key=abs)[1:]:
            t = math.radians(deg)
            Rk = np.cos(t) * np.eye(3) + np.sin(t) * np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]) + (1 - np.cos(t)) * np.outer(k, k)
            out.append((f"approach tilted {deg:+d} deg about the closing axis", Rk @ a, fx))
    return out


# ----------------------------------------------------------------------------------------------------- geometry helpers
def _merge(parts):
    vs, fs, n = [], [], 0
    for v, f in parts:
        vs.append(v)
        fs.append(f + n)
        n += len(v)
    return np.vstack(vs), np.vstack(fs)


def _vf(mesh):
    m = mesh.triangulate().clean()
    return np.asarray(m.points, float), np.asarray(m.faces).reshape(-1, 4)[:, 1:].astype(np.int32)


def _bvh(v, f):
    g = fcl.BVHModel()
    g.beginModel(len(v), len(f))
    g.addSubModel(np.ascontiguousarray(v, float), np.ascontiguousarray(f, np.int32))
    g.endModel()
    return g


def _T(R=np.eye(3), t=(0, 0, 0)):
    M = np.eye(4)
    M[:3, :3], M[:3, 3] = R, t
    return M


def _rz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def pose(p, a, fx):
    z = np.asarray(a, float) / np.linalg.norm(a)
    x = np.asarray(fx, float) - (np.asarray(fx, float) @ z) * z
    x /= np.linalg.norm(x)
    return _T(np.c_[x, np.cross(z, x), z], p)


def pad_gap(close):
    """the gap between the two pads (mm): 85 open, about 1 closed. The left finger is on the gripper's +x"""
    G = ur_arm.gripper_fk(close)
    xl = (G["left_finger_tip"] @ np.array([-25.26, 0, 31.9, 1.0]))[0]
    xr = (G["right_finger_tip"] @ np.array([25.26, 0, 31.9, 1.0]))[0]
    return float(abs(xl - xr))


def close_for(width):
    lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if pad_gap(mid) > width else (lo, mid)
    return lo


# ------------------------------------------------------------------------------------------------------------- the arm
class Station:
    def __init__(self):
        self.base = _T(_rz(math.radians(BASE_YAW)), BASE)
        self.links, self.sph = {}, {}                  # sph: each mesh's bounding sphere (local centre, radius) for pruning
        for k, lst in ur_arm.arm_meshes(MODEL).items():
            v, f = _merge([_vf(m) for m, _, _ in lst])
            self.links[k] = fcl.CollisionObject(_bvh(v, f), fcl.Transform())
            c0 = (v.min(0) + v.max(0)) / 2
            self.sph[("arm", k)] = (c0, float(np.max(np.linalg.norm(v - c0, axis=1))))
        self.grip = {}
        for k, lst in ur_arm.gripper_meshes().items():
            v, f = _merge([_vf(m) for m, _, _ in lst])
            self.grip[k] = fcl.CollisionObject(_bvh(v, f), fcl.Transform())
            c0 = (v.min(0) + v.max(0)) / 2
            self.sph[("grip", k)] = (c0, float(np.max(np.linalg.norm(v - c0, axis=1))))
        self.env, self.boxes = {}, {}
        for n, (c, s) in FIX.items():
            self.env[n] = fcl.CollisionObject(fcl.Box(*s), fcl.Transform(np.eye(3), np.asarray(c, float)))
            self.boxes[n] = (np.asarray(c, float), np.asarray(s, float) / 2)
        hx, hy, hz = BOX["x"] / 2, BOX["y"] / 2, BOX["z"]
        walls = {"wall left": ((-hx - 10, 0, hz / 2), (20, 2 * hy, hz)), "wall right": ((hx + 10, 0, hz / 2), (20, 2 * hy, hz)),
                 "wall front (glove ports)": ((0, -hy - 10, hz / 2), (2 * hx, 20, hz)), "wall back": ((0, hy + 10, hz / 2), (2 * hx, 20, hz)),
                 "floor": ((0, 0, -10), (2 * hx, 2 * hy, 20)), "ceiling": ((0, 0, hz + 10), (2 * hx, 2 * hy, 20))}
        for n, (c, s) in walls.items():
            self.env[n] = fcl.CollisionObject(fcl.Box(*s), fcl.Transform(np.eye(3), np.asarray(c, float)))
            self.boxes[n] = (np.asarray(c, float), np.asarray(s, float) / 2)
        self.wc = {}

    def place(self, q, close):
        F = ur_arm.fk(MODEL, q)
        W = {k: self.base @ F[k] for k in F}
        for k, o in self.links.items():
            o.setTransform(fcl.Transform(W[k][:3, :3], W[k][:3, 3]))
            self.wc[("arm", k)] = W[k][:3, :3] @ self.sph[("arm", k)][0] + W[k][:3, 3]
        G = ur_arm.gripper_fk(close)
        for k, o in self.grip.items():
            M = W["tool0"] @ G.get(k, np.eye(4))
            o.setTransform(fcl.Transform(M[:3, :3], M[:3, 3]))
            self.wc[("grip", k)] = M[:3, :3] @ self.sph[("grip", k)][0] + M[:3, 3]
        return W

    def _lower(self, key, n):
        """a lower bound on the distance from a placed mesh to an environment box: its bounding sphere to the box"""
        c, h = self.boxes[n]
        d = np.maximum(np.abs(self.wc[key] - c) - h, 0.0)
        return float(np.linalg.norm(d)) - self.sph[key][1]

    def clearance(self, ignore_for_grip=()):
        worst = [(1e9, "", ""), (1e9, "", "")]           # (mm, robot part, what) for the arm's links, then the gripper
        for k, o in self.links.items():
            for n, e in self.env.items():
                if k == "base" and n in ("pedestal", "floor"):
                    continue                                 # the base stands on the pedestal
                if self._lower(("arm", k), n) >= min(worst[0][0], 200.0):
                    continue                                 # farther than the closest pair so far (or 200 mm): no exact distance needed
                d = fcl.distance(o, e, fcl.DistanceRequest(), fcl.DistanceResult())
                if d < worst[0][0]:
                    worst[0] = (d, k, n)
        for k, o in self.grip.items():
            for n, e in self.env.items():
                if n in ignore_for_grip or self._lower(("grip", k), n) >= min(worst[1][0], 200.0):
                    continue
                d = fcl.distance(o, e, fcl.DistanceRequest(), fcl.DistanceResult())
                if d < worst[1][0]:
                    worst[1] = (d, k, n)
        return [w if w[0] < 1e8 else (200.0, "", "nothing within 200 mm") for w in worst]

    def torques(self, W, payload_kg, tcp_mm):
        """Static joint torques (N m) against gravity: cell.static_torques with the UR3e's masses."""
        g = np.array([0.0, 0.0, -9.81])
        o = {k: W[k][:3, 3] for k in W}
        z_ua = W["upper_arm"][:3, 2]
        coms = [o["shoulder"], (o["upper_arm"] + o["forearm"]) / 2 + UR3E_DYN["ua_com_offset"] * z_ua,
                (o["forearm"] + o["wrist1"]) / 2, o["wrist1"], o["wrist2"], o["wrist3"]]
        tcp = (W["tool0"] @ np.array([0, 0, tcp_mm, 1.0]))[:3]
        loads = [(i, coms[i], UR3E_DYN["m"][i] * g) for i in range(6)]
        loads += [(6, o["tool0"], TOOL_KG * g), (6, tcp, payload_kg * g)]
        names = ["shoulder", "upper_arm", "forearm", "wrist1", "wrist2", "wrist3"]
        tau = np.zeros(6)
        for j in range(6):
            oj, zj = W[names[j]][:3, 3], W[names[j]][:3, 2]
            for i, r, Fv in loads:
                if i >= j:
                    tau[j] += float(zj @ np.cross((np.asarray(r) - oj) / 1000.0, Fv))
        return -tau

    def solve(self, T_world, close, payload, ignore, seed=None):
        """Every closed-form solution, polished; the best that is clear and within torque, else the best there is."""
        tcp = ur_arm.tcp_mm(close)
        T_base = np.linalg.inv(self.base) @ T_world
        off = np.eye(4)
        off[2, 3] = -tcp
        T06 = T_base @ off
        sols = ur_arm._ik_analytic(MODEL, T06, q6_free=0.0)
        out = []
        for s in sols:
            q = ur_arm._polish(MODEL, s, T06)
            e = ur_arm._pose_err(ur_arm.fk(MODEL, q)["tool0"], T06)
            if np.linalg.norm(e[:3]) > 0.01 or np.linalg.norm(e[3:]) > 1e-5:
                continue
            q = ur_arm._wrap_near(q, np.zeros(6) if seed is None else seed)
            if np.any(np.abs(q) > ur_arm._LIMIT + 1e-9):
                continue
            W = self.place(q, close)
            (da, la, na), (dg, lg, ng) = self.clearance(ignore)
            tau = self.torques(W, payload, tcp)
            pct = np.abs(tau) / np.array(UR3E["tau_max"])
            j = int(np.argmax(pct))
            ok = bool(da >= CLEAR_OK and dg >= CLEAR_OK and pct[j] <= UR3E["tau_ok"])
            jump = 0.0 if seed is None else float(np.max(np.abs(q - seed)))
            out.append(dict(q=q, ok=ok, arm_mm=round(float(da), 1), arm_pair=f"{la} / {na}", grip_mm=round(float(dg), 1),
                            grip_pair=f"{lg} / {ng}", torque_pct=round(100 * float(pct[j]), 1),
                            torque_joint=["base", "shoulder", "elbow", "wrist 1", "wrist 2", "wrist 3"][j],
                            tau=np.round(tau, 2).tolist(), jump=jump))
        if not out:
            return None
        if seed is not None:                                  # the approach: stay on the grasp's branch
            return min(out, key=lambda r: (not r["ok"], r["jump"]))
        return max(out, key=lambda r: (r["ok"], min(r["arm_mm"], r["grip_mm"]), -r["torque_pct"]))


def main(argv):
    st = Station()
    rows = []
    for step, what, p, a, fx, width, kg, ignore, free in GRASPS:
        close = close_for(min(width + 1.0, 84.0))
        best = None
        for label, a_, fx_ in candidates(a, fx, free):
            T = pose(p, a_, fx_)
            g = st.solve(T, close, kg, ignore)
            Tb = T.copy()
            Tb[:3, 3] -= BACK * (T[:3, 2])                    # the approach pose, 60 mm back along the tool's axis
            ap = st.solve(Tb, 0.0, 0.0, ignore, seed=None if g is None else g["q"])   # fingers open, nothing held yet
            ok = bool(g and g["ok"] and ap and ap["ok"])
            score = (ok, min(g["arm_mm"], g["grip_mm"], ap["arm_mm"] if ap else -9, ap["grip_mm"] if ap else -9) if g else -99)
            if best is None or score > best[0]:
                best = (score, label, a_, fx_, g, ap)
            if ok:
                break
        _, label, a_, fx_, g, ap = best
        r = dict(step=step, what=what, tcp=list(p), approach=np.round(a_, 3).tolist(), closing_axis=np.round(fx_, 3).tolist(), grasp_used=label,
                 freedom=free, width_mm=width, payload_kg=kg, reach=bool(g), ok=bool(g and g["ok"] and ap and ap["ok"]))
        if g:
            r.update(grasp={k: v for k, v in g.items() if k != "q"}, q_deg=np.round(np.degrees(g["q"]), 1).tolist())
        if ap:
            r.update(approach_pose={k: v for k, v in ap.items() if k != "q"})
        r["reach_mm"] = round(float(np.linalg.norm(np.asarray(p, float) - np.asarray(BASE) - np.array([0, 0, 151.85]))), 1)
        rows.append(r)
        print(f"step {step:2d} {'PASS' if r['ok'] else 'FAIL'} {what[:50]:50s} [{label[:34]}] "
              + (f"arm {g['arm_mm']:6.1f} ({g['arm_pair']}), grip {g['grip_mm']:6.1f} ({g['grip_pair']}), {g['torque_pct']:5.1f} % {g['torque_joint']}"
                 if g else "out of reach")
              + (f" | approach arm {ap['arm_mm']:.1f} grip {ap['grip_mm']:.1f}" if ap else " | approach out of reach"), flush=True)
    n_ok = sum(r["ok"] for r in rows)
    res = dict(model=MODEL, ur3e=UR3E, tool_kg=TOOL_KG, clear_ok_mm=CLEAR_OK, approach_back_mm=BACK, box_mm=BOX, base=BASE,
               fixtures={k: dict(center=list(c), size=list(s)) for k, (c, s) in FIX.items()}, rows=rows,
               summary=dict(poses=len(rows), passed=n_ok))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "station_reach.json").write_text(json.dumps(res, indent=1))
    L = ["# The powder station's UR3e: reach, clearance and torque at every grasp (`analysis/robot/station_reach.py`)", "",
         f"A first layout of the argon glovebox of [`modules.md`](../../../modules.md) §3.1 (decisions.md item 17): inside "
         f"{BOX['x']:.0f} x {BOX['y']:.0f} x {BOX['z']:.0f} mm, the UR3e's base on a {BASE[2]:.0f} mm pedestal at "
         f"({BASE[0]:.0f}, {BASE[1]:.0f}). Each grasp is solved with the UR3e's closed-form IK (all eight branches), and the "
         f"branch kept is the one that is clear by at least {CLEAR_OK:.0f} mm (the arm's links from everything; the gripper from "
         f"everything but what it holds) and within {100 * UR3E['tau_ok']:.0f} % of each joint's torque maximum "
         f"({', '.join(f'{t:g}' for t in UR3E['tau_max'])} N m, Universal Robots) with the part, the gripper and its camera "
         f"({TOOL_KG} kg). The approach pose {BACK:.0f} mm back along the tool's axis is solved on the same branch. Poses, not "
         "paths: the motions between them are not planned.", "",
         f"**{n_ok} of {len(rows)} poses pass.**", "",
         "| Step | Grasp | Grasp used | Payload (kg) | Result | Arm clearance (mm), pair | Gripper clearance (mm), pair | Peak torque | Approach clear (arm / gripper, mm) |",
         "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        g, ap = r.get("grasp"), r.get("approach_pose")
        L.append(f"| {r['step']} | {r['what']} | {r['grasp_used']} | {r['payload_kg']} | {'**pass**' if r['ok'] else '**fail**'} | "
                 + (f"{g['arm_mm']}, {g['arm_pair']} | {g['grip_mm']}, {g['grip_pair']} | {g['torque_pct']} % {g['torque_joint']} | "
                    if g else "out of reach | | | ")
                 + (f"{ap['arm_mm']} / {ap['grip_mm']} |" if ap else "out of reach |"))
    L += ["", "Fixtures (center and size, mm):", "", "| Fixture | Center (x, y, z) | Size (x, y, z) |", "|---|---|---|"]
    L += [f"| {k} | {', '.join(f'{v:g}' for v in c)} | {', '.join(f'{v:g}' for v in s)} |" for k, (c, s) in FIX.items()]
    (OUT / "station_reach.md").write_text("\n".join(L) + "\n")
    print(f"{n_ok} of {len(rows)} poses pass")
    if "--png" in argv:
        render(st, rows)
    return 0 if n_ok == len(rows) else 1


def render(st, rows, picks=(0, 8, 18, 23)):
    """Four of the poses, 2 x 2, offscreen: the arm in gray, the fixtures as their boxes, the grasp point in orange."""
    import textwrap
    import pyvista as pv
    pv.OFF_SCREEN = True
    pl = pv.Plotter(off_screen=True, window_size=(1600, 1200), shape=(2, 2), border=False)
    meshes = ur_arm.arm_meshes(MODEL)
    gm = ur_arm.gripper_meshes()
    for col, i in enumerate(picks):
        pl.subplot(col // 2, col % 2)
        pl.set_background("#f4f5f6")
        r = rows[i]
        for n, (c, s) in FIX.items():
            b = pv.Box(bounds=(c[0] - s[0] / 2, c[0] + s[0] / 2, c[1] - s[1] / 2, c[1] + s[1] / 2,
                               c[2] - s[2] / 2, c[2] + s[2] / 2))
            color = "#9fb3c8" if n.startswith("F2 pot") else ("#d8dce0" if n == "pedestal" else "#b9c0c7")
            pl.add_mesh(b, color=color, opacity=0.35 if "rim" in n else 1.0, smooth_shading=False)
        hx, hy = BOX["x"] / 2, BOX["y"] / 2
        pl.add_mesh(pv.Box(bounds=(-hx, hx, -hy, hy, 0, BOX["z"])).extract_feature_edges(), color="#777777")
        if "q_deg" in r:
            q = np.radians(r["q_deg"])
            F = ur_arm.fk(MODEL, q)
            for k, lst in meshes.items():
                for m, _rgb, _ in lst:
                    pl.add_mesh(m.transform(st.base @ F[k], inplace=False), color="#8f9aa5", smooth_shading=True)
            close = close_for(min(r["width_mm"] + 1.0, 84.0))
            G = ur_arm.gripper_fk(close)
            for k, lst in gm.items():
                for m, _rgb, _ in lst:
                    pl.add_mesh(m.transform(st.base @ F["tool0"] @ G.get(k, np.eye(4)), inplace=False),
                                color="#3a3f46", smooth_shading=True)
        pl.add_mesh(pv.Sphere(radius=12.0, center=r["tcp"]), color="#e07b00")
        title = textwrap.fill(f"Step {r['step']}: {r['what']}", 60)
        pl.add_text(title, font_size=10, color="#222222", position="upper_left")
        pl.camera_position = [(1100.0, -1900.0, 1350.0), (60.0, -20.0, 260.0), (0, 0, 1)]
        pl.camera.view_angle = 30.0
    pl.screenshot(str(OUT / "station_reach.png"))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
