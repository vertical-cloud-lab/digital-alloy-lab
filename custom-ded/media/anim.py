"""CuDED-1 assembled, then running: a short text-free animation (issue 469), after `.github/skills/assembly-animation`
(PR 294 branch) and the desktop LPBF's decision-video clips (`desktop-lpbf/fast-track/video/decision/anim/`).

    plan    every step's checked path, cameras, ghosts and visibility -> $CUDED_WORK/plan.json, media/visibility.json
    stills  a contact sheet of chosen frames at the test size (default 640 x 360)
    render  frames [a, b) at the final size, piped to ffmpeg -> $CUDED_WORK/seg-<a>.mp4
    encode  the segments joined -> cuded1-assembly-run.mp4 (H.264 CRF 24), poster.png, contact.jpg

    xvfb-run -a python custom-ded/media/anim.py plan
    xvfb-run -a python custom-ded/media/anim.py stills --size 640x360 --frames 0,300,900
    xvfb-run -a python custom-ded/media/anim.py render --size 1920x1080 --range 0:1300
    xvfb-run -a python custom-ded/media/anim.py encode

No text is drawn anywhere: no titles, captions, labels, numbers, logos or panels.
"""
from __future__ import annotations

import json
import math
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scene as S  # noqa: E402

CAD = Path(os.environ.get("CUDED_CAD", HERE.parent / "cad" / "out"))
WORK = Path(os.environ.get("CUDED_WORK", "/tmp/video-work/run"))
FPS = 30
SEAT_MM = 25.0
NEED_A, NEED_F = 0.70, 0.90
GHOST_OP, GHOST_SHARE = 0.18, 0.02
MUTE = 0.5
GHOST_RUN = 0.10                     # the run's cutaway: front plate, door and window at 10 % opacity
ID_SIZE = (384, 216)
BG = np.array([0.930, 0.936, 0.944])
SUB_TOP = 1092.0                     # substrate top (parts.json: substrate bbox top), mm
HEAD_XY = (500.0, 425.0)
WALL = dict(u=60.0, v=10.0, h=40.0)  # the test wall: 60 long (X), 10 thick (Y), 40 tall
HOME_Z = 40.0
CAM_EDGE = 0.25                     # camera moves: eased over the first and last quarter, constant speed between
CARRY_S, SEAT_S, HOLD_S = 0.56, 0.28, 0.14  # a step: carried to 25 mm short of its place, seated, held
MOVE_S = 2.8                        # a move between chapters, and to the circling camera
CHAPTER_MOVE_S = dict(chamber=3.4, lower=4.8, fiber=4.0, feedhose=4.0, orbit=4.2)   # longer moves, so that at their fastest the picture
                                    # shifts at most ~1/7 of its width a second (measured on a 320 x 180 render)
MOVE_SETTLE_S = 1.1                 # after a chapter move, the next step starts this long before the move ends
TIP0 = SUB_TOP + 12.0                # nozzle tip at Z carriage 0


def log(*a):
    print(time.strftime("%H:%M:%S", time.gmtime()), *a, flush=True)


def F(t):
    return int(round(t * FPS))


# ------------------------------------------------------------------------------------------------ assembly steps
# (chapter camera, label, part-name patterns, ways in preference order, "grow" or "split", options)
EXCLUDE = [r"^Test wall"]            # the build: grown during the run, not assembled
STEPS = [
    ("wide", "frame", [r"^Leveling feet", r"^Frame posts", r"^Frame rails", r"^Chamber floor plate",
                       r"^Chamber roof plate"], ["down"], dict(D=800, carry=2.0, seat=0.45, hold=0.3)),
    ("wide", "back wall", [r"^Chamber back wall", r"^Ar diffuser", r"^O2 sample port"], ["front"], dict(D=1300)),
    ("wide", "right wall", [r"^Chamber right wall", r"^Exhaust port"], ["front"], dict(D=1300)),
    ("chamber", "Y stage", [r"^XY base plate", r"^Y ballscrew", r"^Y bellows"], ["front", "front_down"], {}),
    ("chamber", "X stage", [r"^Y carriage", r"^X ballscrew", r"^X bellows"], ["front", "front_down"], {}),
    ("chamber", "table", [r"^X carriage"], ["front_down", "front"], {}),
    ("chamber", "insulation", [r"^Calcium-silicate", r"^Ceramic standoffs"], ["front_down"], {}),
    ("chamber", "heater", [r"^Heater plate", r"^Cartridge heaters", r"^Type-K"], ["front_down"], {}),
    ("chamber", "substrate", [r"^Substrate", r"^Low toe clamps"], ["front_down"], {}),
    ("chamber", "power meter", [r"^Power-meter"], ["front_down", "front"], {}),
    ("roof", "Z tower", [r"^Z column", r"^Z ballscrew"], ["down"], dict(D=900)),
    ("roof", "Z carriage", [r"^Z carriage"], ["down", "front_down"], {}),
    ("roof", "collar", [r"^Bellows seat collar", r"^Bellows lower flange"], ["down"], {}),
    ("roof", "head", [r"^Water-cooled 4-jet", r"^Protective window", r"^Focusing module", r"^Collimator",
                      r"^QBH receiver", r"^Powder inlet barbs", r"^Powder distributor ring", r"^Powder hoses, ring"],
     ["down"], dict(D=900, carry=0.95)),
    ("roof", "bellows", [r"^Fabric bellows", r"^Bellows top flange"], ["down"], {}),
    ("roof", "clamp", [r"^Head clamp block", r"^Z arm"], ["down"], dict(cam=(-35, 62, 2700))),
    ("roof", "gland", [r"^Plate gland", r"^Powder hose, plate gland"], ["down"], dict(cam=(-35, 14, 2700))),
    ("lower", "drip tray", [r"^Drip tray"], ["back", "front"], {}),
    ("lower", "cooling skid", [r"^Cooling skid", r"^Brazed-plate"], ["back", "front"], {}),
    ("lower", "laser shelf", [r"^Laser shelf"], ["back", "front"], {}),
    ("lower", "laser", [r"^Fiber laser"], ["back", "front"], {}),
    ("lower", "cabinet", [r"^Electrical cabinet", r"^HEPA exhaust housing", r"^Buck-boost"], ["front"], {}),
    ("lower", "coil", [r"^Spare fiber coil"], ["left", "back"], {}),
    ("exhaust", "exhaust elbow", [r"^Exhaust elbow"], ["front", "back", "right"], {}),
    ("exhaust", "exhaust hose", [r"^Exhaust hose"], "grow", dict(start=(944.0, 600.0, 1400.0))),
    ("feed", "shelf", [r"^Feeder shelf"], ["right", "right_down", "down"], {}),
    ("feed", "mixer", [r"^Y mixer"], ["down", "down_slide"], {}),
    ("feed", "feeders", [r"^Powder feeder"], ["down"], {}),
    ("feed", "outlet hoses", [r"^Feeder \d outlet hose"], "grow", dict(start=(1010.0, 425.0, 1530.0))),
    ("fiber", "QBH", [r"^QBH connector"], ["down"], {}),
    ("fiber", "fiber", [r"^Process fiber"], "grow", dict(start=(230.0, 562.0, 640.0), dur=1.5)),
    ("fiber", "hood", [r"^Hood over Z tower"], ["down"], dict(D=1000, cam=(-68, 55, 4300))),
    ("feedhose", "main hose", [r"^Main powder hose"], "grow", dict(start=(925.0, 425.0, 1530.0))),
    # the panels, while the camera circles the machine once: right side, back, left side, front
    ("orbit", "right skin", [r"^Lower-bay side and back skins"], "split-right", dict(D=1100, az=2)),
    ("orbit", "gas", [r"^Gas panel", r"^O2 analyzer"], ["right"], dict(az=28)),
    ("orbit", "back skin", [r"^Lower-bay side and back skins"], "split-back", dict(D=1100, az=95)),
    ("orbit", "left skin", [r"^Lower-bay side and back skins"], "split-left", dict(D=1100, az=172)),
    ("orbit", "left wall", [r"^Chamber left wall"], ["front"], dict(D=1300, az=200)),
    ("orbit", "front plate", [r"^LED light bar", r"^Chamber front plate"], ["front"], dict(D=1300, az=226)),
    ("orbit", "door hardware", [r"^Door hinges", r"^Door interlock"], ["front"], dict(az=249)),
    ("orbit", "door", [r"^Front door", r"^Laser-safety window", r"^Glove ports"], ["front", "left", "front_down"],
     dict(door=True, D=1200, az=272)),
    ("orbit", "lower doors", [r"^Lower-bay front doors"], ["front"], dict(D=1100, az=294)),
]
DOOR_OPEN = -100.0                   # deg about the hinge (parts.json: 0-100 outward)
DOOR_PATS = [r"^Front door", r"^Laser-safety window", r"^Glove ports"]
ORBIT = dict(center=(600.0, 425.0, 1000.0), az0=-20.0, az1=303.0, el=15.0, d=4800.0, speed=24.0)
WIDE = dict(az=-57.0)

DIRS = {"front": (0, -1, 0), "back": (0, 1, 0), "left": (-1, 0, 0), "right": (1, 0, 0), "down": (0, 0, 1),
        "up": (0, 0, -1)}


def chapter_cams():
    c = S.cam_at
    return {
        "wide": c(ORBIT["center"], WIDE["az"], ORBIT["el"], ORBIT["d"], 30),
        "exhaust": c((930, 420, 860), -22, 12, 3700, 30),
        "chamber": c((500, 430, 1010), -58, 30, 2700, 30),
        "roof": c((540, 470, 1500), -60, 44, 2700, 30),
        "feed": c((960, 425, 1560), -95, 34, 2900, 30),
        "lower": c((520, 430, 560), -60, 12, 3500, 30),
        "fiber": c((420, 480, 1300), -118, 18, 4300, 30),
        "feedhose": c((770, 430, 1540), -62, 34, 2700, 30),
    }


def ways(spec, D):
    out = []
    for w in spec:
        if w in DIRS:
            out.append((f"straight {'down from above' if w == 'down' else 'in from the ' + w}",
                        [tuple(np.array(DIRS[w], float) * D), (0.0, 0.0, 0.0)]))
        elif w.endswith("_down"):
            s = w[:-5]
            for h in (40, 80, 120, 180, 250, 350):
                d = np.array(DIRS[s], float) * D
                out.append((f"in from the {s} {h} mm above its place, then down",
                            [tuple(d + (0, 0, h)), (0.0, 0.0, h), (0.0, 0.0, 0.0)]))
        elif w == "down_slide":
            for s in ("left", "front", "back", "right"):
                for o in (40, 60, 90, 130):
                    d = np.array(DIRS[s], float) * o
                    out.append((f"down {o} mm to the {s} of its place, then slid in",
                                [tuple(d + (0, 0, D)), tuple(d), (0.0, 0.0, 0.0)]))
    return out


# ------------------------------------------------------------------------------------------------ the planner
class Planner:
    def __init__(self, parts, meta):
        self.parts = parts
        self.meta = meta
        self.world = S.World(parts)
        self.installed = []
        self.rest = []

    def door_pose(self, deg):
        return S.rot_z_about(100.0, 33.0, deg)

    def base_pose(self, n, step_opts):
        if step_opts.get("door") and any(re.search(p, n) for p in DOOR_PATS):
            return self.door_pose(DOOR_OPEN)
        return np.eye(4)

    def find_path(self, group, cands, base):
        poses0 = {n: base[n] for n in group}
        rest = self.world.rest(group, poses0)
        legs = {}

        def leg(a, b):
            key = (tuple(np.round(a, 2)), tuple(np.round(b, 2)))
            if key in legs:
                return legs[key]
            bad = None
            L = float(np.linalg.norm(b - a))
            for step in (12.0, 2.0):
                k = max(1, int(math.ceil(L / step)))
                for i in range(k, -1, -1):
                    off = a + (b - a) * i / k
                    h = self.world.hits(group, {n: S.T(off) @ base[n] for n in group})
                    if h:
                        bad = (off, h[0])
                        break
                if bad:
                    break
            legs[key] = bad
            return bad
        why = ""
        for name, way in cands:
            pts = [np.asarray(w, float) for w in way]
            bad = None
            for a, b in list(zip(pts[:-1], pts[1:]))[::-1]:
                bad = leg(a, b)
                if bad:
                    break
            if bad is None:
                return name, [list(map(float, p)) for p in pts], rest, ""
            why = f"{name}: {bad[1][0][:40]} meets {bad[1][1][:40]} ({bad[1][2]:.1f} mm) at {np.round(bad[0]).tolist()}"
        return None, None, rest, why

    def swing_check(self, group, deg0, deg1, ignore, step_deg=2.0):
        k = max(1, int(math.ceil(abs(deg1 - deg0) / step_deg)))
        for i in range(k + 1):
            d = deg0 + (deg1 - deg0) * i / k
            h = self.world.hits(group, {n: self.door_pose(d) for n in group}, ignore=ignore)
            if h:
                return d, h[0]
        return None, None

    def install(self, group, base):
        for n in group:
            self.world.put(n, base[n])
            self.installed.append(n)


def split_side(p):
    c = p.center
    d = c - np.array([500.0, 425.0, c[2]])
    return ("right" if d[0] > 0 else "left") if abs(d[0]) / 500 > abs(d[1]) / 425 else ("back" if d[1] > 0 else "front")


def plan_assembly(parts, meta):
    """Steps with checked paths, in order; parts of states 1-7 not named in STEPS go in last."""
    P = Planner(parts, meta)
    taken = {n for n in parts if any(re.search(p, n) for p in EXCLUDE)}
    specs = []
    for cam, label, pats, wspec, opts in STEPS:
        names = S.pick(parts, pats, taken)
        if isinstance(wspec, str) and wspec.startswith("split-"):
            names = [n for n in names if split_side(parts[n]) == wspec[6:]]
        if not names:
            log(f"  (no parts for step {label})")
            continue
        taken |= set(names)
        specs.append((cam, label, names, wspec, dict(opts)))
    for n in [n for n in parts if n not in taken]:
        specs.append(("orbit", f"other: {n[:40]}", [n], ["down", "front", "front_down", "right", "left", "back"], {}))
        log(f"  leftover part, added at the end: {n}")
    out = []
    for cam, label, names, wspec, opts in specs:
        t0 = time.time()
        base = {n: P.base_pose(n, opts) for n in names}
        D = opts.get("D", 800.0)
        if wspec == "grow":
            rec = dict(kind="grow", label=label, cam=cam, names=names, opts=opts, path="laid in place along its spine")
        else:
            if isinstance(wspec, str) and wspec.startswith("split-"):
                wspec = [wspec[6:], "front", "back", "left", "right"]
            nm, way, rest, why = P.find_path(names, ways(wspec, D), base)
            P.rest += [dict(step=label, a=a, b=b, depth=d_) for a, b, d_ in rest]
            rec = dict(kind="insert", label=label, cam=cam, names=names, path=nm, way=way, why=why, opts=opts)
            if nm is None:
                log(f"  !! {label}: no clear path ({why})")
            if opts.get("door"):
                rec["base_deg"] = DOOR_OPEN
        P.install(names, base)
        log(f"  step {label}: {len(names)} parts, {rec.get('path')} ({time.time() - t0:.1f} s)")
        out.append(rec)
    door = [n for n in P.installed if any(re.search(p, n) for p in DOOR_PATS)]
    hinge = [n for n in P.installed if n.startswith("Door hinges")]
    for n in door:
        P.world.drop(n)
    d_bad, h = P.swing_check(door, DOOR_OPEN, 0.0, ignore=hinge)
    for n in door:
        P.world.put(n, P.door_pose(DOOR_OPEN))
    swing = dict(names=door, deg0=DOOR_OPEN, deg1=0.0, check="clear, every 2 deg (hinges excluded: the pivot)"
                 if d_bad is None else f"blocked at {d_bad:.0f} deg: {h[0]} meets {h[1]} ({h[2]:.1f} mm)")
    log(f"  door swing: {swing['check']}")
    return out, P, swing


# ------------------------------------------------------------------------------------------------ the timeline
class Timeline:
    """Frame-indexed: steps, camera moves (eased in-betweens or an orbit), the run."""

    def __init__(self):
        self.steps = []
        self.cam_segs = []
        self.cam0 = None
        self.f = 0

    def cam_at_frame(self, f):
        """The camera of the latest move begun by frame f (moves never overlap: see move_cam)."""
        cur = None
        for s in self.cam_segs:
            if s["f0"] <= f and (cur is None or s["f0"] >= cur["f0"]):
                cur = s
        if cur is None:
            return self.cam0
        if f >= cur["f1"]:
            return cur["b"]
        u = (f - cur["f0"]) / max(1, cur["f1"] - cur["f0"])
        if cur.get("kind") == "orbit":
            return orbit_cam(cur, u)
        return S.cam_lerp(cur["a"], cur["b"], trapezoid(u, CAM_EDGE))

    def move_cam(self, b, f0, dur, merge=False):
        """A move to camera b from frame f0: constant speed between eased ends (trapezoid). Asked for while another
        move runs: with merge (a step's own camera right after a chapter move) it retargets that move, else it
        starts when that one ends. Never two moves at once, so no jump when one ends. Returns the start frame."""
        if self.cam_segs:
            last = self.cam_segs[-1]
            if last.get("kind") != "orbit" and last["f0"] <= f0 < last["f1"]:
                if merge:
                    last["b"] = b
                    last["f1"] = max(last["f1"], f0 + max(1, F(dur)))
                    return last["f0"]
                f0 = last["f1"]
        a = self.cam_at_frame(f0)
        self.cam_segs.append(dict(f0=f0, f1=f0 + max(1, F(dur)), a=a, b=b))
        return f0


def trapezoid(u, edge=0.12):
    """0..1 with a constant speed in the middle and eased ends (share `edge` at each end)."""
    u = min(max(u, 0.0), 1.0)
    v = 1.0 / (1.0 - edge)
    if u < edge:
        return v * u * u / (2 * edge)
    if u > 1 - edge:
        return 1 - v * (1 - u) ** 2 / (2 * edge)
    return v * (u - edge / 2)


def invert_trapezoid(y, edge=0.12):
    lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if trapezoid(mid, edge) < y:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def orbit_cam(s, u):
    c = np.asarray(s["center"], float)
    e = trapezoid(u) if s.get("profile") == "trapezoid" else S.ease(u)
    az = s["az0"] + (s["az1"] - s["az0"]) * e
    el = s["el0"] + (s["el1"] - s["el0"]) * e
    d = s["d0"] + (s["d1"] - s["d0"]) * e
    return S.cam_at(c, az, el, d, s.get("angle", 30.0))


def door_names(names):
    return [n for n in names if any(re.search(p, n) for p in DOOR_PATS)]


def step_pose(st, n, k):
    """4x4 of part n (in step st) at frame k, or None when not drawn yet."""
    base = np.eye(4)
    if st.get("base_deg") is not None and n in door_names(st["names"]):
        base = S.rot_z_about(100.0, 33.0, st["base_deg"])
    if k < st["f0"]:
        return None
    if st["kind"] == "grow":
        return base
    return S.T(way_offset(st["way"], st, k)) @ base


def way_offset(way, st, k):
    pts = [np.asarray(w, float) for w in way]
    L = sum(float(np.linalg.norm(b - a)) for a, b in zip(pts[:-1], pts[1:]))
    if L < 1e-9 or k >= st["f_seat"]:
        return np.zeros(3)
    Lc = max(L - SEAT_MM, 0.0)
    if k < st["f_carry"]:
        u = (k - st["f0"]) / max(1, st["f_carry"] - st["f0"])
        s = Lc * S.ease(u)
    else:
        u = (k - st["f_carry"]) / max(1, st["f_seat"] - st["f_carry"])
        s = Lc + (L - Lc) * (1 - (1 - u) ** 2)
    for a, b in zip(pts[:-1], pts[1:]):
        l = float(np.linalg.norm(b - a))
        if s <= l or b is pts[-1]:
            return a + (b - a) * (min(s, l) / l if l > 1e-9 else 1.0)
        s -= l
    return pts[-1]


def schedule(rec, f):
    opts = rec.get("opts", {})
    names = rec["names"]
    if rec["kind"] == "grow":
        dur = opts.get("dur", 1.05)
        st = dict(kind="grow", label=rec["label"], names=names, f0=f, f1=f + F(dur), start=opts.get("start"),
                  path=rec["path"], cam=rec["cam"])
        st["f_end"] = st["f1"] + F(0.2)
        return st
    carry, seat, hold = opts.get("carry", CARRY_S), opts.get("seat", SEAT_S), opts.get("hold", HOLD_S)
    st = dict(kind="insert", label=rec["label"], names=names, f0=f, way=rec["way"], path=rec["path"],
              f_carry=f + F(carry), f_seat=f + F(carry + seat), base_deg=rec.get("base_deg"), why=rec.get("why", ""),
              cam=rec["cam"])
    if rec["way"] is None:                    # no clear way: fades in at its place (reported)
        st["way"] = [[0, 0, 0], [0, 0, 0]]
        st["fade_in"] = True
    st["f_end"] = st["f_seat"] + F(hold)
    return st


def cam_candidates(base):
    f = np.asarray(base.focal, float)
    d0 = np.linalg.norm(np.asarray(base.pos, float) - f)
    v = (np.asarray(base.pos, float) - f) / d0
    az0, el0 = math.degrees(math.atan2(v[1], v[0])), math.degrees(math.asin(v[2]))
    out = [base]
    for daz in (0, -25, 25, -50, 50, -80, 80, 120, -120):
        for de in (0, 14, 28, -8):
            for k in (1.0, 0.8, 1.25):
                if daz == 0 and de == 0 and k == 1.0:
                    continue
                el = min(55.0, max(2.0, el0 + de))
                out.append(S.cam_at(f, az0 + daz, el, d0 * k, base.angle))
    return out


def choice_move_s(mv):
    """Duration of a move to a step's own camera, from its size (cam_move: radians + log distance + focal shift)."""
    return min(2.8, max(2.0, mv + 1.2))


def build_timeline(parts, recs, measure=True):
    """Pass 1: each step's camera (the chapter's, unless a measured candidate sees the part better) and its frames;
    the panels while the camera circles the machine. Pass 2: the measurements over each joint's frames."""
    tl = Timeline()
    cams = chapter_cams()
    tl.cam0 = cams["wide"]
    tl.f = F(0.9)                             # the empty floor
    B = S.IDBuffer(ID_SIZE)
    installed = []
    chapter, cur = "wide", cams["wide"]
    orbit_f0 = None
    choices = []
    for rec in recs:
        names = rec["names"]
        if rec["cam"] != chapter:
            chapter = rec["cam"]
            if chapter == "orbit":
                o = dict(kind="orbit", profile="trapezoid", center=ORBIT["center"], az0=ORBIT["az0"],
                         az1=ORBIT["az1"], el0=ORBIT["el"], el1=ORBIT["el"], d0=ORBIT["d"], d1=ORBIT["d"])
                f0 = tl.move_cam(orbit_cam(o, 0.0), max(0, tl.f - F(0.3)), CHAPTER_MOVE_S["orbit"])
                orbit_f0 = f0 + F(CHAPTER_MOVE_S["orbit"])
                o["f0"] = orbit_f0
                o["f1"] = orbit_f0 + F((ORBIT["az1"] - ORBIT["az0"]) / ORBIT["speed"])
                cur = None
            else:
                f0 = max(0, tl.f - F(0.35))
                dur = CHAPTER_MOVE_S.get(chapter, MOVE_S)
                f0 = tl.move_cam(cams[chapter], f0, dur)
                cur = cams[chapter]
                tl.f = max(tl.f, f0 + F(dur - MOVE_SETTLE_S))
        forced = rec.get("opts", {}).get("cam") if chapter != "orbit" else None
        if forced is not None:
            # a camera set for this step (az, el, distance about the chapter's focal point), found by a sweep where
            # the candidates below fall short (a mate's seat hidden behind another mate, a hose under a plate)
            best = S.cam_at(cams[chapter].focal, *forced, cams[chapter].angle)
            mv = cam_move(cur, best)
            if mv > 1e-6:
                dur = choice_move_s(mv)
                f0 = tl.move_cam(best, max(0, tl.f - F(0.3)), dur, merge=True)
                tl.f = max(tl.f, f0 + F(dur) - F(0.5))
                cur = best
            if measure:
                q = quick_measure(B, parts, installed, rec, cur)
                choices.append(dict(step=rec["label"], chapter_cam_ok=False, set_for_step=True, chose=best.as_dict(),
                                    score=round(q["score"], 3), visible=round(q["frac"], 3), feature_facing=q["ff"]))
        elif chapter != "orbit" and measure:
            # the step seen at its place from the current camera; if it is not seen well, the best candidate
            q = quick_measure(B, parts, installed, rec, cur)
            if not q["ok"]:
                best, best_q = cur, q
                for c in cam_candidates(cams[chapter])[1:] + ([cur] if cur is not cams[chapter] else []):
                    qq = quick_measure(B, parts, installed, rec, c)
                    mv = cam_move(cur, c)
                    qq["score"] -= 0.08 * mv
                    if qq["score"] > best_q["score"] + 1e-6:
                        best, best_q = c, qq
                if best is not cur:
                    dur = choice_move_s(cam_move(cur, best))
                    f0 = tl.move_cam(best, max(0, tl.f - F(0.3)), dur, merge=True)
                    tl.f = max(tl.f, f0 + F(dur) - F(0.5))
                    cur = best
                choices.append(dict(step=rec["label"], chapter_cam_ok=False, chose=best.as_dict(),
                                    score=round(best_q["score"], 3), visible=round(best_q["frac"], 3),
                                    feature_facing=best_q["ff"]))
        f_start = tl.f
        if chapter == "orbit" and "az" in rec.get("opts", {}):
            # seated when the circling camera faces it
            u = invert_trapezoid((rec["opts"]["az"] - ORBIT["az0"]) / (ORBIT["az1"] - ORBIT["az0"]))
            f_seat = o["f0"] + u * (o["f1"] - o["f0"])
            lead = F(rec["opts"].get("carry", CARRY_S) + rec["opts"].get("seat", SEAT_S)) if rec["kind"] != "grow" \
                else F(1.05)
            f_start = max(tl.f, int(round(f_seat)) - lead)
        st = schedule(rec, f_start)
        tl.steps.append(st)
        installed += names
        tl.f = st["f_end"]
    if orbit_f0 is not None:
        o["a"] = orbit_cam(o, 0.0)
        o["b"] = orbit_cam(o, 1.0)
        tl.cam_segs.append(o)
        if tl.f > o["f1"]:
            log(f"  !! the panels overrun the orbit by {(tl.f - o['f1']) / FPS:.1f} s")
        tl.f = max(tl.f, o["f1"])
    tl.f_asm_end = tl.f
    rows = []
    if measure:
        installed = []
        for st in tl.steps:
            m = measure_step(B, parts, tl, st, installed)
            st["measure"] = m
            rows.append(m)
            installed += st["names"]
    B.close()
    return tl, rows, choices


def cam_move(a, b):
    fa, fb = np.asarray(a.focal, float), np.asarray(b.focal, float)
    da, db = np.asarray(a.pos, float) - fa, np.asarray(b.pos, float) - fb
    ang = math.acos(float(np.clip(da @ db / np.linalg.norm(da) / np.linalg.norm(db), -1, 1)))
    return ang + abs(math.log(np.linalg.norm(db) / np.linalg.norm(da))) + np.linalg.norm(fb - fa) / np.linalg.norm(da)


# ------------------------------------------------------------------------------------------------ measuring
def find_mates(parts, installed, names):
    gtm = [parts[n].tm for n in names]
    lo = np.min([g.bounds[0] for g in gtm], axis=0) - 2.0
    hi = np.max([g.bounds[1] for g in gtm], axis=0) + 2.0
    mates = []
    for n in installed:
        p = parts[n]
        if np.any(p.hi < lo) or np.any(p.lo > hi):
            continue
        r = S.feature_points(p, gtm)
        if r is not None:
            mates.append((n, r[0], r[1]))
    mates.sort(key=lambda m: -len(m[1]))
    return mates[:3]


_MATES = {}


def measure_at(B, parts, installed, names, poses, cam, mates, ghost=None):
    """One moment: the group's visible fraction and each mate's feature (strict, facing, facing share). With an
    empty `ghost`, what to ghost is found: every part covering more than 2 % of the group; then, while the group
    is under 75 % visible, the biggest remaining cover (0.5 % or more), several small ones can add up; then what
    covers 5 % or more of a mate's feature points on the side facing the camera."""
    lab_of = {n: 2 + i for i, n in enumerate(installed)}
    inv = {l: n for n, l in lab_of.items()}
    mate_names = [m[0] for m in mates]
    find = not ghost
    ghost = set() if ghost is None else set(ghost)

    def scene():
        items = [(n, parts[n].pd, None, lab_of[n]) for n in installed if n not in ghost]
        items += [(n, parts[n].pd, poses[n], 1) for n in names]
        return items, S.visible_fraction(B, items, 1, cam)
    items, v = scene()
    if find:
        for _ in range(6):
            new = {inv[l] for l, sh in v["occluders"].items() if sh >= GHOST_SHARE and l in inv} - set(mate_names)
            if not new:
                break
            ghost |= new
            items, v = scene()
        for _ in range(6):
            if v["fraction"] >= NEED_A + 0.05:
                break
            occ = sorted(((sh, inv[l]) for l, sh in v["occluders"].items() if l in inv and inv[l] not in mate_names
                          and inv[l] not in ghost and sh >= 0.005), reverse=True)
            if not occ:
                break
            ghost.add(occ[0][1])
            items, v = scene()
        if mates:
            items_nog = [it for it in items if it[3] != 1]
            lab = B.render(items_nog, cam)
            h, w = lab.shape
            add = set()
            for mn, pts, nrm in mates:
                col, row = B.project(pts, cam)
                to = np.asarray(cam.pos, float) - pts
                fac = np.einsum("ij,ij->i", nrm, to) >= math.sin(math.radians(10.0)) * np.linalg.norm(to, axis=1)
                ok = fac & (col >= 0) & (col < w) & (row >= 0) & (row < h)
                if ok.sum() < 3:
                    continue
                ls, cnt = np.unique(lab[row[ok], col[ok]], return_counts=True)
                for l, c in zip(ls, cnt):
                    if l in inv and l != lab_of[mn] and inv[l] not in mate_names and c / ok.sum() >= 0.05:
                        add.add(inv[l])
            if add:
                ghost |= add
                items, v = scene()
    items_nog = [it for it in items if it[3] != 1]
    lab = B.render(items_nog, cam) if mates else None
    feats = {}
    for mn, pts, nrm in mates:
        feats[mn] = S.feature_fraction(B, items_nog, lab_of[mn], pts, nrm, cam, lab=lab)
    return v, feats, ghost


def score_of(v, feats):
    ff = [f[1] for f in feats.values() if f[2] >= 0.15]
    fs = [f[2] for f in feats.values()]
    f_min = min(ff) if ff else (None if not feats else 0.0)
    fs_min = min(fs) if fs else 1.0
    sc = 0.6 * min(1.0, v["fraction"] / (NEED_A + 0.05)) + \
        0.25 * min(1.0, (1.0 if f_min is None else f_min) / (NEED_F + 0.04)) + 0.15 * min(1.0, fs_min / 0.6)
    return sc, f_min


def quick_measure(B, parts, installed, rec, cam):
    names = rec["names"]
    key = (rec["label"], len(installed))
    if key not in _MATES:
        _MATES[key] = find_mates(parts, installed, names)
    mates = _MATES[key]
    poses = {n: (S.rot_z_about(100.0, 33.0, rec["base_deg"]) if rec.get("base_deg") is not None
                 and n in door_names(names) else np.eye(4)) for n in names}
    v, feats, ghost = measure_at(B, parts, installed, names, poses, cam, mates, ghost=set())
    sc, f_min = score_of(v, feats)
    ok = v["fraction"] >= NEED_A + 0.05 and (f_min is None or f_min >= NEED_F + 0.04)   # with a margin
    return dict(ok=ok, score=sc - 0.05 * min(1.0, len(ghost) / 6), frac=v["fraction"], ff=f_min)


def measure_step(B, parts, tl, st, installed):
    """The group's visible fraction and its mates' features over the joint's frames (within 25 mm of its place, and
    the hold), from the camera of those frames, with what covers more than 2 % of the group ghosted."""
    names = st["names"]
    if st["kind"] == "grow":
        joint = [st["f1"], st["f_end"] - 1]
    else:
        joint = list(range(st["f_carry"], st["f_end"], 3)) + [st["f_end"] - 1]
    mates = find_mates(parts, installed, names)
    ghost = set()
    for kf in joint:                          # what the step ghosts: the union over its joint's frames (as drawn)
        poses = {n: step_pose(st, n, kf) for n in names}
        ghost |= measure_at(B, parts, installed, names, poses, tl.cam_at_frame(kf), mates, ghost=set())[2]
    fr, feats = [], {m[0]: [] for m in mates}
    for kf in joint:
        poses = {n: step_pose(st, n, kf) for n in names}
        v, fe, _ = measure_at(B, parts, installed, names, poses, tl.cam_at_frame(kf), mates, ghost=set(ghost) | {"-"})
        fr.append(v["fraction"])
        for mn, f in fe.items():
            feats[mn].append(f)
    fstrict = {m: round(min(x[0] for x in v), 3) for m, v in feats.items() if v}
    ffacing = {m: round(min(x[1] for x in v), 3) for m, v in feats.items() if v and min(x[2] for x in v) >= 0.15}
    fshare = {m: round(min(x[2] for x in v), 3) for m, v in feats.items() if v}
    rec = dict(step=st["label"], kind=st["kind"], parts=names, path=st.get("path"), t=round(st["f0"] / FPS, 2),
               visible_min=round(min(fr), 3), visible_median=round(float(np.median(fr)), 3), mates=[m[0] for m in mates],
               feature_strict=fstrict, feature_facing=ffacing, feature_facing_share=fshare,
               feature_min_strict=(min(fstrict.values()) if fstrict else None),
               feature_min_facing=(min(ffacing.values()) if ffacing else None),
               ghosted=sorted(ghost), joint_frames=len(joint))
    rec["pass_strict"] = bool(rec["visible_min"] >= NEED_A and (rec["feature_min_strict"] is None or
                                                               rec["feature_min_strict"] >= NEED_F))
    rec["pass_facing"] = bool(rec["visible_min"] >= NEED_A and (rec["feature_min_facing"] is None or
                                                               rec["feature_min_facing"] >= NEED_F))
    st["ghost"] = sorted(ghost)
    st["mates"] = [m[0] for m in mates]
    log(f"    measured {st['label']}: visible {rec['visible_min']:.2f}/{rec['visible_median']:.2f} features strict "
        f"{rec['feature_min_strict']} facing {rec['feature_min_facing']} ghost {len(ghost)} "
        f"{'PASS' if rec['pass_strict'] else 'pass (facing side)' if rec['pass_facing'] else 'FAIL'}")
    return rec


def audit(parts, tl, P):
    """The frame audit: every carried group re-checked at its drawn pose, every third frame and every frame of its
    last 25 mm, against what is installed at that moment (python-fcl, mover shrunk 0.3 mm, 1.5 mm allowed or the
    pair's own overlap at rest)."""
    W = S.World(parts)
    W.lim, W.skip = P.world.lim, P.world.skip
    checked, bad = 0, []
    for st in tl.steps:
        if st["kind"] == "insert" and not st.get("fade_in"):
            for k in range(st["f0"], st["f_seat"] + 1):
                if k < st["f_carry"] and (k - st["f0"]) % 3:
                    continue
                poses = {n: step_pose(st, n, k) for n in st["names"]}
                h = W.hits(st["names"], poses)
                checked += 1
                if h:
                    bad.append(dict(step=st["label"], frame=k, mover=h[0][0], other=h[0][1], depth=round(h[0][2], 2)))
        for n in st["names"]:
            W.put(n, step_pose(st, n, st["f_end"]))
    return dict(method=audit.__doc__.split(": ", 1)[1].replace("\n", " "), frames_checked=checked,
                pairs_too_deep=len(bad), pairs=bad[:20])


# ------------------------------------------------------------------------------------------------ the run
def deposition_schedule(t0):
    """Passes of the bed under the head: two slow layers of four 2.5 mm tracks (1 mm layers), then a time-lapse of
    full-width passes to 40 mm. Each pass: dict(t0, t1, zb, lh, v, w, dir)."""
    passes = []
    t = t0
    lh = 1.0
    for layer in range(2):
        for k in range(4):
            v = (-3.75 + 2.5 * k) * (1 if layer % 2 == 0 else -1)
            d = 1 if (layer * 4 + k) % 2 == 0 else -1
            passes.append(dict(t0=t, t1=t + 0.75, zb=layer * lh, lh=lh, v=v, w=2.5, dir=d, layer=layer, track=k,
                               ntrack=4))
            t += 0.75 + 0.08
    n = 24
    z = 2.0
    lh2 = (WALL["h"] - z) / n
    for i in range(n):
        dur = 0.5 - 0.28 * S.ease(min(1.0, i / 6.0))
        d = 1 if i % 2 == 0 else -1
        passes.append(dict(t0=t, t1=t + dur, zb=z, lh=lh2, v=0.0, w=WALL["v"], dir=d, layer=2 + i, track=0, ntrack=1))
        z += lh2
        t += dur + 0.03
    return passes


def build_run(tl, parts, B=None):
    """The run: door closed, front ghosted, argon purge, head down, laser and powder on, the wall grown, laser off,
    head up, a slow orbit of the wall."""
    cams = chapter_cams()
    t0 = tl.f / FPS + 0.2
    run = dict(t0=t0)
    run["unmute"] = (t0 - 0.2, t0 + 0.4)
    run["door"] = (t0 + 0.2, t0 + 2.1)
    run["ghost"] = (t0 + 2.1, t0 + 2.7)
    run["argon_rise"] = (t0 + 3.4, t0 + 6.6)
    run["argon_fade"] = (t0 + 6.6, t0 + 8.4)
    run["head_down"] = (t0 + 8.6, t0 + 10.6)
    close = S.cam_at((500, 425, 1108), -58, 17, 720, 30)
    mid = S.cam_at((500, 425, 1118), -58, 19, 930, 30)
    tl.move_cam(close, F(t0 + 0.3), 11.0)           # mostly a zoom (4800 -> 720 mm): slow, at a constant rate
    run["laser_on"] = t0 + 11.4
    passes = deposition_schedule(t0 + 11.75)
    run["passes"] = passes
    t_end = passes[-1]["t1"]
    run["laser_off"] = t_end + 0.05
    first_lapse = next(p for p in passes if p["ntrack"] == 1)
    tl.move_cam(mid, F(first_lapse["t0"] + 0.2), 4.5)
    run["cool"] = (t_end, t_end + 1.8)
    run["head_up"] = (t_end + 0.7, t_end + 2.3)
    orbit = dict(kind="orbit", f0=F(t_end + 0.9), f1=F(t_end + 7.4), center=(500, 425, 1118), az0=-58, az1=-120,
                 el0=19, el1=22, d0=930, d1=860, angle=30.0)
    orbit["a"] = tl.cam_at_frame(orbit["f0"])
    orbit["b"] = orbit_cam(orbit, 1.0)
    tl.cam_segs.append(orbit)
    tl.frames = F(t_end + 8.3)
    run["t_end"] = tl.frames / FPS
    return run


def run_ghosts(parts, tl, run, installed):
    """Parts that stand between the run's cameras and the build (front plate, door...): ghosted for the run."""
    import pyvista as pv
    B = S.IDBuffer(ID_SIZE)
    region = pv.Box(bounds=(400, 600, 330, 520, 1030, 1260)).triangulate()
    lab_of = {n: 2 + i for i, n in enumerate(installed)}
    inv = {l: n for n, l in lab_of.items()}
    found = {}
    fr = [F(run["laser_on"]) + k for k in range(0, tl.frames - F(run["laser_on"]), 20)]
    for kf in fr:
        cam = tl.cam_at_frame(kf)
        items = [(n, parts[n].pd, None, lab_of[n]) for n in installed if n not in found]
        items.append(("<region>", region, None, 1))
        for _ in range(3):
            v = S.visible_fraction(B, items, 1, cam)
            new = [inv[l] for l, sh in v["occluders"].items() if sh >= GHOST_SHARE and l in inv]
            if not new:
                break
            for n in new:
                found[n] = max(found.get(n, 0.0), v["occluders"][lab_of[n]])
            items = [it for it in items if it[0] not in found]
    B.close()
    front = [n for n in installed if re.search(r"^(Front door|Laser-safety window|Glove ports|Door hinges|Door interlock|"
                                               r"LED light bar|Chamber front plate)", n)]
    found.update({n: 1.0 for n in front})
    keep = [n for n in found if not re.search(r"^(Water-cooled|Powder|Protective|Focusing|Substrate|Low toe|Heater|"
                                              r"X carriage|Calcium|Ceramic|Cartridge|Type-K|Bellows|Fabric)", n)]
    return keep


# ------------------------------------------------------------------------------------------------ state at a frame
def door_deg_at(t, run):
    if run is None or t < run["door"][0]:
        return DOOR_OPEN
    return DOOR_OPEN * (1 - S.smoother((t - run["door"][0]) / (run["door"][1] - run["door"][0])))


def ramp(t, a, b):
    if b <= a:
        return 1.0 if t >= b else 0.0
    return S.ease((t - a) / (b - a))


def dep_state(t, run):
    """(z carriage, dx, dy, layers [(zb, lh, v, w, u0, u1)], pool (u, v, z) or None, hot) at time t of the run."""
    passes = run["passes"]
    zc = HOME_Z
    if t < run["head_down"][0]:
        zc = HOME_Z
    elif t < run["head_down"][1]:
        zc = HOME_Z * (1 - S.smoother((t - run["head_down"][0]) / (run["head_down"][1] - run["head_down"][0])))
    else:
        zc = 0.0
    done = []
    pool = None
    dx = dy = 0.0
    half = WALL["u"] / 2
    if t >= passes[0]["t0"]:
        cur = None
        for p in passes:
            if t >= p["t1"]:
                done.append(p)
            elif t >= p["t0"]:
                cur = p
                break
            else:
                break
        if cur is None and done and t < passes[-1]["t1"]:
            nxt = passes[len(done)]                       # between passes: travel to the next track
            prv = done[-1]
            u_end = half * prv["dir"]
            u_nx = -half * nxt["dir"]
            s = S.ease((t - prv["t1"]) / max(1e-6, nxt["t0"] - prv["t1"]))
            u = u_end + (u_nx - u_end) * s
            v = prv["v"] + (nxt["v"] - prv["v"]) * s
            z_top = prv["zb"] + prv["lh"]
            zc = prv["zb"] + (nxt["zb"] - prv["zb"]) * s
            dx, dy = -u, -v
            pool = (u, v, z_top, 0.6)
        elif cur is not None:
            s = (t - cur["t0"]) / (cur["t1"] - cur["t0"])
            u0 = -half * cur["dir"]
            u = u0 + 2 * half * cur["dir"] * s
            dx, dy = -u, -cur["v"]
            zc = cur["zb"]
            pool = (u, cur["v"], cur["zb"] + cur["lh"], 1.0)
            done = done + [dict(cur, partial=(u0, u))]
        elif done:
            last = done[-1]
            zc = last["zb"] + last["lh"]
            u_end = half * last["dir"]
            k = min(1.0, (t - last["t1"]) / 0.8)
            dx, dy = -u_end * (1 - S.ease(k)), 0.0
    if t >= run["head_up"][0]:
        zc = WALL["h"] + 50.0 * S.smoother((t - run["head_up"][0]) / (run["head_up"][1] - run["head_up"][0]))
    return zc, dx, dy, done, pool


# ------------------------------------------------------------------------------------------------ rendering
class Renderer:
    def __init__(self, parts, tl, run, size, ghosts_run):
        import pyvista as pv
        from vtkmodules.vtkRenderingCore import vtkLight
        self.pv = pv
        self.parts, self.tl, self.run = parts, tl, run
        self.W, self.H = size
        self.ghosts_run = set(ghosts_run)
        pv.OFF_SCREEN = True
        pl = S.make_plotter((self.W, self.H), lighting="none")
        pl.set_background(tuple(BG))
        pl.enable_depth_peeling(number_of_peels=6, occlusion_ratio=0.0)
        try:
            pl.enable_anti_aliasing("fxaa")
        except Exception:
            pass
        self.pl = pl
        c = np.array([600.0, 425.0, 900.0])
        for pos, inten, col in (((c[0] + 3000, c[1] - 4200, 5200), 0.62, (1.0, 0.99, 0.97)),
                                ((c[0] - 4200, c[1] - 2200, 2600), 0.34, (0.95, 0.97, 1.0)),
                                ((c[0] + 800, c[1] + 4500, 3800), 0.26, (1.0, 1.0, 1.0)),
                                ((c[0] + 200, c[1] - 600, 6000), 0.20, (1.0, 1.0, 1.0)),
                                ((c[0] - 600, c[1] - 1800, -3500), 0.24, (1.0, 0.99, 0.97))):
            L = pv.Light(position=pos, focal_point=tuple(c), color=col, intensity=inten, light_type="scene light")
            pl.add_light(L)
        hl = pv.Light(light_type="headlight", intensity=0.22)
        pl.add_light(hl)
        self.glow = pv.Light(position=(500, 425, 1100), focal_point=(500, 425, 1000), color=(1.0, 0.58, 0.28),
                             intensity=0.0, light_type="scene light", positional=True)
        self.glow.SetConeAngle(90.0)
        self.glow.SetAttenuationValues(1.0, 0.0, 6e-5)
        pl.add_light(self.glow)
        self._floor()
        self.act, self.edge, self.pdl = {}, {}, {}
        for n, p in parts.items():
            pd = p.pd.copy() if (p.spine_s is not None or p.group in ("flexz",)) else p.pd
            self.pdl[n] = pd
            spec = 0.45 if p.sub in ("build",) or re.search(r"(?i)copper|nozzle|substrate", n) else 0.22
            a = pl.add_mesh(pd, color=tuple(p.rgb), opacity=p.op, smooth_shading=False, ambient=0.30, diffuse=0.72,
                            specular=spec, specular_power=28, show_scalar_bar=False, name=f"p:{n}")
            a.SetVisibility(False)
            self.act[n] = a
            if p.spine_s is None and len(p.F) < 20000 and p.group not in ("flexxy", "flexy"):
                e = p.pd.extract_feature_edges(feature_angle=35.0, boundary_edges=True, non_manifold_edges=False,
                                               manifold_edges=False)
                if e.n_cells:
                    ea = pl.add_mesh(e, color=(0.22, 0.24, 0.27), line_width=1.0, opacity=0.38, lighting=False,
                                     name=f"e:{n}")
                    ea.SetVisibility(False)
                    self.edge[n] = ea
        if run is not None:
            self._run_actors()
        self.line_order = {}
        for n, p in parts.items():
            if p.spine_s is not None:
                self.line_order[n] = None
        self._cur_faces = {}
        self._shot()                             # the first image opens the window: until then render() draws nothing

    def _shot(self):
        """pl.render() then the picture; PyVista 0.49 reads the front buffer, so render first. Retried once when
        the window is reported not current (seen under xvfb when the first picture is taken)."""
        for i in range(3):
            try:
                self.pl.render()
                return np.asarray(self.pl.screenshot(return_img=True))[:, :, :3]
            except Exception as e:                   # RenderWindowUnavailable
                if i == 2:
                    raise
                self.pl.render_window.MakeCurrent()

    # -- floor: a disc fading into the background, with a soft contact shadow under the machine
    def _floor(self):
        pv = self.pv
        R = 4200.0
        nr, na = 70, 160
        r = np.linspace(0, R, nr)
        a = np.linspace(0, 2 * np.pi, na, endpoint=False)
        cx, cy = 600.0, 425.0
        P = [(cx, cy, 0.0)]
        for ri in r[1:]:
            for ai in a:
                P.append((cx + ri * math.cos(ai), cy + ri * math.sin(ai), 0.0))
        P = np.array(P)
        faces = []
        for j in range(na):
            faces.append([3, 0, 1 + j, 1 + (j + 1) % na])
        for i in range(nr - 2):
            for j in range(na):
                a0 = 1 + i * na + j
                a1 = 1 + i * na + (j + 1) % na
                b0, b1 = a0 + na, a1 + na
                faces += [[3, a0, b0, b1], [3, a0, b1, a1]]
        pd = pv.PolyData(P, np.array(faces).ravel())
        rr = np.linalg.norm(P[:, :2] - (cx, cy), axis=1)
        fade = np.clip((rr - 1600) / (R - 1600), 0, 1)
        fade = fade * fade * (3 - 2 * fade)
        base = np.array([0.885, 0.888, 0.893])
        self.floor_base = base[None, :] * (1 - fade[:, None]) + BG[None, :] * fade[:, None]
        from math import erf
        verf = np.vectorize(erf)

        def box(x0, x1, y0, y1, s):
            return 0.25 * (verf((P[:, 0] - x0) / s) - verf((P[:, 0] - x1) / s)) * \
                   (verf((P[:, 1] - y0) / s) - verf((P[:, 1] - y1) / s))
        self.shadow = 0.20 * box(-20, 1020, -20, 870, 140.0) + 0.07 * box(980, 1330, 0, 850, 160.0)
        self.floor_pd = pd
        pd.point_data["rgb"] = (self.floor_base * 255).astype(np.uint8)
        self.floor_act = self.pl.add_mesh(pd, scalars="rgb", rgb=True, lighting=False, show_scalar_bar=False,
                                          name="floor")
        self.shadow_k = -1.0

    def set_shadow(self, k):
        if abs(k - self.shadow_k) < 1e-3:
            return
        self.shadow_k = k
        col = self.floor_base * (1 - k * self.shadow[:, None])
        self.floor_pd.point_data["rgb"] = (np.clip(col, 0, 1) * 255).astype(np.uint8)
        self.floor_pd.Modified()

    def _run_actors(self):
        pv, pl = self.pv, self.pl
        # the growing wall: completed layers as stacked slabs (two copper tints), the layer in progress, hot zone
        self.wall_pd = pv.PolyData()
        self.wall_act = None
        # melt pool and its glow
        self.pool = pl.add_mesh(pv.Sphere(radius=1.0, theta_resolution=20, phi_resolution=14), color=(1.0, 0.93, 0.62),
                                lighting=False, name="pool")
        self.halo = []
        for r, op, col in ((3.6, 0.62, (1.0, 0.74, 0.30)), (7.5, 0.26, (1.0, 0.54, 0.15)), (14.0, 0.10, (1.0, 0.44, 0.1))):
            h = pl.add_mesh(pv.Sphere(radius=r, theta_resolution=24, phi_resolution=16), color=col, opacity=op,
                            lighting=False, name=f"halo{r}")
            self.halo.append((h, op))
        # beam: a hot core and a red glow, from the nozzle tip to the pool
        self.beam_core = pl.add_mesh(self._frustum(1.0, 0.5), color=(1.0, 0.97, 0.9), opacity=0.9, lighting=False,
                                     name="beam-core")
        self.beam_glow = pl.add_mesh(self._frustum(3.2, 1.5), color=(1.0, 0.36, 0.16), opacity=0.38, lighting=False,
                                     name="beam-glow")
        # powder: four jets converging to the powder focus
        rng = np.random.default_rng(7)
        N = 1100
        self.pw = dict(jet=rng.integers(0, 4, N), ph=rng.random(N), jit=rng.normal(size=(N, 2)), sp=0.8 + 0.4 * rng.random(N),
                       fate=rng.random(N), sc=rng.normal(size=(N, 3)))
        self.pw_pd = pv.PolyData(np.zeros((N, 3)))
        self.pw_pd.point_data["rgb"] = np.zeros((N, 3), np.uint8)
        self.pw_act = pl.add_mesh(self.pw_pd, scalars="rgb", rgb=True, render_points_as_spheres=True,
                                  point_size=max(2.0, 4.6 * self.H / 1080), lighting=False, name="powder")
        M = 60
        self.sp = dict(ph=rng.random(M), v=rng.normal(size=(M, 3)), life=0.25 + 0.3 * rng.random(M))
        self.sp_pd = pv.PolyData(np.zeros((M, 3)))
        self.sp_pd.point_data["rgb"] = np.zeros((M, 3), np.uint8)
        self.sp_act = pl.add_mesh(self.sp_pd, scalars="rgb", rgb=True, render_points_as_spheres=True,
                                  point_size=max(1.5, 2.6 * self.H / 1080), lighting=False, name="spatter")
        # argon: a pale blue volume filling the chamber from the floor up
        self.argon_pd = pv.Box(bounds=(78, 922, 53, 797, 850, 851)).triangulate()
        self.argon_act = pl.add_mesh(self.argon_pd, color=(0.50, 0.72, 1.0), opacity=0.0, lighting=False, name="argon")
        for a in [self.pool, self.beam_core, self.beam_glow, self.pw_act, self.sp_act, self.argon_act] + \
                 [h for h, _ in self.halo]:
            a.SetVisibility(False)

    def _frustum(self, r0, r1, n=18):
        pv = self.pv
        a = np.linspace(0, 2 * np.pi, n, endpoint=False)
        top = np.c_[r0 * np.cos(a), r0 * np.sin(a), np.ones(n)]
        bot = np.c_[r1 * np.cos(a), r1 * np.sin(a), np.zeros(n)]
        P = np.vstack([bot, top])
        faces = []
        for j in range(n):
            k = (j + 1) % n
            faces += [[3, j, k, n + k], [3, j, n + k, n + j]]
        return pv.PolyData(P, np.array(faces).ravel())

    # -- one frame
    def state_parts(self, k):
        """name -> (M or None, mute, opacity, faces_k or None) for frame k."""
        tl, run = self.tl, self.run
        t = k / FPS
        out = {}
        gm = 0.0
        a0 = tl.steps[0]["f0"] if tl.steps else 0
        if k >= a0:
            gm = MUTE * ramp(k, a0, a0 + F(0.6))
        if run is not None:
            gm *= 1 - ramp(t, *run["unmute"])
        active = None
        for st in tl.steps:
            if st["f0"] <= k < st["f_end"] + F(0.35):
                active = st
        zc, dx, dy, done, pool = (HOME_Z, 0.0, 0.0, [], None)
        if run is not None and t >= run["t0"]:
            zc, dx, dy, done, pool = dep_state(t, run)
        dz = zc - HOME_Z
        deg = door_deg_at(t, run)
        g_run = ramp(t, *run["ghost"]) if run is not None else 0.0
        for st in tl.steps:
            focus_names = set(st["names"]) | set(st.get("mates", []))
            f_in = ramp(k, st["f0"], st["f0"] + F(0.3))
            f_out = 1 - ramp(k, st["f_end"], st["f_end"] + F(0.35))
            focus = min(f_in, f_out) if st["f0"] <= k else 0.0
            ghost_k = focus
            for n in st["names"]:
                M = step_pose(st, n, k)
                if M is None:
                    continue
                p = self.parts[n]
                faces_k = None
                op = p.op
                if st["kind"] == "grow":
                    s_cut = p.spine_len * S.ease((k - st["f0"]) / max(1, st["f1"] - st["f0"])) if k < st["f1"] else None
                    faces_k = s_cut
                if st["kind"] == "insert" and st.get("fade_in"):
                    op = p.op * ramp(k, st["f0"], st["f_seat"])
                elif st["kind"] in ("insert", "multi") and k < st["f0"] + 5:
                    op = p.op * (k - st["f0"] + 1) / 6.0
                # placed parts follow the machine's motion during the run
                if k >= st.get("f_seat", st.get("f1", 0)):
                    M = self.motion(n, M, dx, dy, dz, deg)
                out[n] = [M, gm, op, faces_k]
            for n in focus_names:
                if n in out and focus > 0:
                    out[n][1] = gm * (1 - focus)
            for n in st.get("ghost", []):
                if n in out and ghost_k > 0:
                    out[n][2] = out[n][2] * (1 - ghost_k) + min(out[n][2], GHOST_OP) * ghost_k
        if g_run > 0:
            for n in self.ghosts_run:
                if n in out:
                    out[n][2] = out[n][2] * (1 - g_run) + min(out[n][2], GHOST_RUN) * g_run
        return out, dict(zc=zc, dx=dx, dy=dy, done=done, pool=pool, dz=dz)

    def motion(self, n, M, dx, dy, dz, deg):
        p = self.parts[n]
        g = p.group
        if g == "xy":
            return S.T((dx, dy, 0)) @ M
        if g == "y":
            return S.T((0, dy, 0)) @ M
        if g == "z":
            return S.T((0, 0, dz)) @ M
        if g == "bellows":
            lo, hi = p.lo[2], p.hi[2]
            sz = (hi - lo + dz) / (hi - lo)
            A = np.eye(4)
            A[2, 2] = sz
            A[2, 3] = lo - sz * lo
            return A @ M
        if g == "door":
            return S.rot_z_about(100.0, 33.0, deg)
        if g in ("flexxy", "flexy"):
            return M          # the covers are re-shaped in draw() (they stretch with the carriage)
        return M

    def draw(self, k):
        pv, pl = self.pv, self.pl
        t = k / FPS
        sp, info = self.state_parts(k)
        # shadow: with the frame's arrival
        st0 = self.tl.steps[0] if self.tl.steps else None
        if st0 is not None:
            self.set_shadow(ramp(k, st0["f0"] + F(0.4), st0["f_seat"]))
        for n, a in self.act.items():
            p = self.parts[n]
            e = self.edge.get(n)
            s = sp.get(n)
            vis = s is not None and s[2] > 0.004
            a.SetVisibility(vis)
            if e is not None:
                e.SetVisibility(vis)
            if not vis:
                continue
            M, m, op, faces_k = s
            rgb = p.rgb * (1 - m) + S.MUTE_TO * m
            pr = a.GetProperty()
            pr.SetColor(*map(float, rgb))
            pr.SetOpacity(float(op))
            if p.group in ("flexxy", "flexy") and (abs(info["dx"]) > 1e-6 or abs(info["dy"]) > 1e-6):
                self._covers(n, info["dx"], info["dy"])
                M = np.eye(4)
            if p.spine_s is not None:
                self._line(n, faces_k, info["dz"] if p.group == "flexz" else 0.0)
            a.user_matrix = M if M is not None else np.eye(4)
            if e is not None:
                e.user_matrix = a.user_matrix
                ep = e.GetProperty()
                ep.SetOpacity(float(0.38 * min(1.0, op / max(p.op, 1e-6)) * (0.7 if m > 0.3 else 1.0)))
        if self.run is not None:
            self._run_effects(t, info)
        cam = self.tl.cam_at_frame(k)
        c = pl.camera
        c.position, c.focal_point, c.up = cam.pos, cam.focal, cam.up
        c.view_angle = cam.angle
        d = float(np.linalg.norm(np.asarray(cam.pos) - np.asarray(cam.focal)))
        c.clipping_range = (max(5.0, d * 0.02), d * 6 + 9000)
        return self._shot()

    def _covers(self, n, dx, dy):
        """Bellows covers stretch with the carriage: each cover's far end stays, its near end follows."""
        p = self.parts[n]
        pd = self.pdl[n]
        if pd is p.pd:
            pd = p.pd.copy()
            self.pdl[n] = pd
            self.act[n].GetMapper().SetInputData(pd)
        V = p.V.copy()
        ax, d, mid = (0, dx, HEAD_XY[0]) if p.group == "flexxy" else (1, dy, HEAD_XY[1])
        if p.group == "flexxy":
            V[:, 1] += dy                                             # the X covers ride on the Y carriage
        for near_lo in (True, False):
            sel = (p.V[:, ax] < mid) if near_lo else (p.V[:, ax] > mid)
            if not sel.any():
                continue
            lo, hi = p.V[sel, ax].min(), p.V[sel, ax].max()
            if near_lo:                                               # far end lo stays, near end hi follows
                s = (hi + d - lo) / (hi - lo)
                V[sel, ax] = lo + (p.V[sel, ax] - lo) * s
            else:                                                     # far end hi stays, near end lo follows
                s = (hi - (lo + d)) / (hi - lo)
                V[sel, ax] = hi - (hi - p.V[sel, ax]) * s
        pd.points = V.astype(np.float32)

    def _line(self, n, s_cut, dz):
        """A line laid along its spine (s_cut: arc length laid so far, None = all) and bent with the head (dz)."""
        p = self.parts[n]
        pd = self.pdl[n]
        if not hasattr(self, "_lines"):
            self._lines = {}
        if n not in self._lines:
            hint = None
            for st in self.tl.steps:
                if n in st["names"] and st.get("start") is not None:
                    hint = np.asarray(st["start"], float)
            e0, e1 = (np.asarray(e, float) for e in p.spine_ends)      # spine_s is 0 at e0
            s = p.spine_s.copy()
            if hint is not None and np.linalg.norm(e1 - hint) < np.linalg.norm(e0 - hint):
                s = p.spine_len - s                                     # laid from e1
            fmax = s[p.F].max(1)
            order = np.argsort(fmax, kind="stable")
            # the head's motion bends the line: weight 0 at the far end, 1 at the end nearer the head
            hz = np.array([HEAD_XY[0], HEAD_XY[1], 1600.0])
            sw = (p.spine_len - p.spine_s) if np.linalg.norm(e0 - hz) < np.linalg.norm(e1 - hz) else p.spine_s
            u = np.clip(sw / p.spine_len, 0, 1)
            self._lines[n] = dict(order=order, fsorted=fmax[order], w=u * u * (3 - 2 * u), faces=p.F[order])
        L = self._lines[n]
        key = (None if s_cut is None else round(float(s_cut), 1), round(float(dz), 2))
        if self._cur_faces.get(n) == key:
            return
        self._cur_faces[n] = key
        kf = len(L["faces"]) if s_cut is None else int(np.searchsorted(L["fsorted"], s_cut, side="right"))
        V = p.V.copy()
        if abs(dz) > 1e-6:
            V[:, 2] += dz * L["w"]
        f = L["faces"][:max(kf, 1)]
        pd.points = V.astype(np.float32)
        pd.faces = np.hstack([np.full((len(f), 1), 3, np.int64), f]).ravel()

    def _run_effects(self, t, info):
        pv, pl, run = self.pv, self.pl, self.run
        # argon
        ar = 0.0
        if t >= run["argon_rise"][0]:
            zt = 850 + 600 * S.smoother((t - run["argon_rise"][0]) / (run["argon_rise"][1] - run["argon_rise"][0]))
            ar = 0.17 * (1 - ramp(t, *run["argon_fade"]))
            b = pv.Box(bounds=(78, 922, 53, 797, 850, max(851.0, zt))).triangulate()
            self.argon_pd.points = b.points
        self.argon_act.SetVisibility(ar > 0.003)
        self.argon_act.GetProperty().SetOpacity(float(ar))
        # the wall
        dx, dy = info["dx"], info["dy"]
        cool = ramp(t, *run["cool"])
        laser = 0.0
        if run["laser_on"] <= t < run["laser_off"]:
            laser = min(1.0, (t - run["laser_on"]) / 0.25)
        elif t >= run["laser_off"]:
            laser = max(0.0, 1 - (t - run["laser_off"]) / 0.2)
        self._wall(info["done"], dx, dy, info["pool"], cool, t)
        tip = TIP0 + info["zc"]
        pool = info["pool"]
        on = laser > 0.01 and pool is not None
        if on:
            u, v, zt, strength = pool
            P = np.array([HEAD_XY[0], HEAD_XY[1], SUB_TOP + zt - 0.25])
            self.pool.user_matrix = S.T(P) @ np.diag([3.0, 2.5, 1.1, 1.0])
            for h, op in self.halo:
                h.user_matrix = S.T(P)
                h.GetProperty().SetOpacity(float(op * laser * strength))
            L = tip - P[2]
            for b in (self.beam_core, self.beam_glow):
                b.user_matrix = S.T(P) @ np.diag([1.0, 1.0, L, 1.0])
            self.beam_core.GetProperty().SetOpacity(float(0.9 * laser))
            self.beam_glow.GetProperty().SetOpacity(float(0.38 * laser))
            self.glow.position = tuple(P + (0, 0, 4.0))
            self.glow.focal_point = tuple(P - (0, 0, 10.0))
            self.glow.intensity = float(1.1 * laser * strength)
        else:
            self.glow.intensity = 0.0
        for a in [self.pool, self.beam_core, self.beam_glow] + [h for h, _ in self.halo]:
            a.SetVisibility(bool(on))
        self._powder(t, tip, pool, laser)

    def _wall(self, done, dx, dy, pool, cool, t):
        pv, pl = self.pv, self.pl
        half_u, half_v = WALL["u"] / 2, WALL["v"] / 2
        boxes = []
        # completed: group the slow layers' tracks, the time-lapse passes as slabs
        for p in done:
            if "partial" in p:
                u0, u1 = sorted(p["partial"])
            else:
                u0, u1 = -half_u, half_u
            if u1 - u0 < 0.05:
                continue
            v0, v1 = p["v"] - p["w"] / 2, p["v"] + p["w"] / 2
            boxes.append((u0, u1, v0, v1, p["zb"], p["zb"] + p["lh"], p))
        if not boxes:
            if self.wall_act is not None:
                self.wall_act.SetVisibility(False)
            return
        P_all, F_all, C_all = [], [], []
        o = 0
        copper = np.array([0.72, 0.45, 0.22])
        copper2 = np.array([0.64, 0.40, 0.19])
        for (u0, u1, v0, v1, z0, z1, p) in boxes:
            nseg = 1
            hot_len = 14.0
            cur = "partial" in p
            if cur:
                nseg = 8
            us = np.linspace(u0, u1, nseg + 1)
            for i in range(nseg):
                a0, a1 = us[i], us[i + 1]
                P = np.array([[a0, v0, z0], [a1, v0, z0], [a1, v1, z0], [a0, v1, z0],
                              [a0, v0, z1], [a1, v0, z1], [a1, v1, z1], [a0, v1, z1]], float)
                Fb = np.array([[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7], [0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5],
                               [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7]]) + o
                o += 8
                base = copper if (p["layer"] % 2 == 0) else copper2
                col = base.copy()
                if cur and pool is not None:
                    um = (a0 + a1) / 2
                    dist = abs(pool[0] - um)
                    heat = math.exp(-dist / 5.0)
                    col = base * (1 - heat) + np.array([1.0, 0.55, 0.16]) * heat
                # the top of a fast-built wall stays hot until it cools at the end
                top_heat = 0.0
                if p.get("ntrack", 5) == 1:
                    top_age = (t - p["t1"]) if t >= p["t1"] else 0.0
                    top_heat = math.exp(-top_age / 0.9) * 0.55 * (1 - cool)
                if top_heat > 0:
                    col = col * (1 - top_heat) + np.array([0.95, 0.35, 0.08]) * top_heat
                P_all.append(P)
                F_all.append(Fb)
                C_all.append(np.repeat(col[None, :], 8, 0))
        P = np.vstack(P_all)
        P[:, 0] += HEAD_XY[0] + dx
        P[:, 1] += HEAD_XY[1] + dy
        P[:, 2] += SUB_TOP
        Fm = np.vstack(F_all)
        pd = pv.PolyData(P.astype(np.float32), np.hstack([np.full((len(Fm), 1), 3), Fm]).ravel())
        pd.point_data["rgb"] = (np.clip(np.vstack(C_all), 0, 1) * 255).astype(np.uint8)
        if self.wall_act is None:
            self.wall_act = pl.add_mesh(pd, scalars="rgb", rgb=True, smooth_shading=False, ambient=0.32, diffuse=0.72,
                                        specular=0.45, specular_power=30, show_scalar_bar=False, name="wall")
            self.wall_mesh = pd
        else:
            self.wall_mesh.copy_from(pd)
        self.wall_act.SetVisibility(True)

    def _powder(self, t, tip, pool, laser):
        run = self.run
        on_t, off_t = run["laser_on"] - 0.15, run["laser_off"]
        N = len(self.pw["ph"])
        pts = np.zeros((N, 3))
        col = np.zeros((N, 3))
        park = np.array([HEAD_XY[0], HEAD_XY[1], tip + 30.0])           # inside the nozzle body: hidden
        if t < on_t or t > off_t + 0.6 or pool is None and t < off_t:
            self.pw_act.SetVisibility(False)
            self.sp_act.SetVisibility(False)
            return
        z_surf = SUB_TOP + (pool[2] if pool is not None else WALL["h"])
        focus = np.array([HEAD_XY[0], HEAD_XY[1], tip - 14.0])
        travel = 0.36
        ang = np.radians(45 + 90 * self.pw["jet"])
        E = np.c_[HEAD_XY[0] + 6.5 * np.cos(ang), HEAD_XY[1] + 6.5 * np.sin(ang), np.full(N, tip - 0.3)]
        age = (t - on_t) / travel * self.pw["sp"] + self.pw["ph"]
        s = np.mod(age, 1.0) * 1.15
        born = t - (np.mod(age, 1.0)) * travel / self.pw["sp"]
        alive = (born >= on_t) & (born <= off_t)
        d = focus - E
        frac = np.clip(s, 0, 1)[:, None]
        P = E + d * frac
        spread = 0.25 + 1.3 * frac[:, 0]
        lat = np.c_[self.pw["jit"] * spread[:, None], np.zeros(N)]
        P[:, :2] += lat[:, :2]
        below = P[:, 2] < z_surf
        # at the surface: most are caught by the pool, the rest scatter outward and fade
        sc = below & (self.pw["fate"] > 0.72)
        if sc.any():
            k = (z_surf - P[sc, 2]) / 2.0
            P[sc, :2] += self.pw["sc"][sc, :2] * (2.0 + 6.0 * k[:, None])
            P[sc, 2] = z_surf + 0.6 + 1.5 * np.abs(self.pw["sc"][sc, 2]) * k
        gone = below & ~sc | (s > 1.12)
        heat = np.clip((frac[:, 0] - 0.55) / 0.45, 0, 1) ** 1.5
        c0 = np.array([0.93, 0.86, 0.70])
        c1 = np.array([1.0, 0.80, 0.42])
        col = c0[None, :] * (1 - heat[:, None]) + c1[None, :] * heat[:, None]
        hide = ~alive | gone
        P[hide] = park
        self.pw_pd.points = P.astype(np.float32)
        self.pw_pd.point_data["rgb"] = (np.clip(col, 0, 1) * 255).astype(np.uint8)
        self.pw_pd.Modified()
        self.pw_act.SetVisibility(True)
        # spatter from the pool
        M = len(self.sp["ph"])
        if pool is not None and laser > 0.2:
            Pp = np.array([HEAD_XY[0], HEAD_XY[1], z_surf + 0.5])
            life = self.sp["life"]
            a = np.mod(t / life + self.sp["ph"], 1.0)
            tt = a * life
            v = self.sp["v"] * np.array([70.0, 70.0, 0.0]) + np.c_[np.zeros((M, 2)), 60 + 90 * np.abs(self.sp["v"][:, 2])]
            Q = Pp + v * tt[:, None] + np.c_[np.zeros((M, 2)), -500.0 * tt ** 2]
            hot = 1 - a
            cc = np.array([1.0, 0.95, 0.7])[None, :] * hot[:, None] + np.array([1.0, 0.45, 0.1])[None, :] * (1 - hot[:, None])
            under = Q[:, 2] < z_surf
            Q[under] = park
            self.sp_pd.points = Q.astype(np.float32)
            self.sp_pd.point_data["rgb"] = (np.clip(cc, 0, 1) * 255).astype(np.uint8)
            self.sp_pd.Modified()
            self.sp_act.SetVisibility(True)
        else:
            self.sp_act.SetVisibility(False)

    def close(self):
        self.pl.close()


# ------------------------------------------------------------------------------------------------ plan I/O
def save_plan(tl, run, swing, ghosts_run, rows, rest, aud, choices, path):
    def cam(c):
        return c.as_dict()
    segs = []
    for s in tl.cam_segs:
        d = {k: v for k, v in s.items() if k not in ("a", "b")}
        d["a"], d["b"] = cam(s["a"]), cam(s["b"])
        segs.append(d)
    plan = dict(fps=FPS, frames=tl.frames, steps=tl.steps, cam0=cam(tl.cam0), cam_segs=segs, run=run, swing=swing,
                ghosts_run=ghosts_run, f_asm_end=tl.f_asm_end)
    enc = (lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
    path.write_text(json.dumps(plan, indent=1, default=enc))
    vis = dict(need=dict(active=NEED_A, feature=NEED_F), id_buffer=list(ID_SIZE), fps=FPS, steps=rows,
               camera_choices=choices, frame_audit=aud, rest_overlaps=rest, door_swing=swing,
               ghosted_for_run=ghosts_run,
               method="ID buffer (each part in its own flat color, 384 x 216, the picture's aspect): the group's "
                      "visible pixels in the full scene over its pixels drawn alone (the frame's edges count), every "
                      "third frame of its last 25 mm and the hold (a laid line: when laid, and the hold); parts "
                      "covering over 2 % of it ghosted (18 % opacity in the picture) and seen through. Features: up "
                      "to 200 points on each of its (up to 3) mates within 2 mm of it, on faces turned toward it; a "
                      "point is seen when its face turns 10 deg or more toward the camera and its pixel shows the "
                      "mate (the group seen through). strict = share of all points; facing = share of the points on "
                      "faces turned toward the camera, for mates with at least 15 % of points so turned")
    (HERE / "visibility.json").write_text(json.dumps(vis, indent=1, default=enc))


def load_plan(path):
    plan = json.loads(path.read_text())
    tl = Timeline()
    tl.steps = plan["steps"]
    tl.cam0 = S.Cam.from_dict(plan["cam0"])
    for s in plan["cam_segs"]:
        s["a"], s["b"] = S.Cam.from_dict(s["a"]), S.Cam.from_dict(s["b"])
        tl.cam_segs.append(s)
    tl.frames = plan["frames"]
    tl.f_asm_end = plan["f_asm_end"]
    return tl, plan["run"], plan["swing"], plan["ghosts_run"]


def cmd_plan(args):
    WORK.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    parts, meta = S.load_scene(CAD)
    log(f"loaded {len(parts)} parts from {CAD}")
    recs, P, swing = plan_assembly(parts, meta)
    log(f"planned {len(recs)} steps ({time.time() - t0:.0f} s)")
    tl, rows, choices = build_timeline(parts, recs, measure=("--no-measure" not in args))
    aud = audit(parts, tl, P)
    log(f"frame audit: {aud['frames_checked']} frames, {aud['pairs_too_deep']} too deep")
    run = build_run(tl, parts)
    ghosts_run = run_ghosts(parts, tl, run, P.installed)
    log(f"ghosted for the run: {ghosts_run}")
    save_plan(tl, run, swing, ghosts_run, rows, P.rest, aud, choices, WORK / "plan.json")
    log(f"plan: {tl.frames} frames ({tl.frames / FPS:.1f} s), assembly ends at {tl.f_asm_end / FPS:.1f} s; "
        f"{time.time() - t0:.0f} s")


def parse_size(args, default):
    for i, a in enumerate(args):
        if a == "--size":
            w, h = args[i + 1].split("x")
            return int(w), int(h)
    return default


def get_arg(args, name, default=None):
    for i, a in enumerate(args):
        if a == name:
            return args[i + 1]
    return default


def cmd_stills(args):
    from PIL import Image
    size = parse_size(args, (640, 360))
    parts, meta = S.load_scene(CAD)
    tl, run, swing, gr = load_plan(WORK / "plan.json")
    frames = [int(x) for x in get_arg(args, "--frames", "0").split(",")]
    R = Renderer(parts, tl, run, size, gr)
    ims = []
    for k in frames:
        t = time.time()
        ims.append(Image.fromarray(R.draw(min(k, tl.frames - 1))))
        log(f"  frame {k}: {time.time() - t:.2f} s")
    R.close()
    out = Path(get_arg(args, "--out", WORK / "stills.jpg"))
    cols = int(get_arg(args, "--cols", 3))
    tw, th = size
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * th), "white")
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % cols) * tw, (i // cols) * th))
    sheet.save(out, quality=88)
    log(f"  {out}")


def ffmpeg():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def cmd_render(args):
    size = parse_size(args, (1920, 1080))
    parts, meta = S.load_scene(CAD)
    tl, run, swing, gr = load_plan(WORK / "plan.json")
    a, b = (int(x) for x in get_arg(args, "--range", f"0:{tl.frames}").split(":"))
    b = min(b, tl.frames)
    R = Renderer(parts, tl, run, size, gr)
    out = WORK / f"seg-{a:05d}.mp4"
    cmd = [ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{size[0]}x{size[1]}",
           "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt",
           "yuv420p", str(out)]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    for k in range(a, b):
        img = R.draw(k)
        ff.stdin.write(np.ascontiguousarray(img).tobytes())
        if (k - a) % 150 == 0:
            log(f"    frame {k} ({k - a}/{b - a}, {time.time() - t0:.0f} s)")
    ff.stdin.close()
    ff.wait()
    R.close()
    (WORK / f"seg-{a:05d}.done").write_text(f"{a}:{b} {time.time() - t0:.0f} s")
    log(f"  {out}: frames {a}-{b}, {time.time() - t0:.0f} s")


def cmd_encode(args):
    from PIL import Image
    segs = sorted(WORK.glob("seg-*.mp4"))
    lst = WORK / "segs.txt"
    lst.write_text("".join(f"file '{s}'\n" for s in segs))
    out = HERE / "cuded1-assembly-run.mp4"
    crf = get_arg(args, "--crf", "24")
    cmd = [ffmpeg(), "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-an", "-c:v", "libx264",
           "-preset", "slow", "-crf", crf, "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    log(f"  {out}: {out.stat().st_size / 1e6:.1f} MB")
    poster_and_contact(out)


def poster_and_contact(out):
    """poster.png (1280 x 720, under 400 KB) and contact.jpg (12 frames, under 600 KB), decoded from the MP4 itself
    at frames chosen from the plan."""
    from PIL import Image
    tl, run, swing, gr = load_plan(WORK / "plan.json")
    by = {st["label"]: st for st in tl.steps}

    def mid(lab):
        return (by[lab]["f0"] + by[lab]["f_end"]) // 2
    lapse = next(p for p in run["passes"] if p["ntrack"] == 1)
    orbit = [sg for sg in tl.cam_segs if sg.get("kind") == "orbit"][-1]
    poster_f = F(lapse["t0"] + 4.0)
    contact = [mid("frame"), mid("table"), mid("head"), mid("laser"), mid("feeders"), mid("fiber"), mid("back skin"),
               mid("door"), F(sum(run["argon_rise"]) / 2), F(run["passes"][0]["t0"] + 3.0), poster_f,
               (orbit["f0"] + orbit["f1"]) // 2]
    ims = frames_from_mp4(out, set(contact) | {poster_f})
    po = HERE / "poster.png"
    im = ims[poster_f].resize((1280, 720), Image.LANCZOS)
    im.save(po, optimize=True)
    if po.stat().st_size > 400_000:
        im.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).save(po, optimize=True)
    tw, th, g, cols = 480, 270, 4, 4
    rows = (len(contact) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw + (cols + 1) * g, rows * th + (rows + 1) * g), "white")
    for i, k in enumerate(contact):
        sheet.paste(ims[k].resize((tw, th), Image.LANCZOS), (g + (i % cols) * (tw + g), g + (i // cols) * (th + g)))
    co = HERE / "contact.jpg"
    for q in (85, 78, 70, 60):
        sheet.save(co, quality=q, optimize=True)
        if co.stat().st_size < 600_000:
            break
    log(f"  poster.png: frame {poster_f} ({poster_f / FPS:.1f} s), {po.stat().st_size / 1e3:.0f} KB; contact.jpg: frames "
        f"{', '.join(str(k) for k in contact)}, {co.stat().st_size / 1e3:.0f} KB")


def frames_from_mp4(path, nums):
    """{frame number: PIL image} for the given frames of an MP4 (ffmpeg's select filter)."""
    import tempfile
    from PIL import Image
    nums = sorted(nums)
    with tempfile.TemporaryDirectory() as d:
        sel = "+".join(f"eq(n\\,{n})" for n in nums)
        subprocess.run([ffmpeg(), "-v", "error", "-i", str(path), "-vf", f"select='{sel}'", "-fps_mode", "passthrough",
                        str(Path(d) / "f%03d.png")], check=True)
        files = sorted(Path(d).glob("f*.png"))
        assert len(files) == len(nums), (len(files), len(nums))
        return {k: Image.open(f).convert("RGB") for k, f in zip(nums, files)}


COMMANDS = dict(plan=cmd_plan, stills=cmd_stills, render=cmd_render, encode=cmd_encode)

if __name__ == "__main__":
    COMMANDS[sys.argv[1]](sys.argv[2:])
