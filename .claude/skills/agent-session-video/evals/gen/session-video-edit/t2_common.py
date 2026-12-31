"""Ground truth for task 2 (session-video-edit). All times are true local time (EST, UTC-5) in seconds of the day."""
import math
import random

rng = random.Random(1119)
DAY = "2026-11-19"


def hms(h, m, s):
    return h * 3600 + m * 60 + s


def fmt(t, ms=True):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h:02d}:{m:02d}:{s:06.3f}" if ms else f"{h:02d}:{m:02d}:{int(s):02d}"


UTC_OFFSET = 5 * 3600              # local = UTC - 5 h
OBS_START = hms(13, 58, 40.6)      # OBS file name says 13-58-40
PAUSE_T = 205.0                    # video time at which OBS was paused
RESUME = hms(14, 5, 12.4)          # wall time when recording resumed
OBS_END = hms(14, 25, 10.4)
AFTER = RESUME - PAUSE_T           # screen t = true - AFTER, for true >= RESUME
PHONE_START = hms(14, 7, 41.0)
PHONE_DUR = 271.6
INST = -126.3                      # tester PC clock = true + INST


def screen_t(true):
    if true < OBS_START + PAUSE_T:
        return true - OBS_START
    assert true >= RESUME, "inside the OBS pause"
    return true - AFTER


# ---- indentation schedule -------------------------------------------------------------
XS = [round(-4.8 + 0.4 * i, 1) for i in range(25)]
HV = [79.8, 74.2, 68.5, 64.0, 62.1, 63.7, 66.9, 69.4, None, 68.9, 70.3, 72.8, 73.9,
      73.1, 72.2, 71.0, 69.8, 67.5, 65.6, 64.3, 63.9, 65.8, 69.7, 74.6, 80.4]
HV_P09B = 71.6
RUN_CMD = hms(14, 5, 38.9)         # agent's `run start` call
RUN_LOGGED = RUN_CMD + 0.7
QUEUE_CMD = None                   # filled in below


def diag(hv):
    d = 1000 * math.sqrt(1.8544 * 0.5 / hv)   # um, HV0.5
    e = rng.uniform(-0.012, 0.012)
    return d * (1 + e), d * (1 - e)


def cycle(pid, x, y, start, move, hv, fail=False):
    ev = []   # (true time, kind, text)
    ev.append((start, "STAGE", f"{pid} move to X={x:+.3f} Y={y:+.3f} mm"))
    t = start + move + 0.2 + 2.1
    ev.append((t, "TURRET", "indenter in position"))
    load = t + 0.2
    ev.append((load, "INDENT", f"{pid} load 4.903 N (HV0.5), dwell 10 s"))
    unload = load + 15.0
    ev.append((unload, "INDENT", f"{pid} unload complete"))
    obj = unload + 0.2 + 2.1
    ev.append((obj, "TURRET", "objective 40x in position"))
    af_end = obj + 0.1 + 2.1
    res = af_end + 1.3
    z = 12.04 + rng.uniform(-0.004, 0.004)
    if fail:
        ev.append((res, "MEASURE", f"{pid} FAILED: AF ok z={z:.4f} mm; diagonal tips not found (2/4); image saved {pid}.png"))
    else:
        d1, d2 = diag(hv)
        ev.append((res, "MEASURE", f"{pid} AF ok z={z:.4f} mm; d1={d1:.1f} um d2={d2:.1f} um HV0.5={hv:.1f}"))
    motion = [(start, start + move, 14.0), (start + move + 0.2, t, 31.0), (load, load + 3.0, 0.6),
              (unload - 2.0, unload, 0.6), (unload + 0.2, obj, 31.0), (obj + 0.1, af_end, 4.0)]
    return ev, res + 0.1, motion, dict(start=start, load=load, unload=unload, result=res)


EVENTS, MOTION, KEY = [], [], {}
t = RUN_LOGGED + 1.9
order = [(f"P{i + 1:02d}", XS[i], 0.0, HV[i]) for i in range(25)]
order.insert(11, ("P09b", -1.6, 0.4, HV_P09B))          # inserted after P11
prev = None
for pid, x, y, hv in order:
    move = 5.8 if prev is None else max(2.9, 2.9 * math.hypot(x - prev[0], y - prev[1]) / 0.4 * 0.62 + 1.1)
    ev, t, mot, k = cycle(pid, x, y, t, round(move, 1), hv, fail=(pid == "P09"))
    EVENTS += ev; MOTION += mot; KEY[pid] = k
    prev = (x, y)
RUN_DONE = t + 0.3
QUEUE_LOGGED = None   # set by the session script (needs the agent's call time)
