"""What FT-1's committed scan programs ask of the scan card, in the numbers a limits file and a gate watchdog need.

For issue 550. Each committed program (`../../process/out/*.npz`) is loaded as the supervisor would load it: the hatch
turned toward the lens axis (`backref.inward_program`, the default "inward" rule). Per program it reports:

- the longest time LASERON stays high without a break: one polyline's marks, plus its polygon delays (the RTC keeps
  the laser on through them unless a variable polygon delay passes the edge level, which `ftctl` turns off; RTC4
  manual pp. 16-22), minus the laser-on delay, plus the laser-off delay;
- the slowest mark, the highest power, the shortest and longest mark;
- the most RTC4 list commands in a layer (the card holds 4,000; `hw/rtc4.py`'s count);
- the most energy delivered in a layer, with the polygon delays counted as laser-on;
- each polyline's mean speed while lit: its length over its LASERON time. A zero-length mark is lit for the laser-off
  delay minus the laser-on delay with the mirrors still, and a very short one nearly so, though its nominal speed
  passes the mm/s floor. The table counts the polylines that average under the floor and gives the longest still
  exposure.

Then the card-unit check: every mark's speed and power converted to the RTC4's units as `hw/rtc4.py` does (bits/ms,
10-bit DAC counts), converted back with constants that don't come from `Config` (the field's half-width in mm and the
DAC's full scale, as a limits file would hold them), and checked against the speed floor and the power ceiling. A
demonstration injects a units bug into the conversion and shows that the mm/s check (`backref`) passes it while the
card-unit check refuses it.

Run from `desktop-lpbf/fast-track/control/`:

    python custom-control/program_limits.py           # writes custom-control/out/program_limits.csv and the README table
    python custom-control/program_limits.py --check   # exits 1 if the README table is stale
"""
from __future__ import annotations

import argparse
import csv
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
CONTROL = HERE.parent
sys.path.insert(0, str(CONTROL))

from ftctl import backref                                   # noqa: E402
from ftctl.config import Config                              # noqa: E402
from ftctl.hw.rtc4 import LIST_MAX, Rtc4Scan                 # noqa: E402
from ftctl.scanprog import load_npz, polylines               # noqa: E402

PROGRAMS = sorted((CONTROL.parent / "process" / "out").glob("*.npz"))
OUT = HERE / "out" / "program_limits.csv"
README = HERE / "README.md"
BEGIN, END = "<!-- BEGIN program-limits -->", "<!-- END program-limits -->"

# Independent constants for the card-unit check, as a limits file would hold them (estimates until the burned grid and
# the calorimetric check replace them): the field's half-width that ±32,767 bits span, and the DAC's full scale.
FIELD_HALF_MM = 254.0 * 0.35            # f-theta f x optical half-angle: 88.9 mm (hurrySCAN 25, LINOS f = 254 mm)
DAC_FULL = 1023                         # 10-bit ANALOG OUT1, 0-10 V
V_FULL = 10.0
P_AT_V = {1.0: 40.0, 10.0: 400.0}       # laser: 1-10 V = 40-400 W (Config's linear calibration, an estimate)


def card_units(layer, cfg: Config, conv_bug: float = 1.0):
    """Every mark of a layer as hw/rtc4.py sends it: (speed in bits/ms, DAC counts). conv_bug scales the speed
    conversion to stand for a units bug inside it (1.0: none)."""
    card = Rtc4Scan(cfg, timing={}, dll=object())
    spd, dac = [], []
    for _start, run in polylines(layer):
        for _p1, P, v, _kind in run:
            spd.append(v * card.K / 1000.0 * conv_bug)
            dac.append(card.da(P))
    return np.array(spd), np.array(dac)


def card_check(spd_bits_ms, dac, floor_mm_s: float, ceiling_W: float):
    """The card-unit check: speeds and powers back in mm/s and W from the independent constants. Returns the list of
    problems (empty when the layer passes)."""
    k_ind = 32767.0 / FIELD_HALF_MM                         # bits/mm from the field, not from Config.scan.K
    v_mm_s = spd_bits_ms * 1000.0 / k_ind
    volts = dac / DAC_FULL * V_FULL
    (v1, p1), (v2, p2) = sorted(P_AT_V.items())
    P_W = np.where(volts <= 0, 0.0, p1 + (volts - v1) * (p2 - p1) / (v2 - v1))
    bad = []
    if (v_mm_s < floor_mm_s * 0.999).any():
        bad.append(f"{int((v_mm_s < floor_mm_s * 0.999).sum())} marks below {floor_mm_s:g} mm/s at the card "
                   f"(slowest {v_mm_s.min():.3g} mm/s)")
    if (P_W > ceiling_W * 1.001).any():
        bad.append(f"{int((P_W > ceiling_W * 1.001).sum())} marks above {ceiling_W:g} W at the card")
    return bad


def stats(path: pathlib.Path, cfg: Config) -> dict:
    prog0 = load_npz(path)
    axis = backref.axis_xy(cfg.scan)
    prog, turned = backref.inward_program(prog0, axis)
    tm = prog.timing()
    tick = tm["tick"]
    worst = dict(on_ms=0.0, on_layer=-1, E_J=0.0, E_layer=-1, cmds=0, t_list=0.0)
    vmin, pmax, Lmin, Lmax, nzero, nshort, n_marks = math.inf, 0.0, math.inf, 0.0, 0, 0, 0
    floor = cfg.backref.min_speed_mm_s
    n_lit_slow, still_s = 0, 0.0
    bad_card = 0
    for k in range(prog.n_layers):
        layer = prog.layer(k)
        E = 0.0
        t = 0.0
        n_poly = 0
        for _start, run in polylines(layer):
            n_poly += 1
            cur = _start
            seq = 0.0
            L_poly = 0.0
            for i, (p1, P, v, _kd) in enumerate(run):
                L = float(np.hypot(*(p1 - cur)))
                dt = math.ceil(L / v / tick - 1e-9) * tick
                seq += dt + (tm["polygon_delay"] if i else 0.0)
                vmin, pmax = min(vmin, v), max(pmax, P)
                Lmin, Lmax = min(Lmin, L), max(Lmax, L)
                nzero += int(L < 1e-3)
                nshort += int(L < 0.05)
                n_marks += 1
                L_poly += L
                cur = p1
            on = max(seq - tm["laser_on_delay"] + tm["laser_off_delay"], 0.0)
            if on > 0 and L_poly < floor * on * 0.999:
                n_lit_slow += 1
                if L_poly < 1e-3:
                    still_s = max(still_s, on)
            E += run[0][1] * on
            t += seq
            if on * 1e3 > worst["on_ms"]:
                worst["on_ms"], worst["on_layer"] = on * 1e3, k
        cmds = 12 + 2 * len(layer) + 2 * n_poly                  # hw/rtc4.py's count
        worst["cmds"] = max(worst["cmds"], cmds)
        if E > worst["E_J"]:
            worst["E_J"], worst["E_layer"] = E, k
        spd, dac = card_units(layer, cfg)
        bad_card += bool(card_check(spd, dac, cfg.backref.min_speed_mm_s, cfg.laser.p_max_W))
    return dict(program=path.name, layers=prog.n_layers, marks=n_marks, hatch_turned=turned,
                longest_on_ms=round(worst["on_ms"], 2), longest_on_layer=worst["on_layer"],
                slowest_mm_s=round(vmin, 1), max_W=round(pmax, 1), shortest_mark_mm=round(Lmin, 4),
                zero_length_marks=nzero, marks_under_50um=nshort, longest_mark_mm=round(Lmax, 2), max_cmds_layer=worst["cmds"],
                rtc4_list_max=LIST_MAX, max_energy_J_layer=round(worst["E_J"], 1),
                lit_polylines_below_floor=n_lit_slow, longest_still_exposure_us=round(still_s * 1e6),
                card_check_layers_failed=bad_card)


def units_bug_demo(cfg: Config) -> dict:
    """A conversion bug that divides by 1e6 instead of 1e3 (bits per microsecond taken for bits per millisecond): the
    recipe still says 800-1,250 mm/s, so backref's mm/s rule passes it, but the card would mark at 0.8-1.25 mm/s. The
    layer is checked as the supervisor loads it, with the hatch turned toward the axis."""
    prog = load_npz(PROGRAMS[0]) if PROGRAMS else None
    axis = backref.axis_xy(cfg.scan)
    layer = backref.make_inward(prog.layer(0), axis)
    errs, _ = backref.check_layer(cfg.backref, axis, layer)
    spd_ok, dac = card_units(layer, cfg)
    spd_bug, _ = card_units(layer, cfg, conv_bug=1e-3)
    return dict(program=prog.source.split("/")[-1], mm_s_check_errors=len(errs),
                card_check_clean=card_check(spd_ok, dac, cfg.backref.min_speed_mm_s, cfg.laser.p_max_W),
                card_check_with_bug=card_check(spd_bug, dac, cfg.backref.min_speed_mm_s, cfg.laser.p_max_W))


def table(rows) -> str:
    head = ("| Program | Layers | Longest LASERON (ms) | Slowest mark (mm/s) | Highest power (W) | Longest mark (mm) | "
            "Zero-length marks (under 1 µm) | Marks under 50 µm | Polylines lit at under 100 mm/s on average | Longest still exposure (µs) | "
            "Most RTC4 commands in a layer (of 4,000) | Most energy in a layer (J) | "
            "Layers failing the card-unit check |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    lines = [head]
    for r in rows:
        lines.append(f"| `{r['program']}` | {r['layers']} | {r['longest_on_ms']:.1f} | {r['slowest_mm_s']:g} | "
                     f"{r['max_W']:g} | {r['longest_mark_mm']:.1f} | {r['zero_length_marks']} | {r['marks_under_50um']:,} | "
                     f"{r['lit_polylines_below_floor']:,} | {r['longest_still_exposure_us']} | {r['max_cmds_layer']:,} | "
                     f"{r['max_energy_J_layer']:,.0f} | {r['card_check_layers_failed']} |")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="exit 1 if the README table is stale")
    a = ap.parse_args(argv)
    cfg = Config()
    rows = [stats(p, cfg) for p in PROGRAMS]
    demo = units_bug_demo(cfg)
    md = table(rows)
    text = README.read_text()
    i, j = text.find(BEGIN), text.find(END)
    if i < 0 or j < 0:
        print("README has no program-limits markers", file=sys.stderr)
        return 1
    new = text[: i + len(BEGIN)] + "\n" + md + "\n" + text[j:]
    if a.check:
        if new != text:
            print("custom-control/README.md's program-limits table is stale: run program_limits.py", file=sys.stderr)
            return 1
        print("program-limits table up to date")
        return 0
    OUT.parent.mkdir(exist_ok=True)
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    README.write_text(new)
    print(md)
    print("\nunits-bug demo:", demo)
    return 0


if __name__ == "__main__":
    sys.exit(main())
