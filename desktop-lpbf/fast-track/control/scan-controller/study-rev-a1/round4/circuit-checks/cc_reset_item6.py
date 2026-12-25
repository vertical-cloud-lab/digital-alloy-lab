#!/usr/bin/env python3
"""Round 4, item 6 (RESET as a fifth isolated 24 V input): the new input stage by itself, in its own small ngspice deck.

    python3 cc_reset_item6.py [<scratch name, default item6>]        # writes out/reset_input_<name>.json

The deck (values from the design's design.py, read from the scratch copy cc_scratch.py made):
  field side   FIN5 - R45 - FA5 - D45 (green LED) - FL5 - U45's LED - 0V_F, C80 from FA5 to 0V_F, D55 reversed across it
  logic side   U45's transistor from BTN_RC to GND, R63 to +3V3 and C64 to GND, into U53's Schmitt input
Models: the LEDs are the repo's own (faults_models.py: green 3.1 V at 5 mA, EL357N LED 1.2 V at 5 mA); a second pass
uses a 2.0 V LED for D45 (the figure the design note assumes). U45's transistor is a current source, CTR x the LED
current, that collapses below about 0.1 V (a model: the data sheet gives CTR at 5 mA only, and less at lower
currents, so near the threshold a real part needs more voltage than this deck says). CTR 50 % and 600 % are the ends
of the EL357N's range as the task gave it. Photocurrent lag 10 us (the repo's estimate for turn-on with a 10 k
pull-up; its 40 to 200 us turn-off estimate is not in the deck). U53: V_T- 0.6 to 1.3 V, V_T+ 1.3 to 2.2 V
(SN74LVC3G14 data sheet at 3 V, as models.py has them). IN1 and IN2 are the same stage without the capacitor, into
U50's inputs (V_IL 0.8 V, V_IH 2.0 V).

Cases:
  a  24 V (19, 24, 30 V) switched onto FIN5: time until BTN_RC is under V_T- (BTN rises), with and without C80; then
     the button opens (FIN5 open): time until BTN_RC is back over V_T+.
  b  the button stuck closed (FIN5 on the field 24 V), the field 24 V returns as a ramp with IN1 and IN2 made: when
     P1_OK's inputs are low (PERMITS_OK can go high, host alive) against when BTN rises. BTN after PERMITS_OK = the
     latch sets with no press.
  c  FIN5 swept slowly from 0 V: the voltage where BTN_RC passes V_T-, for the most and least sensitive part.
  d  the button stuck closed and the field 24 V on, then the 24 V dips to 0 V (a low-impedance source, which empties
     C80 through R45 as well) for 0.05 to 20 ms and returns in 0.1 ms: whether the permit inputs see the dip (PERMIT
     is cleared), whether BTN_RC recovers (BTN goes low), and whether BTN then rises after the permits are back.
Simulated (ngspice), except where a row says calculated.
"""
import itertools
import json
import os
import pathlib
import subprocess
import sys
import time

import numpy as np

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
SCRATCH = pathlib.Path(os.environ.get("CIRCUIT_CHECKS_SCRATCH", "/tmp/r4-circuit-checks"))
VT_MINUS, VT_PLUS = (0.6, 1.3), (1.3, 2.2)          # U53 (data sheet, VCC 3 V)
VIL, VIH = 0.8, 2.0                                  # U50's inputs (LVC at 3.3 V)
CTR = (0.5, 6.0)
DIPS = (0.05e-3, 0.2e-3, 0.5e-3, 1e-3, 2e-3, 3e-3, 5e-3, 8e-3, 12e-3, 20e-3)      # lengths of the field 24 V dip, case d
LEDS = {"green LED 3.1 V at 5 mA (the repo's model of the part)": "is=4.5e-29 n=2.0",
        "2.0 V LED (the design note's figure)": "is=4.5e-19 n=2.0"}


def models(led):
    return f"""
.model dgrn d {led}
.model dledel d is=1e-21 n=1.6
.model d4148 d is=2.52n n=1.752 rs=0.568 bv=100 ibv=100u
.subckt stage fin col params: ctr=1 cf=1u r=4.7k
R1 fin fa {{r}}
C1 fa 0 {{cf}}
Dr 0 fa d4148
D1 fa fl dgrn
Vs fl an 0
D2 an 0 dledel
Bph ph 0 V = I(Vs)
Rph ph phd 1k
Cph phd 0 10n
Bo col 0 I = {{ctr}} * max(V(phd), 0) * tanh(max(V(col), 0) / 0.05)
Cout col 0 20p
.ends
"""


def run(work, name, deck, cols):
    (work / f"{name}.cir").write_text(deck)
    r = subprocess.run(["ngspice", "-b", f"{name}.cir"], cwd=work, capture_output=True, text=True, timeout=600)
    f = work / f"{name}.txt"
    if r.returncode != 0 or not f.exists():
        raise RuntimeError((r.stdout + r.stderr)[-1500:])
    a = np.loadtxt(f, skiprows=1)
    f.unlink()
    return {c: a[:, i] for i, c in enumerate(["x"] + cols)}


def cross(t, y, level, direction, after=0.0):
    """First time y passes level (direction -1 falling, +1 rising) after `after`; None if it never does."""
    m = t >= after
    t, y = t[m], y[m]
    s = (y - level) * direction
    i = np.where((s[:-1] < 0) & (s[1:] >= 0))[0]
    if not len(i):
        return None
    i = i[0]
    return float(t[i] + (level - y[i]) * (t[i + 1] - t[i]) / (y[i + 1] - y[i]))


def ms(x):
    return None if x is None else round(x * 1e3, 4)


def case_a(work, parts, led_name, led):
    rows = []
    for v, ctr, cf in itertools.product((19.0, 24.0, 30.0), CTR, (parts["c80"], "1p")):
        t_on, t_off = 1e-3, 61e-3
        deck = "\n".join([
            "* item 6: a press on FIN5", models(led),
            f"Vb vb 0 {v}", f"Vc ctl 0 PWL(0 0 {t_on} 0 {t_on + 1e-6} 1 {t_off} 1 {t_off + 1e-6} 0)",
            "S1 vb fin ctl 0 sw1", ".model sw1 sw vt=0.5 vh=0.1 ron=1 roff=1e9",
            f"X1 fin btnrc stage ctr={ctr} cf={cf} r={parts['r45']}",
            f"Rpu vcc btnrc {parts['r63']}", f"Cb btnrc 0 {parts['c64']}", "Vcc vcc 0 3.3",
            ".control", "set wr_singlescale", "set wr_vecnames", "tran 2u 120m 0 2u uic", "wrdata a.txt v(btnrc) i(Vb)",
            ".endc", ".ic v(btnrc)=3.3 v(x1.fa)=0", ".end"])
        d = run(work, "a", deck, ["btnrc", "ivb"])
        t, y = d["x"], d["btnrc"]
        m = (t > t_off - 2e-3) & (t < t_off)
        rows.append(dict(
            fin5_V=v, ctr_pct=round(ctr * 100), c80="fitted" if cf != "1p" else "left out",
            press_to_btn_ms=dict(earliest_vt_minus_1p3=ms((cross(t, y, VT_MINUS[1], -1, t_on) or np.nan) - t_on),
                                 latest_vt_minus_0p6=ms((cross(t, y, VT_MINUS[0], -1, t_on) or np.nan) - t_on)),
            btn_rc_while_pressed_V=round(float(np.mean(y[m])), 3),
            led_current_while_pressed_mA=round(float(-np.mean(d["ivb"][m])) * 1e3, 2),
            release_to_btn_back_ms=dict(earliest_vt_plus_1p3=ms((cross(t, y, VT_PLUS[0], +1, t_off) or np.nan) - t_off),
                                        latest_vt_plus_2p2=ms((cross(t, y, VT_PLUS[1], +1, t_off) or np.nan) - t_off))))
    return rows


def case_b(work, parts, led_name, led):
    rows = []
    for tr, cf, (ctr_in, ctr_btn) in itertools.product((0.1e-3, 10e-3, 100e-3), (parts["c80"], "1p"),
                                                       ((0.5, 6.0), (6.0, 0.5), (0.5, 0.5), (6.0, 6.0))):
        tstop = tr + 40e-3
        deck = "\n".join([
            "* item 6: the field 24 V returns with the RESET button stuck closed and IN1, IN2 made", models(led),
            f"V24 f24 0 PWL(0 0 1m 0 {1e-3 + tr} 24)",
            f"X1 f24 in1 stage ctr={ctr_in} cf=1p r={parts['r41']}", f"R51 vcc in1 {parts['r51']}",
            f"X5 f24 btnrc stage ctr={ctr_btn} cf={cf} r={parts['r45']}",
            f"Rpu vcc btnrc {parts['r63']}", f"Cb btnrc 0 {parts['c64']}", "Vcc vcc 0 3.3",
            ".control", "set wr_singlescale", "set wr_vecnames", f"tran 2u {tstop} 0 {min(2e-6, tr / 200)} uic",
            "wrdata b.txt v(btnrc) v(in1) v(f24)", ".endc", ".ic v(btnrc)=3.3 v(in1)=3.3 v(x5.fa)=0 v(x1.fa)=0", ".end"])
        d = run(work, "b", deck, ["btnrc", "in1", "f24"])
        t = d["x"]
        p_early, p_late = cross(t, d["in1"], VIH, -1, 1e-3), cross(t, d["in1"], VIL, -1, 1e-3)
        b_early, b_late = cross(t, d["btnrc"], VT_MINUS[1], -1, 1e-3), cross(t, d["btnrc"], VT_MINUS[0], -1, 1e-3)
        ok = None not in (p_early, p_late, b_early, b_late)
        rows.append(dict(
            field_24V_rise_ms=tr * 1e3, c80="fitted" if cf != "1p" else "left out",
            ctr_in1_in2_pct=round(ctr_in * 100), ctr_u45_pct=round(ctr_btn * 100),
            permits_inputs_low_after_ms=dict(earliest=ms(p_early and p_early - 1e-3), latest=ms(p_late and p_late - 1e-3)),
            btn_rises_after_ms=dict(earliest=ms(b_early and b_early - 1e-3), latest=ms(b_late and b_late - 1e-3)),
            btn_after_permits_ms=dict(smallest=ms(b_early - p_late) if ok else None, largest=ms(b_late - p_early) if ok else None),
            latch_sets_with_no_press=("in every threshold corner" if ok and b_early > p_late else
                                      "in no threshold corner" if ok and b_late < p_early else
                                      "depends on the thresholds" if ok else "BTN or the permit inputs never cross")))
    return rows


def case_d(work, parts, led_name, led):
    """The field 24 V dips to 0 V and returns with the button stuck closed (FIN5 on the field 24 V): which dips re-arm."""
    rows = []
    every, none, dep = "in every threshold corner", "in no threshold corner", "depends on the thresholds"
    for T, cf, (ctr_in, ctr_btn) in itertools.product(DIPS, (parts["c80"], "1p"), ((0.5, 6.0), (6.0, 0.5), (0.5, 0.5), (6.0, 6.0))):
        t0, tf = 1e-3, 10e-6
        t_ret = t0 + tf + T
        deck = "\n".join([
            "* item 6: the field 24 V dips to 0 V and returns, RESET button stuck closed, IN1 and IN2 made", models(led),
            f"V24 f24 0 PWL(0 24 {t0} 24 {t0 + tf} 0 {t_ret} 0 {t_ret + 0.1e-3} 24)",
            f"X1 f24 in1 stage ctr={ctr_in} cf=1p r={parts['r41']}", f"R51 vcc in1 {parts['r51']}",
            f"X5 f24 btnrc stage ctr={ctr_btn} cf={cf} r={parts['r45']}",
            f"Rpu vcc btnrc {parts['r63']}", f"Cb btnrc 0 {parts['c64']}", "Vcc vcc 0 3.3",
            ".control", "set wr_singlescale", "set wr_vecnames", f"tran 2u {t_ret + 15e-3} 0 2u",
            "wrdata d.txt v(btnrc) v(in1)", ".endc", ".end"])
        d = run(work, "d", deck, ["btnrc", "in1"])
        t, b, q = d["x"], d["btnrc"], d["in1"]
        m = t > t0
        bmax, qmax = float(b[m].max()), float(q[m].max())
        tb, tq = float(t[m][b[m].argmax()]), float(t[m][q[m].argmax()])
        dropped = every if qmax > VIH else none if qmax < VIL else dep
        recovered = every if bmax > VT_PLUS[1] else none if bmax < VT_PLUS[0] else dep
        b_early, b_late = cross(t, b, VT_MINUS[1], -1, tb), cross(t, b, VT_MINUS[0], -1, tb)
        p_early, p_late = cross(t, q, VIH, -1, tq), cross(t, q, VIL, -1, tq)
        if dropped == none:
            verdict = "the permit inputs do not see the dip: PERMIT stays as it was"
        elif recovered == none or (None not in (b_late, p_early) and b_late < p_early):
            verdict = "PERMIT is cleared and stays clear (no new edge on BTN after the permits are back)" if dropped == every else dep
        elif dropped == every and recovered == every and None not in (b_early, p_late) and b_early > p_late:
            verdict = "PERMIT is cleared and sets again with no press, in every threshold corner"
        else:
            verdict = dep
        rows.append(dict(dip_ms=round(T * 1e3, 3), c80="fitted" if cf != "1p" else "left out",
                         ctr_in1_in2_pct=round(ctr_in * 100), ctr_u45_pct=round(ctr_btn * 100),
                         in1_highest_V=round(qmax, 3), permit_inputs_drop=dropped,
                         btn_rc_highest_V=round(bmax, 3), btn_rc_recovers=recovered,
                         btn_after_permits_ms=dict(smallest=ms(b_early - p_late) if None not in (b_early, p_late) else None,
                                                   largest=ms(b_late - p_early) if None not in (b_late, p_early) else None),
                         verdict=verdict))
    return rows


def case_c(work, parts, led_name, led):
    out = {}
    for ctr in CTR:
        deck = "\n".join([
            "* item 6: FIN5 swept slowly", models(led), "Vf fin 0 0",
            f"X1 fin btnrc stage ctr={ctr} cf=1p r={parts['r45']}", f"Rpu vcc btnrc {parts['r63']}", "Vcc vcc 0 3.3",
            ".control", "set wr_singlescale", "set wr_vecnames", "dc Vf 0 30 0.005", "wrdata c.txt v(btnrc) i(Vf)", ".endc",
            ".end"])
        d = run(work, "c", deck, ["btnrc", "ivf"])
        v, y, i = d["x"], d["btnrc"], -d["ivf"]
        row = {}
        for name, lvl in (("vt_minus_1p3", VT_MINUS[1]), ("vt_minus_0p6", VT_MINUS[0])):
            x = cross(v, y, lvl, -1)
            row[name] = dict(fin5_V=None if x is None else round(x, 2),
                             current_into_fin5_uA=None if x is None else round(float(np.interp(x, v, i)) * 1e6, 1))
        row["btn_rc_at_5V"] = round(float(np.interp(5.0, v, y)), 3)
        row["btn_rc_at_12V"] = round(float(np.interp(12.0, v, y)), 3)
        row["btn_rc_at_24V"] = round(float(np.interp(24.0, v, y)), 3)
        out[f"CTR {round(ctr * 100)} %"] = row
    lo, hi = out["CTR 600 %"]["vt_minus_1p3"], out["CTR 50 %"]["vt_minus_0p6"]
    return dict(by_ctr=out,
                no_part_registers_a_press_below=lo, every_part_registers_a_press_above=hi,
                at_5V=("a press for every part" if hi["fin5_V"] is not None and hi["fin5_V"] <= 5.0 else
                       "no press for any part" if lo["fin5_V"] is None or lo["fin5_V"] > 5.0 else "depends on the part"))


def main(name):
    import cc_scratch
    root = SCRATCH / name
    D = cc_scratch.load_design(root / "kicad" / "design.py", "cc_reset_design")
    P = {p.ref: p for p in D.PARTS}
    need = ("R45", "C80", "U45", "D45", "D55", "R63", "C64", "R41", "R51")
    miss = [r for r in need if r not in P]
    if miss:
        raise SystemExit(f"this design has no {', '.join(miss)}: not the item 6 variant, nothing to run")
    sv = cc_scratch.spice_value
    cap = lambda v: v.split()[0].replace("uF", "u").replace("nF", "n").replace("pF", "p")      # noqa: E731
    parts = dict(r45=sv(P["R45"].value), c80=cap(P["C80"].value), r63=sv(P["R63"].value), c64=cap(P["C64"].value),
                 r41=sv(P["R41"].value), r51=sv(P["R51"].value))
    work = root / "reset_input"
    work.mkdir(exist_ok=True)
    t0 = time.time()
    out = dict(about=__doc__.split("\n\n")[2].replace("\n", " ") + " " + __doc__.split("\n\n")[3].replace("\n", " "),
               label="simulated (ngspice 45.2); a model of the input stage, not a measurement",
               design=cc_scratch.public_path(json.loads((root / "setup.json").read_text())["design"]),
               values_from_design=dict(parts, u45=P["U45"].value, d45=P["D45"].value, d55=P["D55"].value,
                                       u45_pins=dict(P["U45"].pins), d55_pins=dict(P["D55"].pins)),
               thresholds=dict(u53_vt_minus_V=VT_MINUS, u53_vt_plus_V=VT_PLUS, u50_vil_vih_V=(VIL, VIH), ctr=CTR),
               calculated=dict(
                   led_current_at_24V_mA={k: round((24 - vf - 1.2) / 4.7, 2) for k, vf in (("3.1 V LED", 3.1), ("2.0 V LED", 2.0))},
                   collector_current_to_hold_btn_rc_under_vt_minus_mA=[round((3.3 - x) / 10, 3) for x in VT_MINUS],
                   r45_times_c80_ms=4.7, r63_times_c64_ms=1.0), cases={})
    for led_name, led in LEDS.items():
        out["cases"][led_name] = dict(a_press_and_release=case_a(work, parts, led_name, led),
                                      b_field_24V_returns_button_stuck=case_b(work, parts, led_name, led),
                                      c_slow_sweep=case_c(work, parts, led_name, led),
                                      d_field_24V_dips_button_stuck=case_d(work, parts, led_name, led))
        (HERE / "out" / f"reset_input_{name}.json").write_text(json.dumps(out, indent=1) + "\n")
        print(led_name, "done", round(time.time() - t0, 1), "s", flush=True)
    out["run_time_s"] = round(time.time() - t0, 1)
    (HERE / "out" / f"reset_input_{name}.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "item6")
