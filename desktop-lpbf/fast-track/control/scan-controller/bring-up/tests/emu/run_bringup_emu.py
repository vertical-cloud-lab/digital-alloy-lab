#!/usr/bin/env python3
"""Run the scan-controller bring-up program (pico/main.py) in rp2040js and check its safety behavior.

Every number this prints is emulated time (rp2040js, RP2040 MicroPython build at 125 MHz). The real board is a
Pico 2 (RP2350 at 150 MHz), so PIO dividers differ: 30 MHz is 150/5 there but 125/4.1640625 here.

usage: python3 -I run_bringup_emu.py --main path/to/main.py [--out DIR] [--csv-dir DIR] [--only NAME ...]

Scenarios run in lockstep: the emulator starts paused, the driver sends a line, then runs an exact amount of
emulated time with run_for(), so keepalive timing does not depend on how fast the host machine is.
"""
import argparse
import json
import os
import re
import shutil
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from emu_client import Emu, read_edges  # noqa: E402

MS = 1_000_000
PINS = [2, 3, 4, 5, 6, 8, 9, 10, 11, 13, 15, 24, 25]
OFF = {2: 1, 3: 0, 4: 0, 5: 0, 6: 0, 8: 0, 9: 0}      # gate-off levels of GP2-GP9 (GP7 is an input)
NAMES = {2: "CLK", 3: "SYNC", 4: "XDAT", 5: "YDAT", 6: "ZDAT", 8: "GATE_REQ", 9: "WD_HB", 25: "LED"}

CRASH_HANG_PATCH = '''        if c == "CRASH" and n == 1:        # emulator test only (not in the repo's main.py)
            raise RuntimeError("injected crash")
        if c == "HANG" and n == 1:         # emulator test only: loop forever, feeding nothing
            while True:
                pass
'''


class Run:
    def __init__(self, name, main, csv_dir, results, args=()):
        self.name = name
        self.csv = os.path.join(csv_dir, f"{name}.csv")
        self.results = results
        self.emu = Emu.launch(main, pins=PINS, edges=self.csv, start_paused=True, max_wall_s=900, args=args,
                              transcript=os.path.join(csv_dir, f"{name}.transcript.jsonl"),
                              stderr_path=os.path.join(csv_dir, f"{name}.stderr"))
        self.log = []
        self.marks = {}

    def t(self):
        return self.emu.time_ns()

    def run(self, ms):
        return self.emu.run_for(int(ms * MS))

    def send(self, line, settle_ms=20):
        t0 = self.t()
        self.emu.write(line.encode() + b"\n")
        self.run(settle_ms)
        self.log.append((t0, ">> " + line))
        return t0

    def expect(self, pattern, run_ms=0, timeout=60):
        if run_ms:
            self.run(run_ms)
        text = self.emu.read_until(pattern, timeout)
        self.log.append((self.t(), "<< " + text.strip()))
        return text

    def finish(self):
        summary = self.emu.quit()
        self.edges = read_edges(self.csv)
        return summary


def levels_at(E, t):
    """Pad level of every recorded pin at emulated time t (from the edge CSV)."""
    out = {}
    for pin, rows in E.items():
        lv = rows[0][1]
        for tt, l in rows:
            if tt > t:
                break
            lv = l
        out[pin] = lv
    return out


def last_change_before(E, pin, t):
    tt = None
    for x, _ in E.get(pin, []):
        if x <= t:
            tt = x
    return tt


def first_change_after(E, pin, t):
    for x, l in E.get(pin, []):
        if x > t:
            return x, l
    return None


def stats(vals):
    if not vals:
        return {"n": 0}
    return {"n": len(vals), "mean_ns": round(statistics.fmean(vals), 3), "min_ns": min(vals), "max_ns": max(vals),
            "distinct_ns": sorted(set(vals))[:8]}


def widths(rows, t0, t1):
    ev = [(t, l) for t, l in rows[1:] if t0 <= t <= t1]
    hi, lo = [], []
    for (a, la), (b, _) in zip(ev, ev[1:]):
        (hi if la == 1 else lo).append(b - a)
    rises = [t for t, l in ev if l == 1]
    return hi, lo, [b - a for a, b in zip(rises, rises[1:])]


# ------------------------------------------------------------------------------------------------- scenarios
def scenario_main(main, csv_dir):
    """Boot, HELLO, FRAMES ON, HB ON, GATE PULSE 2 with keepalives; then lost keepalive."""
    r = Run("main_sequence", main, csv_dir, None)
    res = {}
    r.run(600)
    banner = r.emu.read_until(r"waiting for HELLO\r?\n", 60)
    res["banner"] = banner.strip().splitlines()
    t_ready = r.t()
    pins_before = r.emu.pins()["levels"]
    res["levels_before_hello"] = {f"GP{p}": pins_before[p] for p in (2, 3, 4, 5, 6, 8, 9)}
    t_hello = r.send("HELLO")
    res["hello_reply"] = r.expect(r"OK HELLO[^\n]*\n").strip()
    t_frames = r.send("FRAMES ON")
    res["frames_reply"] = r.expect(r"OK FRAMES ON[^\n]*\n").strip()
    t_hb = r.send("HB ON")
    res["hb_reply"] = r.expect(r"OK HB ON[^\n]*\n").strip()
    t_gate = r.send("GATE PULSE 2")
    res["gate_reply"] = r.expect(r"OK GATE PULSE 2[^\n]*\n").strip()
    for _ in range(4):                      # keepalive every 100 ms (limit 500 ms)
        r.send("K", settle_ms=100)
    t_last_k = r.log[-1][0]
    r.run(900)                              # now send nothing: lost keepalive
    stop_text = r.emu.read_until(r"EV STOP keepalive[^\n]*\n", 30)
    res["stop_text"] = stop_text.strip().splitlines()[-1]
    t_end = r.t()
    summary = r.finish()
    E = r.edges
    res["exit"] = summary
    res["t_ms"] = {"ready_seen_by": t_ready / MS, "hello_sent": t_hello / MS, "frames_on_sent": t_frames / MS,
                   "hb_on_sent": t_hb / MS, "gate_pulse_sent": t_gate / MS, "last_K_sent": t_last_k / MS,
                   "end": t_end / MS}
    res["levels_just_before_hello_csv"] = {f"GP{p}": v for p, v in levels_at(E, t_hello).items()}
    # measurement window: all three running, keepalives flowing
    w0, w1 = t_gate + 20 * MS, t_last_k
    hi, lo, per = widths(E[3], w0, w1)
    res["SYNC_GP3"] = {"window_ms": [w0 / MS, w1 / MS], "rising_period": stats(per), "high": stats(hi),
                       "low": stats(lo)}
    hi, lo, per = widths(E[2], w0, w0 + 2 * MS)
    res["CLK_GP2"] = {"window_ms": [w0 / MS, (w0 + 2 * MS) / MS], "period": stats(per), "high": stats(hi),
                      "low": stats(lo)}
    hi, lo, per = widths(E[9], w0, w1)
    gaps = [x for x in lo if x > 1_030_000]
    res["WD_HB_GP9"] = {"window_ms": [w0 / MS, w1 / MS], "high": stats(hi), "low": stats(lo),
                        "lease_gap_lows": stats(gaps), "period": stats(per)}
    hi, lo, per = widths(E[8], w0, w1)
    res["GATE_REQ_GP8"] = {"window_ms": [w0 / MS, w1 / MS], "high": stats(hi), "low": stats(lo), "period": stats(per)}
    # first edges after each command
    res["first_edge_after_cmd_ms"] = {
        "GP3_after_FRAMES_ON": (first_change_after(E, 3, t_frames) or [None])[0] and first_change_after(E, 3, t_frames)[0] / MS,
        "GP9_after_HB_ON": (first_change_after(E, 9, t_hb) or [None])[0] and first_change_after(E, 9, t_hb)[0] / MS,
        "GP8_after_GATE_PULSE": (first_change_after(E, 8, t_gate) or [None])[0] and first_change_after(E, 8, t_gate)[0] / MS,
    }
    # lost keepalive: when did each output reach its off level for good?
    off_t = {}
    for p, lv in OFF.items():
        rows = [x for x in E.get(p, []) if x[0] > t_last_k]
        last = rows[-1] if rows else None
        final = levels_at(E, t_end)[p]
        off_t[f"GP{p}"] = {"final_level": final, "off_level": lv,
                           "last_change_ms": (last[0] / MS) if last else None}
    res["keepalive_stop"] = {"last_K_ms": t_last_k / MS, "outputs": off_t,
                             "latest_change_after_last_K_ms": max((v["last_change_ms"] or 0) for v in off_t.values()) - t_last_k / MS}
    res["transcript"] = [(round(t / MS, 3), s) for t, s in r.log]
    return res


def scenario_unknown(main, csv_dir):
    r = Run("unknown_command", main, csv_dir, None)
    res = {}
    r.run(600)
    r.emu.read_until(r"waiting for HELLO\r?\n", 60)
    r.send("HELLO"); r.expect(r"OK HELLO[^\n]*\n")
    r.send("FRAMES ON"); r.send("HB ON"); r.send("GATE PULSE 2")
    r.send("K", settle_ms=50)
    t_foo = r.send("FOO", settle_ms=50)
    res["reply"] = r.expect(r"ERR[^\n]*\n").strip().splitlines()[-1]
    r.run(50)
    t_end = r.t()
    res["exit"] = r.finish()
    E = r.edges
    res["t_FOO_sent_ms"] = t_foo / MS
    res["levels_after"] = {f"GP{p}": levels_at(E, t_end)[p] for p in OFF}
    res["last_change_after_FOO_ms"] = {f"GP{p}": ((last_change_before(E, p, t_end) or 0) - t_foo) / MS for p in OFF}
    hi, lo, per = widths(E[8], t_foo, t_end)
    res["GP8_edges_after_FOO"] = len([1 for t, _ in E[8] if t > t_foo])
    res["transcript"] = [(round(t / MS, 3), s) for t, s in r.log]
    return res


def scenario_gate_high(main, csv_dir):
    r = Run("gate_high_50", main, csv_dir, None)
    res = {}
    r.run(600)
    r.emu.read_until(r"waiting for HELLO\r?\n", 60)
    r.send("HELLO"); r.expect(r"OK HELLO[^\n]*\n")
    t_cmd = r.send("GATE HIGH 50", settle_ms=10)
    res["reply"] = r.expect(r"OK GATE HIGH 50[^\n]*\n").strip()
    for _ in range(4):
        r.send("K", settle_ms=25)
    done = r.expect(r"EV GATE DONE[^\n]*\n").strip()
    res["done"] = done.splitlines()[-1]
    res["exit"] = r.finish()
    E = r.edges
    ev = [(t, l) for t, l in E[8] if t > t_cmd]
    res["GP8_edges_after_cmd"] = [(t / MS, l) for t, l in ev]
    if len(ev) >= 2 and ev[0][1] == 1 and ev[1][1] == 0:
        res["GP8_high_ns"] = ev[1][0] - ev[0][0]
    res["t_cmd_ms"] = t_cmd / MS
    res["transcript"] = [(round(t / MS, 3), s) for t, s in r.log]
    return res


def scenario_ctrl_c(main, csv_dir):
    r = Run("ctrl_c", main, csv_dir, None)
    res = {}
    r.run(600)
    r.emu.read_until(r"waiting for HELLO\r?\n", 60)
    r.send("HELLO"); r.expect(r"OK HELLO[^\n]*\n")
    r.send("FRAMES ON"); r.send("HB ON"); r.send("GATE PULSE 2")
    r.send("K", settle_ms=50)
    t_c = r.t()
    r.emu.write(b"\x03")
    r.run(50)
    res["reply"] = r.expect(r">>> ").strip()
    r.run(3000)                              # REPL idle for 3 s: the watchdog must stay off
    t_end = r.t()
    res["exit"] = r.finish()
    E = r.edges
    res["t_ctrl_c_ms"] = t_c / MS
    res["levels_after"] = {f"GP{p}": levels_at(E, t_end)[p] for p in OFF}
    res["last_change_after_ctrl_c_ms"] = {f"GP{p}": ((last_change_before(E, p, t_end) or 0) - t_c) / MS for p in OFF}
    res["chip_resets_in_3s_idle"] = res["exit"]["resets"]
    res["transcript"] = [(round(t / MS, 3), s) for t, s in r.log]
    return res


def scenario_usb_detach(main, csv_dir):
    """USB unplugged during a session (control socket `detach`), then plugged back in (`attach`)."""
    r = Run("usb_detach", main, csv_dir, None)
    res = {}
    r.run(600)
    r.emu.read_until(r"waiting for HELLO\r?\n", 60)
    r.send("HELLO"); r.expect(r"OK HELLO[^\n]*\n")
    r.send("FRAMES ON"); r.send("HB ON")
    r.send("K", settle_ms=50)
    t_det = r.t()
    r.emu.detach()
    r.run(800)                               # unplugged: no lines reach the Pico
    t_att = r.t()
    r.emu.attach()
    r.run(300)                               # bus reset and re-enumeration
    cfg = [e for e in r.emu.events if e.get("event") == "usb_configured"]
    res["usb_configured_ms"] = [e["t_ns"] / MS for e in cfg]
    res["unread_after_reattach"] = r.emu.read_available().decode("utf-8", "replace")
    r.send("STATUS", settle_ms=20)
    res["status_after_reattach"] = r.expect(r"OK STATUS[^\n]*\n", timeout=30).strip().splitlines()[-1]
    t_end = r.t()
    res["exit"] = r.finish()
    E = r.edges
    res["t_detach_ms"] = t_det / MS
    res["t_attach_ms"] = t_att / MS
    res["GP24_VBUS"] = [(t / MS, l) for t, l in E.get(24, [])]
    res["levels_before_attach"] = {f"GP{p}": levels_at(E, t_att)[p] for p in OFF}
    res["last_change_after_detach_ms"] = {f"GP{p}": ((last_change_before(E, p, t_att) or 0) - t_det) / MS for p in OFF}
    res["transcript"] = [(round(t / MS, 3), s) for t, s in r.log]
    return res


def patched_copy(main, tmpdir):
    src = open(main).read()
    anchor = '        if c == "HELP" and n == 1:\n'
    assert anchor in src, "patch anchor not found in main.py"
    dst = os.path.join(tmpdir, "main_crash_hang.py")
    with open(dst, "w") as fh:
        fh.write(src.replace(anchor, CRASH_HANG_PATCH + anchor))
    return dst


def scenario_crash(main_patched, csv_dir):
    r = Run("crash", main_patched, csv_dir, None)
    res = {}
    r.run(600)
    r.emu.read_until(r"waiting for HELLO\r?\n", 60)
    r.send("HELLO"); r.expect(r"OK HELLO[^\n]*\n")
    r.send("FRAMES ON"); r.send("HB ON"); r.send("GATE PULSE 2")
    r.send("K", settle_ms=50)
    t_crash = r.send("CRASH", settle_ms=10)
    res["reply"] = r.expect(r"ERR crash[^\n]*\n").strip().splitlines()[-1]
    r.run(1500)                              # 200 ms sleep, machine.reset(), reboot
    res["after_reset"] = r.expect(r"waiting for HELLO\r?\n", timeout=60).strip().splitlines()[-1]
    t_end = r.t()
    resets = [e for e in r.emu.events if e.get("event") == "chip_reset"]
    res["chip_reset_events"] = [{"cause": e["cause"], "t_ms": e["t_ns"] / MS} for e in resets]
    res["exit"] = r.finish()
    E = r.edges
    res["t_crash_sent_ms"] = t_crash / MS
    t_reset = resets[0]["t_ns"] if resets else t_end
    res["levels_just_before_reset"] = {f"GP{p}": levels_at(E, t_reset - 1)[p] for p in OFF}
    res["last_change_before_reset_ms"] = {f"GP{p}": ((last_change_before(E, p, t_reset - 1) or 0) - t_crash) / MS
                                          for p in OFF}
    res["transcript"] = [(round(t / MS, 3), s) for t, s in r.log]
    return res


def scenario_hang(main_patched, csv_dir):
    r = Run("hang", main_patched, csv_dir, None, args=["--max-edges", "20000000"])
    res = {}
    r.run(600)
    r.emu.read_until(r"waiting for HELLO\r?\n", 60)
    r.send("HELLO"); r.expect(r"OK HELLO[^\n]*\n")
    r.send("FRAMES ON"); r.send("HB ON")
    for _ in range(3):
        r.send("K", settle_ms=50)
    t_hang = r.send("HANG", settle_ms=10)
    r.run(2600)                              # leases run out; RP2040 watchdog (2 s) resets the chip
    resets = [e for e in r.emu.events if e.get("event") == "chip_reset"]
    res["chip_reset_events"] = [{"cause": e["cause"], "t_ms": e["t_ns"] / MS} for e in resets]
    try:
        res["after_reset"] = r.expect(r"waiting for HELLO\r?\n", run_ms=800, timeout=60).strip().splitlines()[-1]
    except TimeoutError as e:
        res["after_reset"] = f"not seen: {e}"[:300]
    res["exit"] = r.finish()
    E = r.edges
    res["t_hang_sent_ms"] = t_hang / MS
    hb = [(t, l) for t, l in E[9] if t > t_hang]
    t_reset = resets[0]["t_ns"] if resets else None
    hb_before_reset = [(t, l) for t, l in hb if t_reset is None or t < t_reset]
    res["WD_HB_last_edge_after_hang_ms"] = (hb_before_reset[-1][0] - t_hang) / MS if hb_before_reset else None
    res["WD_HB_last_level_before_reset"] = hb_before_reset[-1][1] if hb_before_reset else None
    res["WD_HB_edges_after_hang_before_reset"] = len(hb_before_reset)
    if t_reset is not None:
        res["reset_after_hang_ms"] = (t_reset - t_hang) / MS
        s3 = [t for t, l in E[3] if t_hang < t < t_reset]
        res["SYNC_GP3_edges_between_hang_and_reset"] = len(s3)
        res["levels_just_after_reset"] = {f"GP{p}": levels_at(E, t_reset + 1)[p] for p in OFF}
    res["transcript"] = [(round(t / MS, 3), s) for t, s in r.log]
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--main", required=True)
    ap.add_argument("--out", default=os.path.join(HERE, "results"))
    ap.add_argument("--csv-dir", default="/tmp/emu/out/bringup")
    ap.add_argument("--only", nargs="*")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    os.makedirs(a.csv_dir, exist_ok=True)
    patched = patched_copy(a.main, a.csv_dir)
    todo = [("main_sequence", scenario_main, a.main), ("unknown_command", scenario_unknown, a.main),
            ("gate_high_50", scenario_gate_high, a.main), ("ctrl_c", scenario_ctrl_c, a.main),
            ("usb_detach", scenario_usb_detach, a.main),
            ("crash", scenario_crash, patched), ("hang", scenario_hang, patched)]
    allres = {"label": "emulated (rp2040js 1.4.4 + emu harness, MicroPython v1.29.0 RPI_PICO build, RP2040 at 125 MHz)"}
    for name, fn, src in todo:
        if a.only and name not in a.only:
            continue
        w0 = time.monotonic()
        try:
            res = fn(src, a.csv_dir)
        except Exception as e:  # keep going with the other scenarios
            res = {"error": repr(e)[:2000]}
        res["wall_s"] = round(time.monotonic() - w0, 1)
        allres[name] = res
        print(f"== {name} ({res['wall_s']} s wall)")
        print(json.dumps({k: v for k, v in res.items() if k != "transcript"}, indent=1, default=str)[:6000])
        with open(os.path.join(a.out, "bringup_emu_results.json"), "w") as fh:
            json.dump(allres, fh, indent=1, default=str)


if __name__ == "__main__":
    main()
