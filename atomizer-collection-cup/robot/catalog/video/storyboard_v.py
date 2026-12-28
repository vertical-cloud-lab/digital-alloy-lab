"""The video's storyboard: every frame's state (the arm's joints, where the pots, the clamp and the cap are, the
cameras, the captions), built step by step.

Arm motion comes only from a solved path (the other run's clamp and pot steps, when they are pushed). A step no
solved path covers is drawn with the arm parked and a badge: "BY HAND" (a person does it) or "NOT WORKED OUT YET",
so nothing is animated as if it worked.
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


# ------------------------------------------------------------------------------------------ the parked arm
def parked_q():
    """A compact parked pose over the pedestal, the tool pointing down, clear of the lane and the stand."""
    return np.radians([70.0, -135.0, 140.0, -95.0, -90.0, 0.0])


# --------------------------------------------------------------------------------------------- cameras
WIDE = dict(pos=np.array([1500.0, -3300.0, 1650.0]), focal=np.array([-560.0, -560.0, 60.0]), angle=30.0)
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


# ---------------------------------------------------------------------------------------------- builder
class Story:
    def __init__(self):
        c = S.cell()
        self.cell = c
        nests = S.stand_nests(c)
        self.nest_full = Tr(*nests["full"])
        self.nest_clean = Tr(*nests["clean"])
        self.state = dict(q=parked_q(), gap=85.0, pot=I4.copy(), clean=self.nest_clean.copy(),
                          clamp=dict(T=I4.copy(), open=0.0), cap=None, hand=None,
                          caption="", why="", badge=None, step=None, close_title="Close-up: the upper clamp",
                          focus=np.array([0.0, 0.0, K.Z_UPPER_JOINT]), callouts=[])
        self.frames = []

    def emit(self, n, fn=None):
        """n frames; fn(t, state) edits a copy of the state for t in (0, 1]."""
        base = {k: (v.copy() if isinstance(v, np.ndarray) else (dict(v) if isinstance(v, dict) else v))
                for k, v in self.state.items()}
        for i in range(n):
            st = {k: (v.copy() if isinstance(v, np.ndarray) else (dict(v) if isinstance(v, dict) else v))
                  for k, v in base.items()}
            if fn is not None:
                fn((i + 1) / n, st)
            spec = st.get("hand_spec")
            st["hand"] = [(obj_T(st, key) @ off, kind) for key, kind, off in spec] if spec else None
            self.frames.append(st)
        self.state = self.frames[-1]

    def hold(self, sec):
        self.emit(max(1, int(round(sec * FPS))))

    def text(self, caption, why="", badge=None, step=None, close_title=None):
        self.state.update(caption=caption, why=why, badge=badge, step=step)
        if close_title:
            self.state["close_title"] = close_title

    def hands(self, spec):
        """A person's hands on things from now on: spec = [(object key, 'pot' or 'one', offset T in its frame)], or
        None to take them away. They follow the objects."""
        self.state["hand_spec"] = spec

    def move(self, sec, pot=None, clean=None, clamp_T=None, clamp_open=None, cap=None, focus=None, q=None,
             gap=None):
        s0 = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in self.state.items()}
        c0 = dict(self.state["clamp"])

        def fn(t, st):
            e = ease(t)
            if pot is not None:
                st["pot"] = lerp_T(s0["pot"], pot, e)
            if clean is not None:
                st["clean"] = lerp_T(s0["clean"], clean, e)
            cl = dict(c0)
            if clamp_T is not None:
                cl["T"] = lerp_T(c0["T"], clamp_T, e)
            if clamp_open is not None:
                cl["open"] = lerp(c0["open"], clamp_open, e)
            st["clamp"] = cl
            if cap is not None and s0.get("cap") is not None:
                st["cap"] = lerp_T(s0["cap"], cap, e)
            if focus is not None:
                st["focus"] = lerp(s0["focus"], np.asarray(focus, float), e)
            if q is not None:
                st["q"] = lerp(s0["q"], np.asarray(q, float), e)
            if gap is not None:
                st["gap"] = lerp(s0["gap"], gap, e)
        self.emit(max(1, int(round(sec * FPS))), fn)

    # ---- the arm: what it holds follows its flange
    def grasp(self, key):
        """From now on the object `key` ('pot', 'clean', 'clamp' or 'cap') moves with the flange, as it sits now."""
        Tf = S.flange_T(self.state["q"])
        To = self.state["clamp"]["T"] if key == "clamp" else self.state[key]
        self.state.setdefault("grasps", {})
        self.state["grasps"] = dict(self.state["grasps"], **{key: np.linalg.inv(Tf) @ To})
        self.state["held"] = key

    def release(self, key=None):
        g = dict(self.state.get("grasps", {}))
        for k in ([key] if key else list(g)):
            g.pop(k, None)
        self.state["grasps"] = g
        self.state["held"] = next(iter(g), None)

    def _follow(self, st):
        Tf = S.flange_T(st["q"])
        for k, G in st.get("grasps", {}).items():
            if k == "clamp":
                st["clamp"] = dict(st["clamp"], T=Tf @ G)
            else:
                st[k] = Tf @ G

    def arm_joints(self, qs, sec, gap=None, focus=None, extra=None):
        """Play the arm through joint-space waypoints qs (rad, the first is where it is now or the next one), with
        the same time per waypoint and easing at the two ends. Held objects follow. extra(t, st) edits other things."""
        qs = [np.asarray(self.state["q"], float)] + [np.asarray(q, float) for q in qs]
        d = np.array([0.0] + [float(np.max(np.abs(b - a))) + 1e-9 for a, b in zip(qs[:-1], qs[1:])])
        s_knots = np.cumsum(d) / np.sum(d)
        g0, f0 = self.state["gap"], np.asarray(self.state["focus"], float)

        def fn(t, st):
            e = ease(t)
            k = min(int(np.searchsorted(s_knots, e, side="right")), len(qs) - 1)
            k = max(k, 1)
            u = (e - s_knots[k - 1]) / max(s_knots[k] - s_knots[k - 1], 1e-9)
            st["q"] = qs[k - 1] + (qs[k] - qs[k - 1]) * min(max(u, 0.0), 1.0)
            if gap is not None:
                st["gap"] = lerp(g0, gap, e)
            if focus is not None:
                st["focus"] = lerp(f0, np.asarray(focus, float), e)
            self._follow(st)
            if extra is not None:
                extra(t, st)
        self.emit(max(1, int(round(sec * FPS))), fn)

    def arm_line(self, T_end, sec, focus=None, extra=None):
        """Move the flange in a straight line (and an even turn) to T_end (mm), each frame solved with
        ur_reach_r.ik from the last, so the tool keeps to the line. Held objects follow."""
        import ur_reach_r as U
        from scipy.spatial.transform import Rotation, Slerp
        T0 = S.flange_T(self.state["q"])
        sl = Slerp([0, 1], Rotation.from_matrix([T0[:3, :3], T_end[:3, :3]]))
        q_prev = [np.asarray(self.state["q"], float)]
        f0 = np.asarray(self.state["focus"], float)

        def fn(t, st):
            e = ease(t)
            T = np.eye(4)
            T[:3, :3] = sl(e).as_matrix()
            T[:3, 3] = (T0[:3, 3] + (T_end[:3, 3] - T0[:3, 3]) * e) / 1000.0
            q, ep, eo = U.ik(T, q_prev[0], reg=0.05)
            if ep > 1e-3 or eo > 1e-3:
                raise RuntimeError(f"arm_line: IK off by {ep * 1000:.1f} mm")
            q_prev[0] = q
            st["q"] = q
            if focus is not None:
                st["focus"] = lerp(f0, np.asarray(focus, float), e)
            self._follow(st)
            if extra is not None:
                extra(t, st)
        self.emit(max(1, int(round(sec * FPS))), fn)


def Tr(x, y, z):
    return S.Tr(x, y, z)


def obj_T(st, key):
    return st["clamp"]["T"] if key == "clamp" else st[key]


# ------------------------------------------------------------------------------------------- the draft
def build():
    """The cycle with every arm step marked "NOT WORKED OUT YET" (the fallback, until a solved path is pushed)."""
    sb = Story()
    n = 9
    zc = K.Z_UPPER_JOINT
    sb.text("The catalog cup on the atomizer", "Adapter stays on the cone; the pot is the spool and its cap",
            close_title="Close-up: the upper clamp")
    sb.state["callouts"] = [((0.0, -55.0, zc), (40, -70), "upper clamp"), ((-450.0, -1050.0, 170.0), (40, -60), "UR10e"),
                            ((-1200.0, -1050.0, 20.0), (-30, -80), "pot stand")]
    sb.hold(3.0)
    sb.state["callouts"] = []
    # 1. open the clamp
    sb.text("Open the upper clamp", "The pot hangs from this clamp", badge="unsolved", step=(1, n))
    sb.move(2.5, clamp_open=120.0)
    # 2. the pot drops onto the support
    sb.text("The pot drops 3 mm onto the support", "The plate under it takes the weight, so one arm is enough",
            badge="unsolved", step=(2, n))
    sb.move(1.5, pot=Tr(0, 0, -K.DROP))
    sb.move(1.5, clamp_T=Tr(0.0, 0.0, 0.0) @ I4, focus=(0.0, -40.0, zc))
    # 3. take it out
    sb.text("Slide the pot out on the support", "Toward the operator, then lift it clear", badge="unsolved",
            step=(3, n), close_title="Close-up: following the pot")
    sb.move(2.5, pot=Tr(0, -160.0, -K.DROP), focus=(0.0, -160.0, -170.0))
    sb.move(1.5, pot=Tr(0, -160.0, 100.0), focus=(0.0, -160.0, -60.0))
    # 4. cap it
    sb.text("Cap the full pot", "Keeps the powder covered on the way to the stand", badge="unsolved", step=(4, n))
    sb.hold(2.0)
    # 5. set it on the stand
    sb.text("Set it on the stand", "The full pot goes in one nest", badge="unsolved", step=(5, n))
    fx, fy, fz = sb.nest_full[:3, 3]
    sb.move(3.0, pot=Tr(fx, fy, fz + 120.0), focus=(fx, fy, fz - 100.0))
    sb.move(1.2, pot=Tr(fx, fy, fz))
    # 6. bring a clean pot
    sb.text("Bring the clean pot", "It waits in the stand's other nest", badge="unsolved", step=(6, n))
    cx, cy, cz = sb.nest_clean[:3, 3]
    sb.move(1.2, clean=Tr(cx, cy, cz + 120.0), focus=(cx, cy, cz - 100.0))
    sb.move(3.0, clean=Tr(0, -160.0, 100.0), focus=(0.0, -160.0, -60.0))
    sb.move(1.2, clean=Tr(0, -160.0, -K.DROP))
    # 7. slide it in to the V stop
    sb.text("Slide it in to the V stop", "The V stop puts it back on the cone's axis", badge="unsolved", step=(7, n))
    sb.move(2.5, clean=Tr(0, 0, -K.DROP), focus=(0.0, -40.0, zc))
    # 8. refit and close the clamp
    sb.text("Close the upper clamp", "The clamp's taper lifts the pot 3 mm off the plate", badge="unsolved",
            step=(8, n), close_title="Close-up: the upper clamp")
    sb.move(2.5, clamp_open=0.0, clean=I4.copy())
    # 9. check it's closed
    sb.text("Check the clamp is closed", "", badge="unsolved", step=(9, n))
    sb.hold(2.0)
    return finish(sb.frames)


def finish(frames):
    """Cameras from each frame's focus (smoothed, so the close-up doesn't jump)."""
    f = np.array([fr["focus"] for fr in frames], float)
    sm = f.copy()
    a = 0.12
    for i in range(1, len(sm)):
        sm[i] = sm[i - 1] + a * (f[i] - sm[i - 1])
    for fr, fo in zip(frames, sm):
        fr["cam_wide"] = (WIDE["pos"], WIDE["focal"], WIDE["angle"])
        fr["cam_close"] = close_cam(fo)
    return frames


if __name__ == "__main__":
    fr = build()
    print(len(fr), "frames,", len(fr) / FPS, "s")
