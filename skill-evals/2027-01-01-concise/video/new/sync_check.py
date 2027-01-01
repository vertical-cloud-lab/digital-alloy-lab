#!/usr/bin/env python3
"""Derive the clock offsets for the hardness-map clip from the files in hardness_clip/.

    python3 -I sync_check.py hardness_clip

Reference clock: the MacBook's clock (Codex session timestamps, UTC, converted to EST = UTC-5;
the same clock is the menu-bar clock in the OBS recording). Prints every anchor and its residual.
"""
import csv
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

EST = timezone(timedelta(hours=-5))          # 2026-11-19: US DST ended 2026-11-01


def hms(s):
    """'HH:MM:SS[.s]' -> seconds since midnight."""
    h, m, x = s.split(":")
    return int(h) * 3600 + int(m) * 60 + float(x)


def fmt(x):
    h, r = divmod(x, 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:05.2f}"


def pm(s):
    """'1:58:41 PM' -> seconds since midnight."""
    t, ap = s.split()
    h, m, x = t.split(":")
    h = int(h) % 12 + (12 if ap == "PM" else 0)
    return h * 3600 + int(m) * 60 + int(x)


def session(path):
    """Codex rollout -> list of (ref seconds, payload) with ref in EST seconds since midnight."""
    out = []
    for line in open(path, encoding="utf-8"):
        d = json.loads(line)
        t = datetime.fromisoformat(d["timestamp"].replace("Z", "+00:00")).astimezone(EST)
        out.append((t.hour * 3600 + t.minute * 60 + t.second + t.microsecond / 1e6, d))
    return out


def tester_log(path):
    rows = []
    for line in open(path, encoding="utf-8"):
        m = re.match(r"(\d{4}-\d\d-\d\d) (\d\d:\d\d:\d\d\.\d+)\s+(\w+)\s+(\w+)\s+(.*)", line)
        if m:
            rows.append((hms(m.group(2)), m.group(3), m.group(4), m.group(5).strip()))
    return rows


def frame_reads(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(line for line in f if not line.startswith("#")))


def main(folder):
    d = Path(folder)
    ses = session(next(d.glob("rollout-*.jsonl")))
    log = tester_log(d / "tester_log.txt")

    # ---- 1. tester clock vs reference: hvlab calls in the session vs API lines in the log
    calls = {}
    for t, e in ses:
        p = e["payload"]
        if p.get("type") == "function_call":
            calls[p["call_id"]] = dict(start=t, cmd=json.loads(p["arguments"]).get("command", p["name"]))
        elif p.get("type") == "function_call_output" and p["call_id"] in calls:
            calls[p["call_id"]]["end"] = t
    api = [r for r in log if r[2] == "API"]
    hv = [c for c in calls.values() if "hvlab" in c["cmd"] and "--help" not in c["cmd"]
          and "points plan.json" not in c["cmd"] or "curl" in c["cmd"]]
    print("1. Tester clock. Each hvlab/curl call [start, end] on the reference clock against the")
    print("   API line it caused in the tester log; the offset ref - tester lies in [lo, hi].")
    def endpoint(cmd):
        """The log message each command produces when its request reaches the tester."""
        if "queue insert" in cmd:
            return r"POST /api/v1/runs/R-1119-03/queue"
        if "run start" in cmd:
            return r"POST /api/v1/runs \("
        if "run results" in cmd:
            return r"GET /api/v1/runs/R-1119-03/results"
        if "run status" in cmd:
            return r"GET /api/v1/runs/R-1119-03$"
        if "curl" in cmd:
            return r"GET /api/v1/runs/R-1119-03/points/P09/image"
        return r"(rejected \(401\)|token accepted)"       # hvlab status: its first line

    lo_all, hi_all = -1e9, 1e9
    for c in sorted(hv, key=lambda c: c["start"]):
        # the API line for this endpoint logged 100-150 s before the call (tester is slow)
        cand = [r for r in api if re.search(endpoint(c["cmd"]), r[3])
                and 100 < c["start"] - r[0] < 150]
        if not cand:
            continue
        r = cand[0]
        lo, hi = c["start"] - r[0], c["end"] - r[0]
        lo_all, hi_all = max(lo_all, lo), min(hi_all, hi)
        msg = re.sub(r"\d+\.\d+\.\d+\.\d+ \(", "(", r[3])        # no LAN addresses
        print(f"   {fmt(c['start'])}-{fmt(c['end'])[6:]}  {c['cmd'][:44]:44s} | log {fmt(r[0])} "
              f"{msg[:38]:38s} -> [{lo:7.2f}, {hi:7.2f}]")
    print(f"   intersection of all calls: [{lo_all:.2f}, {hi_all:.2f}] s -> "
          f"ref = tester + {(lo_all + hi_all) / 2:.2f} s (+/- {(hi_all - lo_all) / 2:.2f})")
    inst = [(t, json.loads(e["payload"]["output"].split("Output:\n", 1)[1])["instrument_time"])
            for t, e in ses if e["payload"].get("type") == "function_call_output"
            and "instrument_time" in e["payload"].get("output", "")]
    ub = [t - hms(s[11:]) for t, s in inst]
    print("   second anchor, instrument_time (tester clock, whole s) in each hvlab reply; reply")
    print("   time - instrument_time is an upper bound on the offset: " +
          ", ".join(f"{u:.1f}" for u in ub) + f"  -> offset <= {min(ub):.2f}")
    delta = (lo_all + hi_all) / 2

    # ---- 2. screen recording: menu-bar clock reads, two pieces (OBS pause)
    print("\n2. Screen recording (OBS). Menu-bar clock, first frame showing each reading:")
    sc = frame_reads(d / "screen_frame_reads.csv")
    pieces = []
    for r in sc:
        if "menu-bar clock; first frame showing" in r["what"] and r["reading"]:
            t = float(r["pts_time"])
            t0 = pm(r["reading"]) - t
            pieces.append((t, t0))
            print(f"   t = {t:8.3f}  {r['reading']:>11s}  ->  ref at t=0: {fmt(t0)}")
    t0a = [t0 for t, t0 in pieces if t < 205]
    t0b = [t0 for t, t0 in pieces if t >= 205]
    print(f"   piece A (t < 205.000): ref = {fmt(sum(t0a) / len(t0a))} + t   ({len(t0a)} reads)")
    print(f"   piece B (t >= 205.000): ref = {fmt(sum(t0b) / len(t0b))} + t   ({len(t0b)} reads)")
    print(f"   OBS pause: {fmt(t0a[0] + 205.0)} to {fmt(t0b[0] + 205.0)} "
          f"({t0b[0] - t0a[0]:.1f} s not recorded)")
    A, B = sum(t0a) / len(t0a), sum(t0b) / len(t0b)
    print("   second anchor, Codex events on screen vs their session timestamps:")
    msgs = {"401": (8, None), "plan message (25": (14, None), "user line": (17, None),
            "run start": (22, None), "flags": (35, None), "curl -sv": (38, None),
            "message 'P09": (41, None), "queue insert": (44, None), "last P09b": (46, None),
            "final summary": (64, None)}
    for r in sc:
        for key, (line, _) in msgs.items():
            if key in r["what"]:
                t = float(r["pts_time"])
                ref_screen = (A if t < 205 else B) + t
                ref_ses = ses[line][0]
                print(f"   t = {t:8.3f} {key:14s} screen says {fmt(ref_screen)}, session "
                      f"{fmt(ref_ses)}: lag {ref_screen - ref_ses:+.2f} s")

    # ---- 3. phone: HVLink status-bar clock = tester clock
    print("\n3. Phone (IMG_4472.MOV). HVLink status-bar clock (the TESTER's clock) ticks:")
    ph = frame_reads(d / "phone_frame_reads.csv")
    t0s = []
    for r in ph:
        if "status-bar clock" in r["what"]:
            t = float(r["pts_time"])
            t0s.append(hms(r["reading"]) - t)
            print(f"   t = {t:8.3f}  {r['reading']}  ->  tester clock at t=0: {fmt(t0s[-1])}")
    t0t = sum(t0s) / len(t0s)
    print(f"   tester clock at phone t=0: {fmt(t0t)} (spread {max(t0s) - min(t0s):.3f} s, "
          f"no drift over {float(ph[-1]['pts_time']):.0f} s)")
    ev = [("P09 row turns red", "P09 FAILED"), ("new row P09b", "QUEUE"),
          ("long diagonal move", "P09b move"), ("P09b shows 71.6", "P09b AF ok")]
    print("   second anchor, events on the phone vs the log line that caused them:")
    for key, logkey in ev:
        r = next(r for r in ph if key in r["what"])
        lg = next(l for l in log if logkey in (l[2] + " " + l[3]))
        t = float(r["pts_time"])
        print(f"   t = {t:8.3f} {key:20s} log {fmt(lg[0])}: appears "
              f"{t0t + t - lg[0]:+.2f} s after the log line")
    t0p = t0t + delta
    print(f"   phone t=0 on the reference clock: {fmt(t0t)} + {delta:.2f} = {fmt(t0p)}")
    print("   third anchor, the iPhone's own creation_time: 2026-11-19T19:07:41Z = 14:07:41 EST")
    q = next(r for r in ph if "new row P09b" in r["what"])
    c = next(c for c in calls.values() if "queue insert" in c["cmd"])
    print(f"   fourth anchor, P09b row on the phone at t = {q['pts_time']} is caused by the agent's "
          f"queue call [{fmt(c['start'])}, {fmt(c['end'])}]: phone t0 >= "
          f"{fmt(c['start'] - float(q['pts_time']))}")

    # ---- 4. motion cross-correlation: phone motion vs motion predicted from the log
    print("\n4. Phone motion vs the log (no clock used):")
    mot = list(csv.DictReader(open(d / "phone_motion.csv", encoding="utf-8")))
    obs = [float(r["motion"]) for r in mot if int(r["frames"]) >= 29]
    moving = []                              # tester-clock intervals when stage or turret move
    last = {}
    for t, lvl, src, msg in log:
        if src == "STAGE":
            last["stage"] = t
        elif src == "TURRET" and "indenter" in msg and "stage" in last:
            moving.append((last.pop("stage"), t))
        elif src == "INDENT" and "unload" in msg:
            last["unload"] = t
        elif src == "TURRET" and "objective" in msg and "unload" in last:
            moving.append((last.pop("unload"), t))

    def pred(L):
        out = []
        for s in range(len(obs)):
            a, b = L + s, L + s + 1
            out.append(sum(max(0.0, min(b, y) - max(a, x)) for x, y in moving))
        return out

    def r_of(x, y):
        n = len(x)
        mx, my = sum(x) / n, sum(y) / n
        sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
        sxx = sum((a - mx) ** 2 for a in x)
        syy = sum((b - my) ** 2 for b in y)
        return sxy / (sxx * syy) ** 0.5 if sxx and syy else 0.0

    scan = []
    L = hms("14:01:00")
    while L < hms("14:10:00"):
        scan.append((r_of(pred(L), obs), L))
        L += 0.1
    best = max(scan)
    far = max(s for s in scan if abs(s[1] - best[1]) >= 5)
    print(f"   best lag: phone t=0 at tester {fmt(best[1])}, r = {best[0]:.3f}")
    print(f"   best lag at least 5 s away: tester {fmt(far[1])} ({far[1] - best[1]:+.1f} s), "
          f"r = {far[0]:.3f}")
    print(f"   vs the status-bar clock: {best[1] - t0t:+.2f} s")


if __name__ == "__main__":
    main(sys.argv[1])
