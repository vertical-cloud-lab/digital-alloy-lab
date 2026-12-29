"""The video's storyboard: every frame's state (the arm's joints, where the pots, the clamp and the cap are, the
cameras, the captions), built step by step.

The arm moves only along the path robot/catalog/clamp_ur.py solved for its chosen option (dixon_L2: the Dixon
toggle clamp, hinge at the back, the pot out to the left), from out/clamp_ur_path.json: the lever (open 0-110 deg,
unhook 0-8 mm, swing the free half 0-95 deg), the pot (reach in, grip, slide 160 mm, lift 100 mm) and the carry to the
stand's nest. Between its frames each video frame is solved with ur_reach_r.ik from the last, so the tool stays on
the run's tool frames and the arm on its branch (it lands on the run's joint angles at every frame, to 0.01 deg).

What that path doesn't cover is not animated as if it worked:
- the run solved its three segments on different arm configurations (the elbow flips between the lever and the pot,
  and again between the lift and the carry), and not the moves between them: shown as a cross-fade between the two
  poses, badged "NOT WORKED OUT YET";
- capping the full pot (the README's second cap, gasket and toggle; no arm path for it) and putting the clean pot where
  the full one was set down (the run's refit is its frames backward, from that nest): a person's steps, "BY HAND".
"""

import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scene_v as S  # noqa: E402

FPS = 30
K = S.K
I4 = np.eye(4)
PATH = S.CAT / "out" / "clamp_ur_path.json"
OPTION = "dixon_L2"
TILT = 45.0        # the lever's approach tilt clamp_ur chose for dixon_L2 (out/clamp_ur.md); its joint angles confirm it


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def lerp_T(A, B, t):
    """Translation-only blend (the pots and the clamp only translate in this storyboard, or turn about z)."""
    C = A.copy()
    C[:3, 3] = lerp(A[:3, 3], B[:3, 3], t)
    return C


# --------------------------------------------------------------------------------------------- cameras
WIDE = dict(pos=np.array([1450.0, -3350.0, 1650.0]), focal=np.array([-540.0, -540.0, 40.0]), angle=30.0)
DIR_CONE = np.array([0.62, -0.70, 0.36])      # at the cone: from the operator's right, clear of the arm
DIR_STAND = np.array([-0.45, -0.80, 0.40])    # at the stand: from its front left, clear of the pedestal


def close_dir(focus):
    """The close-up's view direction, turning from the cone's to the stand's as the focus moves left."""
    t = min(max(float(focus[0]) / -1200.0, 0.0), 1.0)
    t = t * t * (3 - 2 * t)
    v = DIR_CONE * (1 - t) + DIR_STAND * t
    return v / np.linalg.norm(v)


def close_cam(focus, dist=700.0, angle=30.0):
    f = np.asarray(focus, float)
    return (f + dist * close_dir(f), f, angle)


# ------------------------------------------------------------------------------------------ the solved path
def CU():
    import clamp_ur
    return clamp_ur


def solved():
    """The run's solved path (joint angles in rad, lever states as (deg, mm, deg))."""
    import json
    d = json.loads(PATH.read_text())["options"][OPTION]
    return dict(states=np.array([fr["state"] for fr in d["lever"]["frames"]], float),
                q_lever=np.radians(d["lever"]["q_deg"]), q_pot=np.radians(d["pot"]["q_deg"]),
                q_carry=np.radians(d["carry"]["q_deg"]))


def tool_point(q):
    """The tool point (mm): the fingertips' center, TOOL_L along the flange's z."""
    T = S.flange_T(q)
    return T[:3, 3] + T[:3, 2] * CU().TOOL_L * 1000.0


def T_lever(state):
    """The tool frame (m) on the lever's tip for a clamp state, as clamp_ur.lever_frames."""
    cu = CU()
    return cu.lever_frames(cu.CLAMPS["dixon"], cu.LAYOUTS["L2"], TILT, [tuple(state)])[0]["T"]


def T_pot(p):
    """The tool frame (m) gripping the spool with the tool point at p (mm): the approach horizontal, from the arm's
    base, the fingers closing across it (clamp_ur.pot_frames' rule, and its carry's)."""
    cu = CU()
    b = cu.CAND["base"]
    a = cu.unit([p[0] - b[0], p[1] - b[1], 0.0])
    return cu.tool_T(np.asarray(p, float), a, [-a[1], a[0], 0.0])


def approach(p):
    cu = CU()
    b = cu.CAND["base"]
    return cu.unit([p[0] - b[0], p[1] - b[1], 0.0])


GAP_LEVER = 10.0   # the fingers' pads 2 x 7 mm round the lever's 8 mm tip (drawn)
GAP_OPEN = 85.0    # the 2F-85 fully open
GAP_POT = 72.2     # the pads on the spool's tube (76.2 mm), under its top flange


# ---------------------------------------------------------------------------------------------- builder
class Story:
    def __init__(self):
        c = S.cell()
        self.cell = c
        nests = S.stand_nests(c)
        self.yaw = S.nest_yaw()        # the clean pot waits turned as the carry sets the full one down
        self.nest_full = Tr(*nests["full"]) @ S.Rz(self.yaw)
        self.nest_clean = Tr(*nests["clean"]) @ S.Rz(self.yaw)
        self.state = dict(q=np.zeros(6), gap=GAP_LEVER, pot=I4.copy(), clean=self.nest_clean.copy(),
                          clamp=np.zeros(3), cap=None, cap_on=None, cap_rel=I4.copy(), hand_spec=None, hand=None,
                          caption="", why="", badge=None, step=None, close_title="Close-up: the upper clamp",
                          focus=np.array([-30.0, -30.0, K.Z_UPPER_JOINT - 20.0]), dist=700.0, callouts=[],
                          callouts_close=[],
                          grasps={}, held=[], contacts=[], label_spec=None)
        self.frames = []

    @staticmethod
    def _copy(st):
        return {k: (v.copy() if isinstance(v, np.ndarray) else (dict(v) if isinstance(v, dict) else
                                                                (list(v) if isinstance(v, list) else v)))
                for k, v in st.items()}

    def emit(self, n, fn=None):
        """n frames; fn(t, state) edits a copy of the state for t in (0, 1]."""
        base = self._copy(self.state)
        for i in range(n):
            st = self._copy(base)
            if fn is not None:
                fn((i + 1) / n, st)
            if st.get("cap_on"):
                st["cap"] = st[st["cap_on"]] @ st["cap_rel"]
            spec = st.get("hand_spec")
            st["hand"] = [(st[key] @ off, kind) for key, kind, off in spec] if spec else None
            lab = st.get("label_spec")             # close-up labels that follow the pots
            if lab:
                st["callouts_close"] = [((st[key] @ np.array([0.0, 0.0, z, 1.0]))[:3], d, txt) for key, z, d, txt in lab]
            self.frames.append(st)
        self.state = self._copy(self.frames[-1])
        for k in ("q2", "gap2", "xf"):
            self.state.pop(k, None)

    def hold(self, sec):
        self.emit(max(1, int(round(sec * FPS))))

    def text(self, caption, why="", badge=None, step=None, close_title=None):
        self.state.update(caption=caption, why=why, badge=badge, step=step)
        if close_title:
            self.state["close_title"] = close_title

    def move(self, sec, pot=None, clean=None, cap_rel=None, focus=None, gap=None, path=None, dist=None):
        """Things moved by a person (or the gripper's fingers): eased straight moves of the pots (translation), the
        cap onto its pot, the close-up's focus and the gripper's opening. path: [(key, [T, ...])] goes through
        waypoints instead."""
        s0 = self._copy(self.state)

        def fn(t, st):
            e = ease(t)
            for key, T in (("pot", pot), ("clean", clean), ("cap_rel", cap_rel)):
                if T is not None:
                    st[key] = lerp_T(s0[key], T, e)
            for key, wps in (path or []):
                pts = [s0[key]] + list(wps)
                d = np.array([0.0] + [np.linalg.norm(b[:3, 3] - a[:3, 3]) for a, b in zip(pts[:-1], pts[1:])])
                kn = np.cumsum(d) / max(d.sum(), 1e-9)
                k = min(max(int(np.searchsorted(kn, e, side="right")), 1), len(pts) - 1)
                u = (e - kn[k - 1]) / max(kn[k] - kn[k - 1], 1e-9)
                st[key] = lerp_T(pts[k - 1], pts[k], min(max(u, 0.0), 1.0))
            if focus is not None:
                st["focus"] = lerp(s0["focus"], np.asarray(focus, float), e)
            if gap is not None:
                st["gap"] = lerp(s0["gap"], gap, e)
            if dist is not None:
                st["dist"] = lerp(s0["dist"], dist, e)
        self.emit(max(1, int(round(sec * FPS))), fn)

    # ---- the arm: what it holds follows its flange
    def grasp(self, key):
        Tf = S.flange_T(self.state["q"])
        self.state["grasps"] = dict(self.state["grasps"], **{key: np.linalg.inv(Tf) @ self.state[key]})
        self.state["held"] = sorted(set(self.state["held"]) | {key})

    def release(self, key):
        g = dict(self.state["grasps"])
        g.pop(key, None)
        self.state["grasps"] = g
        self.state["held"] = [k for k in self.state["held"] if k != key]

    def _follow(self, st):
        Tf = S.flange_T(st["q"])
        for k, G in st.get("grasps", {}).items():
            st[k] = Tf @ G

    def track(self, T_fn, keys, sec, q_end=None, by_length=False, gap=None, focus=None, follow=None,
              extra=None):
        """Move the tool through a solved segment's frames: keys are each frame's parameter for T_fn (a clamp
        state, or a tool point in mm), interpolated piecewise linearly (evenly per frame, or by length); every video
        frame is solved with ur_reach_r.ik from the last. q_end: the run's joint angles at the last key, which the
        arm must land on. follow: 'tool' points the close-up at the tool point. extra(t, st, par)."""
        import ur_reach_r as U
        keys = [np.asarray(k, float) for k in keys]
        if by_length:
            d = np.array([0.0] + [np.linalg.norm(b - a) for a, b in zip(keys[:-1], keys[1:])])
            kn = np.cumsum(d) / max(d.sum(), 1e-9)
        else:
            kn = np.linspace(0.0, 1.0, len(keys))
        q_prev = [np.asarray(self.state["q"], float)]
        g0, f0 = self.state["gap"], np.asarray(self.state["focus"], float)

        def fn(t, st):
            e = ease(t)
            k = min(max(int(np.searchsorted(kn, e, side="right")), 1), len(keys) - 1)
            u = min(max((e - kn[k - 1]) / max(kn[k] - kn[k - 1], 1e-9), 0.0), 1.0)
            par = keys[k - 1] + (keys[k] - keys[k - 1]) * u
            q, ep, eo = U.ik(T_fn(par), q_prev[0], reg=0.05)
            if ep > 1e-4 or eo > 1e-4:
                raise RuntimeError(f"track: IK off by {ep * 1000:.2f} mm")
            if np.max(np.abs(q - q_prev[0])) > math.radians(12.0):
                raise RuntimeError(f"track: the arm jumped {np.degrees(np.max(np.abs(q - q_prev[0]))):.1f} deg")
            q_prev[0] = q
            st["q"] = q
            if gap is not None:
                st["gap"] = lerp(g0, gap, e)
            if focus is not None:
                st["focus"] = lerp(f0, np.asarray(focus, float), e)
            self._follow(st)
            if follow == "tool":
                st["focus"] = tool_point(q) + np.array([0.0, 0.0, -40.0])
            if extra is not None:
                extra(t, st, par)
        self.emit(max(2, int(round(sec * FPS))), fn)
        if q_end is not None:
            dev = float(np.degrees(np.max(np.abs(self.state["q"] - np.asarray(q_end)))))
            if dev > 0.5:
                raise RuntimeError(f"track: ended {dev:.2f} deg off the run's joint angles")
            self.state["q"] = np.asarray(q_end, float).copy()

    def xfade(self, q_to, sec, gap_to=None):
        """A change of the arm's configuration that no solved path covers: a cross-fade from the pose it is in to
        q_to, not a motion. What it holds stays put (the tool's pose is the same at both ends when it holds the
        pot; it holds nothing otherwise)."""
        q0, g0 = np.asarray(self.state["q"], float), self.state["gap"]
        q1, g1 = np.asarray(q_to, float), (g0 if gap_to is None else gap_to)
        if self.state["held"]:
            d = np.abs(S.flange_T(q0) - S.flange_T(q1)).max()
            if d > 0.05:
                raise RuntimeError(f"xfade while holding {self.state['held']}: the tool moves {d:.2f} mm")

        def fn(t, st):
            st["q"], st["gap"], st["q2"], st["gap2"], st["xf"] = q0, g0, q1, g1, ease(t)
        self.emit(max(2, int(round(sec * FPS))), fn)
        self.state["q"], self.state["gap"] = q1.copy(), g1
        if self.state["held"]:                      # the same tool pose: re-take the grasps on the new flange
            Tf = S.flange_T(q1)
            self.state["grasps"] = {k: np.linalg.inv(Tf) @ self.state[k] for k in self.state["grasps"]}


def Tr(x, y, z):
    return S.Tr(x, y, z)


def hands_on(st, key, side, top_z, mid_z, r):
    """Two of a person's hands on a pot (or a cap), from the side `side` (a unit vector in plan): one on top,
    reaching over from that side, palm down, and one on that side, palm in. Offsets in the object's frame."""
    side = np.array([side[0], side[1], 0.0]) / np.hypot(side[0], side[1])
    up = np.array([0.0, 0.0, 1.0])
    To = st[key]
    ax = To[:3, 3]

    def frame(o, x, z):
        T = np.eye(4)
        y = np.cross(z, x)
        T[:3, :3] = np.column_stack([x, y, z])
        T[:3, 3] = o
        return np.linalg.inv(To) @ T
    top = frame(ax + side * 25.0 + up * (top_z + 16.0), -up, -side)
    tang = np.cross(up, side)
    sidehand = frame(ax + side * (r + 15.0) + up * mid_z, -side, tang)
    return [(key, "one", top), (key, "one", sidehand)]


# ------------------------------------------------------------------------------------------------- build
def build():
    P = solved()
    states, ql, qp, qc = P["states"], P["q_lever"], P["q_pot"], P["q_carry"]
    sb = Story()
    zc = K.Z_UPPER_JOINT
    N = 7
    cu = CU()
    c = cu.CLAMPS["dixon"]
    # the reach-in: 80 and 40 mm out along the approach, solved from the grip's pose (the run solved these two frames
    # but didn't save their joint angles)
    import ur_reach_r as U
    p_grip = tool_point(qp[0])
    a0 = approach(p_grip)
    q_in = [qp[0]]
    for s_ in (40.0, 80.0):
        q_, ep, eo = U.ik(T_pot(p_grip - a0 * s_), q_in[-1], reg=0.05)
        assert ep < 1e-4 and eo < 1e-4
        q_in.append(q_)
    q_out80 = q_in[-1]
    pts_pot = [tool_point(q) for q in qp]
    pts_carry = [tool_point(q) for q in qc]
    sb.state["q"] = ql[0].copy()
    sb.state["clamp"] = states[0].copy()
    rest_clean = [("clean pot", "stand 0"), ("clean pot", "stand 2")]
    sb.state["contacts"] = [("full pot", "adapter"), ("full pot", "upper clamp")] + rest_clean

    # ---- opening card and orientation
    sb.state["panel"] = ("A fixed UR10e changes the catalog collection cup",
                         ["Simulation, not a recording.",
                          "The arm moves only along the path solved in robot/catalog/clamp_ur.py.",
                          "BY HAND: a person's step.  NOT WORKED OUT YET: no solved path."])
    sb.text("A fixed UR10e changes the collection pot", "Simulation: the arm moves only where its path is solved")
    sb.emit(int(4.5 * FPS), lambda t, st: st.update(panel_a=1.0 if t < 0.8 else 1.0 - (t - 0.8) / 0.2))
    sb.state["panel"] = None
    sb.state["callouts"] = [((-450.0, -1170.0, -40.0), (-30, 150), "UR10e on a pedestal"),
                            ((-1200.0, -1135.0, 12.0), (-20, 170), "pot stand"),
                            ((-20.0, -40.0, -140.0), (40, -170), "the cup")]
    kp = cu.clamp_points(c, cu.LAYOUTS["L2"], 0, 0, 0)
    sb.state["callouts_close"] = [((30.0, -47.0, zc + 12), (30, -150), "toggle clamp"),
                                  ((kp["tip"][0], kp["tip"][1], zc + 7), (-40, -120), "its lever"),
                                  ((-200.0, 40.0, K.Z_LOWEST - K.DROP), (-30, -70), "support plate"),
                                  ((-27.0, -27.0, -175.0), (-110, 90), "the pot"),
                                  ((60.0, 60.0, -160.0), (20, 150), "bracket")]
    sb.text("The pot hangs under the cone on a Dixon toggle clamp",
            "The fingers already straddle the clamp's lever")
    sb.hold(5.0)
    sb.state["callouts"], sb.state["callouts_close"] = [], []

    # ---- 1. open the clamp
    sb.text("Open the clamp: pull the lever over", "About 40 N at the lever's tip; the arm can push 170 N there",
            badge="arm", step=(1, N))
    sb.track(T_lever, states[0:9], 4.0, q_end=ql[8], focus=(-60.0, -60.0, zc - 25.0),
             extra=lambda t, st, par: st.update(clamp=par))
    sb.hold(0.4)

    # ---- 2. support the pot
    sb.text("Support the pot: unhook the latch", "The band lets go, and the pot drops 3 mm onto the support plate",
            badge="arm", step=(2, N))

    def drop(t, st, par):
        st["clamp"] = par
        st["pot"] = Tr(0, 0, -K.DROP * ease(min(1.0, t * 1.6)))
    sb.state["contacts"] = [("full pot", "support: slide plate (UHMW)"), ("full pot", "upper clamp")] + rest_clean
    sb.track(T_lever, states[8:12], 2.4, q_end=ql[11], extra=drop)
    sb.state["callouts_close"] = [((-60.0, 0.0, K.Z_LOWEST - K.DROP), (-40, 70), "pot rests on the plate")]
    sb.hold(1.4)
    sb.state["callouts_close"] = []
    sb.text("Swing the clamp's free half out of the way", "Its other half stays on a bracket, so the clamp can't fall",
            badge="arm", step=(2, N))
    sb.track(T_lever, states[11:21], 4.0, q_end=ql[20], focus=(-60.0, 10.0, zc - 25.0),
             extra=lambda t, st, par: st.update(clamp=par, contacts=[("full pot", "support: slide plate (UHMW)")]
                                                + ([("full pot", "upper clamp")] if par[2] < 30 else []) + rest_clean))
    sb.state["contacts"] = [("full pot", "support: slide plate (UHMW)")] + rest_clean
    sb.move(0.6, gap=30.0)

    # ---- 3. take it out
    sb.text("Change the arm's configuration", "Both poses are solved; the move between them (the elbow flips) is not",
            badge="unsolved", step=(3, N), close_title="Close-up: the pot")
    sb.xfade(q_out80, 3.0, gap_to=GAP_OPEN)
    sb.text("Take it out: reach in under the pot's flange", "The flange will rest on the fingers",
            badge="arm", step=(3, N))
    sb.track(T_pot, [p_grip - a0 * 80.0, p_grip], 2.2, q_end=qp[0], by_length=True,
             focus=(-20.0, -20.0, -150.0))
    sb.move(0.8, gap=GAP_POT)
    sb.grasp("pot")
    sb.text("Slide it 160 mm out to the left, then lift it", "It slides on the support's UHMW top (about 7 N)",
            badge="arm", step=(3, N))
    sb.track(T_pot, pts_pot[0:7], 3.6, q_end=qp[6], by_length=True, follow="tool",
             extra=lambda t, st, par: st.update(contacts=[("full pot", "support: slide plate (UHMW)")] + rest_clean))
    sb.state["contacts"] = list(rest_clean)
    sb.track(T_pot, pts_pot[6:11], 2.2, q_end=qp[10], by_length=True, follow="tool")
    sb.text("Change configuration again, holding the pot", "Not solved: it may have to set the pot down and regrip",
            badge="unsolved", step=(3, N))
    sb.xfade(qc[0], 3.0)
    sb.text("Carry it out from under the chamber", "Toward the operator first, then up", badge="arm", step=(3, N))
    sb.track(T_pot, pts_carry[0:5], 2.4, q_end=qc[4], by_length=True, follow="tool")

    # ---- 4. cap it (a person)
    sb.text("Cap it: a person fits a cap and a toggle", "A second cap, gasket and toggle; no arm path for this yet",
            badge="person", step=(4, N))
    sb.state.update(cap_on="pot", cap_rel=Tr(0, 0, 110.0))
    a4 = approach(pts_carry[4])
    side = np.array([-a4[1], a4[0], 0.0])        # a person's hands from the side, clear of the gripper and the lever
    top_cap = K.Z_FA + 24.0
    sb.state["cap"] = sb.state["pot"] @ sb.state["cap_rel"]
    sb.state["hand_spec"] = hands_on(sb.state, "cap", side, top_cap, K.Z_UPPER_JOINT + 4.0, 55.0)
    sb.state["contacts"] = [("cap", "full pot")] + rest_clean
    sb.move(2.6, cap_rel=I4.copy(), focus=tool_point(qc[4]) + np.array([0.0, 0.0, 30.0]))
    sb.hold(0.6)
    sb.state["hand_spec"] = None
    sb.hold(0.3)

    # ---- 5. set it on the stand
    sb.text("Set it on the stand: round the base and down", "The solved carry ends with the pot in its nest",
            badge="arm", step=(5, N), close_title="Close-up: following the pot")
    sb.track(T_pot, pts_carry[4:23], 6.5, q_end=qc[22], by_length=True, follow="tool")
    sb.state["contacts"] = [("cap", "full pot"), ("full pot", "stand 1"), ("full pot", "stand 0")] + rest_clean
    sb.release("pot")
    sb.state["close_title"] = "Close-up: the stand"
    sb.state["label_spec"] = [("pot", K.Z_FA + 30.0, ("at", 40, 40), "full pot, capped"),
                              ("clean", K.Z_FA, ("at", 560, 40), "clean pot")]
    sb.move(1.0, gap=GAP_OPEN)

    # ---- 6. bring a clean pot: a person swaps the pots in the stand, then the arm takes the clean one back
    A = sb.state["pot"].copy()
    B = sb.state["clean"].copy()
    far = approach(pts_carry[22])
    sb.text("Bring a clean pot: a person swaps the pots", "The arm's way back starts where it set the full pot down",
            badge="person", step=(6, N))
    # the clean pot waited turned as the full pot is set down (Story.yaw), so it reaches the cone as the full one left
    yaw = math.degrees(math.atan2(A[1, 0], A[0, 0]))
    assert abs((yaw - sb.yaw + 180.0) % 360.0 - 180.0) < 0.01, (yaw, sb.yaw)
    Bt = B.copy()
    up = 10.0
    lift = np.array([0.0, 0.0, up])

    def at(T, dp):
        T2 = T.copy()
        T2[:3, 3] = T[:3, 3] + dp
        return T2
    hand_top_pot = K.Z_FA + 24.0
    sb.state["hand_spec"] = hands_on(sb.state, "pot", far, hand_top_pot, (K.Z_SPOOL_TOP + K.Z_SPOOL_BOT) / 2, 38.1)
    temp = at(A, far * 330.0 + np.array([0.0, 0.0, 90.0]))
    sb.move(0.8, focus=(A[:3, 3] + B[:3, 3]) / 2 + far * 150.0 + np.array([0.0, 0.0, -60.0]), dist=1050.0)
    sb.move(2.6, path=[("pot", [at(A, lift), at(A, lift + far * 150.0), temp])])
    sb.state["contacts"] = [("cap", "full pot"), ("clean pot", "stand 2"), ("clean pot", "stand 0")]
    sb.state["hand_spec"] = hands_on(sb.state, "clean", far, K.Z_FA, (K.Z_SPOOL_TOP + K.Z_SPOOL_BOT) / 2, 38.1)
    sb.move(3.2, path=[("clean", [at(Bt, lift), at(A, lift + far * 150.0), at(A, lift), A])])
    sb.state["contacts"] = [("cap", "full pot"), ("clean pot", "stand 1"), ("clean pot", "stand 0")]
    sb.state["hand_spec"] = hands_on(sb.state, "pot", far, hand_top_pot, (K.Z_SPOOL_TOP + K.Z_SPOOL_BOT) / 2, 38.1)
    sb.move(2.2, path=[("pot", [at(Bt, lift + np.array([0.0, 0.0, 80.0])), at(Bt, lift), Bt])])
    sb.state["contacts"] = [("cap", "full pot"), ("full pot", "stand 2"), ("full pot", "stand 0"),
                            ("clean pot", "stand 1"), ("clean pot", "stand 0")]
    sb.state["hand_spec"] = None
    sb.hold(0.3)
    sb.text("Grip the clean pot and carry it back", "The same solved path, backward", badge="arm", step=(6, N),
            close_title="Close-up: following the pot")
    sb.move(0.8, gap=GAP_POT, dist=700.0)
    sb.state["label_spec"], sb.state["callouts_close"] = None, []
    sb.grasp("clean")
    sb.state["contacts"] = [("cap", "full pot"), ("full pot", "stand 2"), ("full pot", "stand 0")]
    sb.track(T_pot, pts_carry[22::-1], 8.0, q_end=qc[0], by_length=True, follow="tool")
    sb.text("Change configuration, holding the pot", "Not solved, as on the way out", badge="unsolved", step=(6, N))
    sb.xfade(qp[10], 2.4)
    sb.text("Lower it and slide it in to the V stop", "The V stop puts its axis on the cone's, to about 1 mm",
            badge="arm", step=(6, N), close_title="Close-up: the pot")
    sb.track(T_pot, pts_pot[10:5:-1], 2.2, q_end=qp[6], by_length=True, follow="tool")
    sb.state["contacts"] = [("cap", "full pot"), ("full pot", "stand 2"), ("full pot", "stand 0"),
                            ("clean pot", "support: slide plate (UHMW)")]
    sb.track(T_pot, pts_pot[6::-1], 3.6, q_end=qp[0], by_length=True, follow="tool")
    sb.release("clean")
    sb.move(0.8, gap=GAP_OPEN)
    sb.text("Let go and back out", "", badge="arm", step=(6, N))
    sb.track(T_pot, [p_grip, p_grip - a0 * 80.0], 2.0, q_end=q_out80, by_length=True)
    sb.text("Change configuration to reach the lever", "Not solved, as on the way out", badge="unsolved",
            step=(7, N), close_title="Close-up: the upper clamp")
    sb.xfade(ql[20], 3.0, gap_to=30.0)
    sb.move(0.6, gap=GAP_LEVER, focus=(-60.0, 10.0, zc - 25.0))

    # ---- 7. close the clamp
    sb.text("Close the clamp: swing the free half back", "The opening's frames, backward", badge="arm", step=(7, N))
    sb.track(T_lever, states[20:10:-1], 4.0, q_end=ql[11],
             extra=lambda t, st, par: st.update(clamp=par, contacts=[("cap", "full pot"), ("full pot", "stand 2"),
                                                                     ("full pot", "stand 0"),
                                                                     ("clean pot", "support: slide plate (UHMW)")]
                                                + ([("clean pot", "upper clamp")] if par[2] < 30 else [])))
    sb.text("Hook the latch and push the lever over", "The band's taper lifts the pot 3 mm and seals the joint",
            badge="arm", step=(7, N))
    sb.track(T_lever, states[11:7:-1], 2.0, q_end=ql[8], extra=lambda t, st, par: st.update(clamp=par))

    def close(t, st, par):
        st["clamp"] = par
        st["clean"] = Tr(0, 0, -K.DROP * min(1.0, par[0] / 50.0))
        if par[0] < 50:
            st["contacts"] = [("cap", "full pot"), ("full pot", "stand 2"), ("full pot", "stand 0"),
                              ("clean pot", "upper clamp"), ("clean pot", "adapter")]
    sb.track(T_lever, states[8::-1], 4.0, q_end=ql[0], extra=close)
    sb.state["clean"] = I4.copy()
    sb.text("Check that it's closed", "Proposed: the arm's pose, its wrist feeling the snap, a sensor, a leak-up test",
            badge="proposed", step=(7, N))
    sb.hold(3.5)

    # ---- closing card
    sb.state["panel"] = ("What's solved, and what isn't",
                         ["Solved (robot/catalog/clamp_ur.py): opening and closing",
                          "the clamp, reaching in, sliding and lifting the pot,",
                          "and the carry to the stand.",
                          "Not yet: the arm's 4 changes of configuration,",
                          "capping, and taking a clean pot from its own nest.",
                          "Clamp sizes are estimates until a bench test."])
    sb.text("Simulation of the catalog cup's change", "Please leave timestamped comments on YouTube")
    sb.emit(int(7.0 * FPS), lambda t, st: st.update(panel_a=min(1.0, t / 0.12)))
    return finish(sb.frames)


def finish(frames):
    """Cameras from each frame's focus and distance (smoothed, so the close-up doesn't jump)."""
    f = np.array([list(fr["focus"]) + [fr.get("dist", 700.0)] for fr in frames], float)
    sm = f.copy()
    a = 0.12
    for i in range(1, len(sm)):
        sm[i] = sm[i - 1] + a * (f[i] - sm[i - 1])
    for fr, fo in zip(frames, sm):
        fr["cam_wide"] = (WIDE["pos"], WIDE["focal"], WIDE["angle"])
        fr["cam_close"] = close_cam(fo[:3], dist=fo[3])
    return frames


if __name__ == "__main__":
    fr = build()
    print(len(fr), "frames,", len(fr) / FPS, "s")
