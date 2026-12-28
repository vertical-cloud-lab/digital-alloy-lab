"""A second, independent look at finding C-03 (issue 666, audit 7 of 8).

scan_programs.py runs every layer through the host driver's rules and the firmware's own C check. This script uses
neither. It reads the committed programs' own arrays and applies the scan controller's rules as PROTOCOL.md states
them (PR 556, control/xy2-100/PROTOCOL.md, the table of list errors), with plain geometry:

  POWER       a mark above the limits block's power ceiling: 300 W (xy2.default_limits)
  MARK_SHORT  a mark shorter than one position bit: 1 / K16 = 2.71 um at f = 254 mm and 0.35 rad
  RUN_SLOW    travel over gate-on time under the speed floor, 100 mm/s. The gate stays on for the mark's own time
              plus (laser_off_delay - laser_on_delay), 250 us in the programs' own timing block
  GATE_LONG   one unbroken gate-on stretch longer than the bed allows: 67.77 ms on the round beds, and on the T3 bed
              300 ms asked for, 291.24 ms on a board whose JP2 time is at its short end. A contour whose marks join
              end to start is one stretch

It counts the programs as committed, with the hatch not turned toward the lens axis (the supervisor's default turns
it, which splits more vectors). So its counts are to be compared with scan_programs.py's "hatch as committed" rows.

Run:  /tmp/venv/bin/python scan_programs_by_hand.py     (writes out/scan-programs-by-hand.json and .md)
"""
from __future__ import annotations

import argparse
import json
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
POWER_MAX_W = 300.0
FLOOR_MM_S = 100.0
BIT_UM = 1e3 / (65536.0 / (2.0 * 254.0 * 0.35))          # one 16-bit position step on the powder, micrometers
GATE_MAX_S = {"round": 0.06777, "t3_asked": 0.300, "t3_jp2_short": 0.29124}


def layers(z):
    seg = np.cumsum(z["seg_delta_um"].astype(np.int64), axis=0) / 1e3      # mm: x0, y0, x1, y1
    ptr = z["layer_ptr"]
    for k in range(len(ptr) - 1):
        s = slice(int(ptr[k]), int(ptr[k + 1]))
        yield k, seg[s], z["kind"][s], z["part"][s]


def check(path, bed):
    z = np.load(path, allow_pickle=True)
    meta = json.loads(str(z["meta"]))
    t = meta["timing"]
    extra = t["laser_off_delay"] - t["laser_on_delay"]
    psets = meta["psets"]
    parts = meta["parts"]
    pw = np.array([[psets[p["pset"]]["P_hatch"], psets[p["pset"]]["P_contour"]] for p in parts])
    sp = np.array([[psets[p["pset"]]["v_hatch"], psets[p["pset"]]["v_contour"]] for p in parts])
    gmax = GATE_MAX_S["t3_jp2_short"] if bed == "t3" else GATE_MAX_S["round"]
    out = dict(program=pathlib.Path(path).name, layers=0, marks=0, refused_layers=0,
               layers_by_rule=dict(POWER=0, MARK_SHORT=0, RUN_SLOW=0, GATE_LONG=0),
               marks_by_rule=dict(POWER=0, MARK_SHORT=0, RUN_SLOW=0), longest_gate_ms=0.0, peak_power_W=0.0,
               shortest_slow_um=None, longest_slow_um=None, first_refused_layer=None)
    for k, seg, kind, part in layers(z):
        L = np.hypot(seg[:, 2] - seg[:, 0], seg[:, 3] - seg[:, 1])            # mm
        v = sp[part, kind]
        P = pw[part, kind]
        t_mark = L / v
        gate = t_mark + extra
        short = L * 1e3 < BIT_UM
        slow = (~short) & (L / gate < FLOOR_MM_S)
        over = P > POWER_MAX_W
        # gate stretches: a contour mark that starts where the last mark ended keeps the gate on
        joined = np.zeros(len(L), bool)
        if len(L) > 1:
            joined[1:] = (kind[1:] == 1) & (kind[:-1] == 1) & (part[1:] == part[:-1]) & \
                         (np.hypot(seg[1:, 0] - seg[:-1, 2], seg[1:, 1] - seg[:-1, 3]) < 1e-6)
        longest, run = 0.0, 0.0
        for i in range(len(L)):
            run = run + t_mark[i] if joined[i] else t_mark[i]
            longest = max(longest, run + extra)
        long_ = longest > gmax
        out["layers"] += 1
        out["marks"] += int(len(L))
        out["peak_power_W"] = max(out["peak_power_W"], float(P.max()) if len(P) else 0.0)
        out["longest_gate_ms"] = max(out["longest_gate_ms"], round(longest * 1e3, 2))
        for name, arr in (("POWER", over), ("MARK_SHORT", short), ("RUN_SLOW", slow)):
            n = int(arr.sum())
            out["marks_by_rule"][name] += n
            out["layers_by_rule"][name] += 1 if n else 0
        out["layers_by_rule"]["GATE_LONG"] += 1 if long_ else 0
        if slow.any():
            lo, hi = float(L[slow].min() * 1e3), float(L[slow].max() * 1e3)
            out["shortest_slow_um"] = lo if out["shortest_slow_um"] is None else min(out["shortest_slow_um"], lo)
            out["longest_slow_um"] = hi if out["longest_slow_um"] is None else max(out["longest_slow_um"], hi)
        if over.any() or short.any() or slow.any() or long_:
            out["refused_layers"] += 1
            if out["first_refused_layer"] is None:
                out["first_refused_layer"] = k
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--process", default="/tmp/wt/pr556/desktop-lpbf/fast-track/process/out")
    ap.add_argument("--out", default=str(HERE / "out"))
    a = ap.parse_args()
    rows = [check(f"{a.process}/{name}.npz", bed) for name, bed in (
        ("build_first_coupons_15mm", "d40"), ("build_t3_three_bars_11mm", "t3"),
        ("rung1_bare_plate", "d40"), ("rung2_single_tracks", "d40"))]
    out = pathlib.Path(a.out)
    (out / "scan-programs-by-hand.json").write_text(json.dumps(rows, indent=1) + "\n")
    md = ["Counted from the programs' own arrays with the rules as PROTOCOL.md states them (hatch as committed, not "
          "turned). No code from the driver or the firmware is used.", "",
          "| Program | Layers refused | POWER | MARK_SHORT | RUN_SLOW | GATE_LONG | Longest gate | Peak power | "
          "Marks under the speed floor |", "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lb, mb = r["layers_by_rule"], r["marks_by_rule"]
        slow = (f"{mb['RUN_SLOW']} marks, {r['shortest_slow_um']:.1f} to {r['longest_slow_um']:.1f} um long"
                if mb["RUN_SLOW"] else "none")
        md.append(f"| `{r['program']}` | {r['refused_layers']} of {r['layers']} | {lb['POWER']} layers, "
                  f"{mb['POWER']} marks | {lb['MARK_SHORT']} layers, {mb['MARK_SHORT']} marks | {lb['RUN_SLOW']} layers "
                  f"| {lb['GATE_LONG']} layers | {r['longest_gate_ms']:.2f} ms | {r['peak_power_W']:.0f} W | {slow} |")
    (out / "scan-programs-by-hand.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
