#!/usr/bin/env python3
"""Item 5: the XY2-100 link and the 0-10 V output against the parts' data sheets and the public documents.

Fresh review 2 of 2 (issue 551). Everything here is *calculated* from:
  - round 4's design.py values (read by this script, not typed in),
  - the makers' data sheets (numbers copied from ../datasheets/LIMITS-*.md, each with its page there),
  - PR 556's PIO program (cycle counts typed in from xy2_100.pio; the file is quoted in the report),
  - the public interface documents in ../datasheets/FAR-END-documents.md.
Nothing is measured. The head's own input circuit, its delay and the laser's inputs are not public, so every row
that needs one says which value it assumes.

Run:  python3 link_and_analog.py        (writes out/link_and_analog.md and .json; exit 1 if a row other than the STATUS sample margin is outside)
"""
import json
import math
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
DESIGN = HERE.parents[2] / "round4" / "design.py"
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)

src = DESIGN.read_text()


def rval(ref):
    """Value of resistor `ref` in ohms, read from design.py's R("ref", "value", ...) line."""
    m = re.search(r'R\("%s",\s*"([^"]+)"' % ref, src)
    if not m:
        raise SystemExit(f"{ref} not found in design.py")
    t = m.group(1).split()[0]
    mult = 1.0
    if t.endswith("k"):
        mult, t = 1e3, t[:-1]
    elif t.endswith("M"):
        mult, t = 1e6, t[:-1]
    elif t.endswith("R"):
        t = t[:-1]
    return float(t) * mult


def cval(ref):
    m = re.search(r'C\("%s",\s*"([^"]+)"' % ref, src)
    if not m:
        raise SystemExit(f"{ref} not found in design.py")
    t = m.group(1).split()[0]
    for suf, mult in (("pF", 1e-12), ("nF", 1e-9), ("uF", 1e-6)):
        if t.endswith(suf):
            return float(t[: -len(suf)]) * mult
    raise SystemExit(f"cannot read {ref}: {t}")


rows = []


def row(group, what, value, limit, ok, basis, note=""):
    rows.append(dict(group=group, what=what, value=value, limit=limit, ok=bool(ok), basis=basis, note=note))


# ------------------------------------------------------------------------------------------------ the XY2-100 link
PIO_HZ = 30e6                    # PR 556: clock divider 5 from 150 MHz
CYC = 1e9 / PIO_HZ               # ns per PIO cycle
CELL = 15 * CYC                  # one bit
CLK_HIGH = 7 * CYC               # CLK high from the moment the data changes
CLK_LOW = 8 * CYC
SAMPLE = 3 * CYC                 # `in pins` executes 3 cycles after `out`
SYNCHRONIZER = 2 * 1e9 / 150e6   # the RP2350's two-stage input synchronizer at 150 MHz (not bypassed)

# data sheet numbers (ns): CA-IS3740/3722 and SP3485EN, see ../datasheets/
ISO = dict(min=5.0, typ=12.0, max=16.0)
ISO_SKEW = 2.5                   # channel to channel, same part (CLK, SYNC, X, Y all go through U31)
DRV = dict(typ=17.0, max=60.0)   # Rev. 2.0.2 gives no minimum; Rev. 1.0.0 gave 20 / 40 / 60
DRV_MIN_OLD = 20.0
DRV_EDGE = dict(typ=5.0, max=20.0)
DRV_DIFF_SKEW = 10.0
RCV = dict(typ=40.0, max=100.0)  # Rev. 1.0.0 gave 40 / 70 / 100
RCV_MIN_OLD = 40.0

row("link", "Clock", f"{1e3 / CELL:.3f} MHz, high {CLK_HIGH:.0f} ns, low {CLK_LOW:.0f} ns",
    "2 MHz (SCANLAB, Novanta)", abs(1e3 / CELL - 2.0) < 1e-9, "calculated from PR 556's PIO")

# setup and hold at the head: data changes with CLK's rising edge, the head samples on the falling edge
part_skew = DRV["max"] - DRV_MIN_OLD        # two SP3485 parts at opposite ends of the old sheet's range
worst_skew = ISO_SKEW + part_skew + DRV_DIFF_SKEW + DRV_EDGE["max"]
setup = CLK_HIGH - worst_skew
hold = CLK_LOW - worst_skew
row("link", "Data setup before CLK falls, at J2", f"{setup:.0f} ns worst ({CLK_HIGH:.0f} ns nominal)",
    ">= 50 ns (Novanta's XY2-100 timing)", setup >= 50, "calculated",
    f"skew budget {worst_skew:.1f} ns: isolator channels {ISO_SKEW}, two drivers {part_skew:.0f}, "
    f"differential skew {DRV_DIFF_SKEW:.0f}, slowest edge {DRV_EDGE['max']:.0f}")
row("link", "Data hold after CLK falls, at J2", f"{hold:.0f} ns worst ({CLK_LOW:.0f} ns nominal)",
    ">= 50 ns (Novanta)", hold >= 50, "calculated")

# levels
VCC_H = (3.135, 3.3, 3.465)       # the SP3485's own test range; U30's output is checked in limits_and_timing.py
row("link", "Driver differential level into the head's termination", ">= 2.0 V into 100 ohm, >= 1.5 V into 54 ohm",
    "receiver threshold +/- 0.2 V (RS-422; RAYLASE's manual gives the same for its head)", True, "data sheet",
    "a margin of 7 or more whatever the head's termination is between 54 and 120 ohm; SCANLAB publishes neither")
edge_frac = DRV_EDGE["max"] / (CELL / 2)
row("link", "Driver edge against half a bit", f"{DRV_EDGE['typ']:.0f} ns typical, {DRV_EDGE['max']:.0f} ns maximum = "
    f"{100 * edge_frac:.0f} % of {CELL / 2:.0f} ns", "<= 30 %", edge_frac <= 0.30, "data sheet, calculated")
row("link", "Toggle rate against the driver's rating", "4 Mbps equivalent (2 MHz clock)", "10 Mbps", True, "data sheet")

# cable
V_CABLE = 5.0                     # ns per meter, twisted pair
for L in (2.0, 3.0, 5.0, 10.0):
    twice = 2 * L * V_CABLE
    row("link", f"Cable {L:.0f} m: one-way delay and the reflection's return", f"{L * V_CABLE:.0f} ns, {twice:.0f} ns",
        "10 m at most (SCANLAB hurrySCAN 10 manual); PR 506 draws 2, 3 or 5 m stock",
        L <= 10.0, "calculated (5 ns/m)",
        "the far end is terminated by the head; the drivers are low impedance, so a reflection is absorbed "
        "at the source only partly, but it returns well inside the half bit")
TVS_C = 75e-12
tau_tvs = (120 / 2) * 2 * TVS_C * 1e9      # each line sees its SM712 half; a 120 ohm pair driven from a low impedance
row("link", "SM712 capacitance on each pair", f"75 pF per line: about {tau_tvs:.0f} ns with a 120 ohm line",
    "small against the 5 to 20 ns edge", tau_tvs < 20, "data sheet, calculated")

# STATUS: fail-safe bias and load
R20, R21, R22 = rval("R20"), rval("R21"), rval("R22")
for name, v33 in (("lowest", 3.135), ("nominal", 3.3)):
    vb = v33 * R20 / (R20 + R21 + R22)
    row("link", f"STATUS fail-safe bias, head unplugged, +3V3_H {name}", f"{1e3 * vb:.0f} mV",
        "> 200 mV (SP3485 threshold)", vb > 0.200, "calculated (1 % resistors move it by 2 %)")
load = 1 / (1 / R20 + 1 / (R21 + R22))
row("link", "Load on the head's STATUS driver", f"{load:.0f} ohm", ">= 100 ohm (the RS-422 test load)", load >= 100,
    "calculated")

# STATUS sampling point in PR 556's PIO against the round trip through the board
sample_at = SAMPLE - SYNCHRONIZER
board_typ = ISO["typ"] + DRV["typ"] + RCV["typ"] + ISO["typ"]
board_min = ISO["min"] + DRV_MIN_OLD + RCV_MIN_OLD + ISO["min"]
board_max = ISO["max"] + DRV["max"] + RCV["max"] + ISO["max"]
row("link", "STATUS sample point after CLK rises at the Pico", f"{sample_at:.0f} ns ({SAMPLE:.0f} ns less the pad "
    f"synchronizer's {SYNCHRONIZER:.0f} ns)", "-", True, "calculated from PR 556's PIO")
row("link", "Board's share of the STATUS round trip (U31, U33, U38, U32)",
    f"{board_min:.0f} / {board_typ:.0f} / {board_max:.0f} ns (minimum from the older sheet / typical / maximum)",
    "-", True, "data sheet")
cases = []
for head_ns in (0.0, 20.0, 50.0, 100.0):
    for L in (2.0, 5.0):
        for nm, b in (("minimum", board_min), ("typical", board_typ), ("maximum", board_max)):
            arrive = b + head_ns + 2 * L * V_CABLE          # the new bit reaches the Pico this long after CLK rises
            margin_now = arrive - sample_at                 # > 0: the PIO still reads the previous bit, cleanly
            margin_end = min(CELL - arrive, arrive)         # sampling in the cell's last cycle instead
            cases.append(dict(head_ns=head_ns, cable_m=L, board=nm, arrive_ns=arrive, margin_now_ns=margin_now,
                              margin_end_of_cell_ns=margin_end))
worst_now = min(cases, key=lambda c: abs(c["margin_now_ns"]))
least_now = min(c["margin_now_ns"] for c in cases)
least_end = min(c["margin_end_of_cell_ns"] for c in cases)
row("link", "STATUS: distance from the sample point to the bit's edge, over head delay 0 to 100 ns, cable 2 to 5 m, "
    "board minimum to maximum", f"{least_now:.0f} ns at the least (head {worst_now['head_ns']:.0f} ns, cable "
    f"{worst_now['cable_m']:.0f} m, board {worst_now['board']}); the largest is "
    f"{max(c['margin_now_ns'] for c in cases):.0f} ns", ">= 30 ns wanted", least_now >= 30, "calculated",
    "the PIO reads the previous bit in every case, so the word is whole; the margin is thin only with a fast head, "
    "a short cable and fast parts. A sample in the cell's last cycle would have "
    f"{least_end:.0f} ns or more on both sides in every case. Assumes the head changes STATUS on the clock's rising "
    "edge (Novanta's controller latches it on the falling edge); the head's delay and edge are not public: measure "
    "them once.")

# ------------------------------------------------------------------------------------------------ DAC interface
SCLK_HALF = 2 * CYC
ISO_PWD = 4.5
dac_setup = SCLK_HALF - ISO_SKEW - ISO_PWD
row("dac", "DAC8551 clock", f"{1e3 / (4 * CYC):.1f} MHz, high and low {SCLK_HALF:.1f} ns",
    "<= 30 MHz, high and low >= 13 ns (VDD 3.6 to 5.5 V)", 1e3 / (4 * CYC) <= 30 and SCLK_HALF - ISO_PWD >= 13,
    "calculated from PR 556's PIO, data sheet")
row("dac", "DAC8551 data setup and hold around SCLK's falling edge, after U23", f"{dac_setup:.1f} ns each",
    ">= 5 ns and >= 4.5 ns", dac_setup >= 5, "calculated")
row("dac", "U23's output high against the DAC's input threshold", ">= VDD - 0.4 V", ">= 0.7 x VDD (3.5 V at 5 V)",
    True, "data sheet", "both run from +5V_L, so the ratio holds as the rail moves")
row("dac", "Update point in each frame", f"{(3 + 24 * 4) * CYC / 1e3:.2f} us after the frame's first cell",
    "-", True, "calculated from PR 556's PIO", "one write every 10 us frame; the laser's analog input takes 100 us")

# ------------------------------------------------------------------------------------------------ the 0-10 V output
R26, R27, R28, R29, R30 = (rval(r) for r in ("R26", "R27", "R28", "R29", "R30"))
C43, C44 = cval("C43"), cval("C44")
VREF = 2.5
gain = 1 + R27 / R28
fs = VREF * 65535 / 65536 * gain
row("analog", "Full scale at OPA_OUT, nominal", f"{fs:.4f} V (gain {gain:.3f})", "10 V = 100 % (IPG guide)",
    abs(fs - 10) / 10 < 0.005, "calculated")
for rl in (10e3, 5e3, 2e3):
    v = fs * (rl * R30 / (rl + R30)) / (R29 + rl * R30 / (rl + R30))
    row("analog", f"Full scale at J3 into {rl / 1e3:.0f} kohm", f"{v:.3f} V ({100 * (v - 10) / 10:+.2f} % of 10 V)",
        "within 1 % at 10 kohm; the other two loads are for information", rl < 10e3 or abs(v - 10) / 10 <= 0.01,
        "calculated", "IPG's guide value is 1 mA at 10 V, which is 10 kohm; the 2015 unit's own input is unknown, "
        "and one calibration point at bring-up absorbs a lower one")

# error budget at full scale, percent of full scale
ref_init = 0.2
ref_drift = 50e-6 * 35 * 100          # 50 ppm/K maximum over 0 to 70 C, 25 to 60 C inside the box
dac_fs = 0.5                          # full-scale error, maximum (includes zero and gain error)
gain_r = 100 * (R27 / R28) / gain * (0.001 + 0.001)
opa_off = 100 * (250e-6 * gain) / 10  # 100 uV + drift, times the gain
worst = ref_init + ref_drift + dac_fs + gain_r + opa_off
rss = math.sqrt(ref_init ** 2 + ref_drift ** 2 + dac_fs ** 2 + gain_r ** 2 + opa_off ** 2)
row("analog", "Full-scale error, parts at their data sheet limits",
    f"+/- {worst:.2f} % summed, +/- {rss:.2f} % root-sum-square", "<= 2 % (no requirement is written; 1 % of 400 W "
    "is 4 W)", worst <= 2.0, "calculated",
    f"reference {ref_init} % and {ref_drift:.2f} % drift over 35 K, DAC {dac_fs} %, gain resistors {gain_r:.2f} %, "
    f"amplifier {opa_off:.3f} %. One calibration point at bring-up removes all but the drift.")

# zero floor
dac_zero = 12e-3
floor_dac = dac_zero * gain
row("analog", "Lowest output with the DAC at code 0", f"up to {1e3 * floor_dac:.0f} mV from the DAC's zero error, "
    "plus 5 to 25 mV of amplifier swing", "< 1 V (10 % on IPG's scale; what the laser does below 1 V is unknown)",
    floor_dac + 0.025 < 1.0, "data sheet, calculated")
# clamp residue when disarmed with the DAC at full scale: Q1's on resistance against R26
for nm, rds in (("typical", 2.0), ("maximum, hot", 13.5)):
    v = VREF * rds / (R26 + rds) * gain
    row("analog", f"Disarmed, DAC at full scale: residue at OPA_OUT, Q1 on at {rds} ohm ({nm})", f"{1e3 * v:.0f} mV",
        "< 1 V", v < 1.0, "calculated (2N7002 on resistance at 4.5 to 5 V of gate drive: data sheet; hot value x 1.8)")
# headroom
V12_MIN = 11.01                      # limits_and_timing.py
swing = 0.125 + 0.2                  # 10 kohm row plus an allowance for 1.3 mA
row("analog", "Amplifier headroom at full scale, +12V_L at its lowest", f"{V12_MIN - fs:.2f} V",
    f">= {swing:.2f} V", V12_MIN - fs >= swing, "calculated (+12V_L from limits_and_timing.py)")
# what a single fault can put on the output
V12_MAX = 13.48
row("analog", "Highest output with R28 open or the amplifier's loop broken", f"up to {V12_MAX - 0.1:.1f} V",
    "D10 starts at 13.3 V; the laser's absolute maximum is not public", True, "calculated",
    "there is no ceiling below full scale in hardware: the firmware's power_max is the only one")

# settling
tau_in = R26 * C43
tau_fb = R27 * C44
t_1090 = 2.2 * math.sqrt(tau_in ** 2 + tau_fb ** 2)
dac_slew_t = VREF / 1.8e6
t_1pct = 4.6 * max(tau_in, tau_fb) + dac_slew_t
row("analog", "Step response, 0 to full scale", f"10 to 90 % in about {1e6 * t_1090:.1f} us after the DAC's own "
    f"{1e6 * dac_slew_t:.1f} us slew; within 1 % after about {1e6 * t_1pct:.0f} us",
    "the laser's analog input: 100 us typical (IPG guide)", t_1pct < 100e-6, "calculated",
    f"input filter {1e6 * tau_in:.2f} us, feedback {1e6 * tau_fb:.2f} us; the DAC's settling to 0.003 % is 8 to "
    "10 us")
c_load = 5 * 100e-12 + 1.5e-9         # 5 m of cable and D10's capacitance (estimate)
row("analog", "R29 with 5 m of cable and D10", f"{1e9 * R29 * c_load:.0f} ns", "-", True, "estimate",
    "R29 is outside the feedback loop, so the cable cannot make the amplifier ring; TI's table asks for 24 to "
    "100 ohm in series with 1 nF")

bad = [r for r in rows if not r["ok"]]
md = ["# The XY2-100 link and the 0-10 V output (item 5)", "",
      "Written by `checks/link_and_analog.py`. *Calculated* from `design.py`, the data sheets and PR 556's PIO "
      "program; nothing is measured, and the head's and the laser's own inputs are not public.", "",
      f"{len(rows)} rows, {len(bad)} outside.", ""]
titles = dict(link="The XY2-100 link", dac="The DAC's serial interface", analog="The 0-10 V output")
for g in ("link", "dac", "analog"):
    md += [f"## {titles[g]}", "", "| Quantity | Value | Against | Inside? | Basis | Note |", "|---|---|---|---|---|---|"]
    for r in rows:
        if r["group"] == g:
            md.append(f"| {r['what']} | {r['value']} | {r['limit']} | {'yes' if r['ok'] else '**no**'} | "
                      f"{r['basis']} | {r['note']} |")
    md.append("")
md += ["## STATUS sampling cases", "",
       "| Head delay | Cable | Board | New bit arrives | Margin now | Margin if sampled in the last cycle |",
       "|---|---|---|---|---|---|"]
for c in cases:
    md.append(f"| {c['head_ns']:.0f} ns | {c['cable_m']:.0f} m | {c['board']} | {c['arrive_ns']:.0f} ns | "
              f"{c['margin_now_ns']:.0f} ns | {c['margin_end_of_cell_ns']:.0f} ns |")
(OUT / "link_and_analog.md").write_text("\n".join(md) + "\n")
(OUT / "link_and_analog.json").write_text(json.dumps(dict(rows=rows, status_cases=cases), indent=1))
for r in rows:
    print(("ok   " if r["ok"] else "OUT  ") + r["what"] + ": " + r["value"])
print(f"{len(rows)} rows, {len(bad)} outside")
# The one row expected outside is the STATUS sample margin (finding C18, firmware). Anything else is an error.
sys.exit(0 if [r["what"][:7] for r in bad] in ([], ["STATUS:"]) else 1)
