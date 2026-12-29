#!/usr/bin/env python3
"""The Pi I/O node's own code, run end to end on this runner.

What runs: the real server class and the real TCP client of `ftctl/hw/pinode.py` (PR 556's head by default), on
gpiozero's mock pins, with made-up readers standing in for the two MCC HATs and a made-up Modbus instrument standing in
for the two SOLO controllers. None of the repo's tests is used. What this cannot show: anything about the real pins,
HATs or controllers.

    /tmp/venv/bin/python pinode_check.py [--control /tmp/wt/pr556/desktop-lpbf/fast-track/control] [--out out]

Each check prints one line and goes into out/pinode.json with what was measured.
"""
from __future__ import annotations

import argparse
import json
import math
import socket
import sys
import threading
import time
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
OPEN, OVERRANGE, COMMON_MODE = -9999.0, -8888.0, -7777.0     # MCC's daqhats, include/mcc134.h


class FakeSolo:
    """A SOLO on the bus: holds registers; `dead` makes every request fail the way minimalmodbus does with no answer."""

    def __init__(self):
        self.reg = {0x1000: 250, 0x1001: 0}
        self.dead = False
        self.writes = []

    def read_register(self, addr, decimals=0, functioncode=3, signed=False):
        if self.dead:
            raise IOError("No communication with the instrument (no answer)")
        return self.reg[addr]

    def write_register(self, addr, value, decimals=0, functioncode=6):
        if self.dead:
            raise IOError("No communication with the instrument (no answer)")
        self.reg[addr] = value
        self.writes.append((addr, value))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--control", default="/tmp/wt/pr556/desktop-lpbf/fast-track/control")
    ap.add_argument("--out", default=str(HERE / "out"))
    a = ap.parse_args(argv)
    sys.path.insert(0, a.control)
    from gpiozero.pins.mock import MockFactory
    from ftctl.hw import interfaces as itf
    from ftctl.hw import pinode as pn
    from ftctl import supervisor as sup

    results = []

    def note(name, ok, measured, **more):
        results.append(dict(check=name, ok=ok, measured=measured, **more))
        print(f"{'ok  ' if ok is True else 'FAIL' if ok is False else 'note'}  {name}: {measured}")

    factory = MockFactory()
    tc = {ch: 25.0 for ch in range(4)}
    volts = {ch: 0.0 for ch in range(8)}
    volts.update({0: 1.0 + 4.0 * 300 / 10000, 1: 1.0 + 4.0 * 0.5 / 25, 2: 1.0 + 4.0 * 20.9 / 25, 5: 0.0})
    solos = {"plate": FakeSolo(), "block": FakeSolo()}
    zones = {k: pn.SoloPid("unused", i + 1, k, instrument=s) for i, (k, s) in enumerate(solos.items())}
    node = pn.PiIoNode(pin_factory=factory, tc_reader=lambda ch: tc[ch], volt_reader=lambda ch: volts[ch],
                       zones=zones, watchdog_s=5.0)
    srv = pn.serve(node, "127.0.0.1", 0)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    io = pn.RemoteIoNode("127.0.0.1", port)
    plate, block = pn.RemoteZone(io, "plate"), pn.RemoteZone(io, "block")

    def pin(name):
        return factory.pin(pn.OUT_PINS[name]).state

    # 1. every name the supervisor reads or switches is served
    snap = io.snapshot()
    want = set(itf.INPUTS) | set(itf.TEMPS) | set(itf.ANALOG)
    note("snapshot has every input, temperature and analog name", set(snap) == want,
         f"{len(snap)} names; missing {sorted(want - set(snap))}; extra {sorted(set(snap) - want)}")
    bad = []
    for n in itf.OUTPUTS:
        io.set(n, True)
        hi = pin(n)
        io.set(n, False)
        if not (hi and not pin(n)):
            bad.append(n)
    note("every output name switches its own pin", not bad, f"{len(itf.OUTPUTS)} outputs; wrong: {bad}")
    pins = list(pn.OUT_PINS.values()) + list(pn.IN_PINS.values())
    note("no pin is used twice in the node's own maps", len(pins) == len(set(pins)), f"{len(pins)} pins")
    hat = {8, 9, 10, 11, 12, 13, 26}                   # the node's own comment: "the HATs use GPIO 8-11, 12, 13 and 26"
    mcc128 = {16, 20}                                  # MCC 128 specification and daqhats lib/mcc128.c: RESET, IRQ
    clash = {n: p for n, p in {**pn.OUT_PINS, **pn.IN_PINS}.items() if p in hat | mcc128}
    note("no pin of the node's maps is one the two HATs use", not clash,
         f"shared with a HAT: {clash}" if clash else "none shared", ref="finding C-14")

    # 2. polarity: a 24 V input pulls its pin low and must read True
    factory.pin(pn.IN_PINS["SAFETY_OK"]).drive_low()
    lo = io.get("SAFETY_OK")
    factory.pin(pn.IN_PINS["SAFETY_OK"]).drive_high()
    note("an input pin pulled low reads True, high reads False", lo is True and io.get("SAFETY_OK") is False,
         f"low -> {lo}, high -> {io.get('SAFETY_OK')}")

    # 3. the 4-20 mA scaling and its ends
    s = io.snapshot()
    note("4-20 mA scaling: 1.12 V -> 300 ppm, 1.08 V -> 0.5 %, 4.344 V -> 20.9 %",
         abs(s["o2_ppm"] - 300) < 0.01 and abs(s["o2_pct"] - 0.5) < 1e-6 and abs(s["room_o2_pct"] - 20.9) < 1e-6,
         f"o2_ppm {s['o2_ppm']:.2f}, o2_pct {s['o2_pct']:.4f}, room_o2_pct {s['room_o2_pct']:.4f}")
    ends = {}
    for label, v in (("0 V (open loop)", 0.0), ("0.89 V (3.56 mA)", 0.89), ("0.95 V (3.8 mA)", 0.95),
                     ("1.00 V (4 mA)", 1.0), ("5.00 V (20 mA)", 5.0), ("6.0 V (24 mA)", 6.0),
                     ("10 V (shorted loop, the HAT's limit)", 10.0)):
        volts[0] = volts[2] = v
        r = io.snapshot()
        ends[label] = dict(o2_ppm=r["o2_ppm"], room_o2_pct=r["room_o2_pct"])
    volts[0], volts[2] = 1.0 + 4.0 * 300 / 10000, 1.0 + 4.0 * 20.9 / 25
    note("ends of the 4-20 mA range", None,
         "; ".join(f"{k}: {v['o2_ppm']:.0f} ppm, room {v['room_o2_pct']:.2f} %" for k, v in ends.items()), ends=ends)

    # 4. the MCC 134's three special readings
    special = {}
    for label, v in (("open (-9999)", OPEN), ("over range (-8888)", OVERRANGE), ("common mode (-7777)", COMMON_MODE)):
        tc[0] = v
        special[label] = io.snapshot()["window"]
    tc[0] = 25.0
    ok = all(isinstance(v, float) and math.isnan(v) for v in special.values())
    note("the MCC 134's open, over-range and common-mode readings all come out as 'no reading'", ok,
         "; ".join(f"{k} -> {v}" for k, v in special.items()), special={k: str(v) for k, v in special.items()})

    # 5. the SOLO path: run writes the set point, stop writes 0
    plate.set_sv(200.0)
    plate.run(True)
    w_on = solos["plate"].reg[0x1001]
    plate.run(False)
    note("zone run(True) writes the set point x 10, run(False) writes 0", w_on == 2000 and solos["plate"].reg[0x1001] == 0,
         f"on -> {w_on}, off -> {solos['plate'].reg[0x1001]}")
    solos["plate"].reg[0x1000] = 0x8003
    nanpv = plate.pv()
    solos["plate"].reg[0x1000] = 2000
    note("a SOLO sensor-error code (0x8003) reads as 'no reading'", math.isnan(nanpv), f"pv -> {nanpv}")

    # 6. the heaters' bus dead: what the client sees, and what the supervisor's own heaters(False) leaves on
    io.set("HEAT_EN", True)
    plate.set_sv(200.0); plate.run(True); block.set_sv(200.0); block.run(True)
    for s_ in solos.values():
        s_.dead = True
    try:
        plate.pv()
        seen = "no error"
    except Exception as e:                                       # noqa: BLE001
        seen = f"{type(e).__name__}: {str(e)[:70]}"
    me = types.SimpleNamespace(cfg=types.SimpleNamespace(thermal=types.SimpleNamespace(setpoint_C=200.0)),
                               m=types.SimpleNamespace(plate=plate, block=block), outputs={}, heating=True,
                               log=types.SimpleNamespace(event=lambda *a, **k: None))
    me.set_out = lambda name, on: (io.set(name, on), me.outputs.__setitem__(name, bool(on)))
    try:
        sup.Supervisor.heaters(me, False)                       # the supervisor's own routine, as safe_stop calls it
        raised = "returned"
    except Exception as e:                                       # noqa: BLE001
        raised = f"raised {type(e).__name__}"
    left = dict(HEAT_EN_pin=pin("HEAT_EN"), plate_sv=solos["plate"].reg[0x1001] / 10, block_sv=solos["block"].reg[0x1001] / 10)
    note("with the heaters' bus dead, heaters(False) still drops the heat enable", left["HEAT_EN_pin"] is False or left["HEAT_EN_pin"] == 0,
         f"client sees {seen}; heaters(False) {raised}; HEAT_EN pin {'high' if left['HEAT_EN_pin'] else 'low'}, "
         f"set points still {left['plate_sv']:.0f} and {left['block_sv']:.0f} C", left=left, ref="finding C-24")
    for s_ in solos.values():
        s_.dead = False

    # 7. the node's own watchdog: 5 s with no request
    for n in itf.OUTPUTS:
        io.set(n, True)
    t0 = time.monotonic()
    dropped_at = {}
    while time.monotonic() - t0 < 7.0:
        for n in itf.OUTPUTS:
            if n not in dropped_at and not pin(n):
                dropped_at[n] = round(time.monotonic() - t0, 2)
        time.sleep(0.05)
    still = sorted(n for n in itf.OUTPUTS if pin(n))
    note("after 5 s with no request the node drops HEAT_EN, VIBRATOR, LEDS and BLOWER, and nothing else",
         sorted(dropped_at) == ["BLOWER", "HEAT_EN", "LEDS", "VIBRATOR"] and all(4.9 < v < 5.6 for v in dropped_at.values()),
         f"dropped at {dropped_at}; still on: {still}", dropped_at=dropped_at, still_on=still)
    io.heartbeat()
    note("a request after the watchdog does not switch the dropped outputs back on", not pin("HEAT_EN"),
         f"HEAT_EN pin {'high' if pin('HEAT_EN') else 'low'} after the next request")

    # 8. a second connection that keeps talking holds the watchdog off for the first
    io.set("HEAT_EN", True)
    other = pn.RemoteIoNode("127.0.0.1", port)
    t0 = time.monotonic()
    while time.monotonic() - t0 < 6.5:
        other.heartbeat()
        time.sleep(0.5)
    held = bool(pin("HEAT_EN"))
    other.close()
    note("requests from any other connection also hold the watchdog off", None,
         f"HEAT_EN pin {'still high' if held else 'low'} 6.5 s after the supervisor's connection went quiet, "
         f"while a second connection sent a request every 0.5 s", held=held)
    io.set("HEAT_EN", False)

    # 9. the node not answering: how long one request keeps the supervisor's loop
    stall = socket.socket()
    stall.bind(("127.0.0.1", 0))
    stall.listen(1)                                              # accepts, never answers
    dead = pn.RemoteIoNode("127.0.0.1", stall.getsockname()[1])
    t0 = time.monotonic()
    try:
        dead.snapshot()
        how = "answered"
    except Exception as e:                                       # noqa: BLE001
        how = type(e).__name__
    t_stall = time.monotonic() - t0
    stall.close()
    srv.shutdown(); srv.server_close()
    try:
        io.close()
    except Exception:                                            # noqa: BLE001
        pass
    t0 = time.monotonic()
    try:
        io.snapshot()
        how2 = "answered"
    except Exception as e:                                       # noqa: BLE001
        how2 = type(e).__name__
    t_gone = time.monotonic() - t0
    note("a node that accepts and never answers costs one request about 2 s (two tries of 1 s)", 1.9 < t_stall < 2.3,
         f"{how} after {t_stall:.2f} s; a node that is gone: {how2} after {t_gone * 1000:.0f} ms",
         stall_s=round(t_stall, 3), gone_s=round(t_gone, 4))
    node.close()

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "pinode.json").write_text(json.dumps(dict(control=a.control, results=results), indent=1, default=str) + "\n")
    fails = [r["check"] for r in results if r["ok"] is False]
    print(f"\n{len(results)} checks, {len(fails)} failed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
