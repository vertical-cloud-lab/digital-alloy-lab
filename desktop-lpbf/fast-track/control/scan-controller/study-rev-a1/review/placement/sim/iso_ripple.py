#!/usr/bin/env python3
"""Ripple on the isolated rails when the +5V that feeds PS1 and PS2 carries the buck's ripple as routed (item 3).

`sim/spice/isosupply.py` simulates PS1 (B0505S) and PS2 (B0512S) with a switching push-pull model, fed from an ideal
+5V. Here the same module model (its subcircuit and its calibration, read from `sim/spice/out/isosupply.json`) is fed
the +5V that `../scripts/sim_buck.py` finds at each module's input pin: the mean plus a triangle wave at the buck's
switching frequency, with the peak-to-peak ripple of each case (20 MHz bandwidth, so without the edge spikes the model
can't size). The modules are unregulated, so input ripple goes through to their outputs. Loads are isosupply.py's
"heavy" ones: the head cable plugged and running, the laser side armed with the gate on.

Cases: no ripple (the module's own ripple only), ideal wire (+5V one node), as routed, and with C4 and C5 at L1.

The AMS1117 and 78L05 models in isosupply.py are ideal (their output is exact whenever they have headroom), so they
would show no ripple at all. Their data sheets give ripple rejection only at 120 Hz. The regulators' outputs are
therefore given as a bound: at most the module's ripple, and less by whatever the regulator rejects at 420 kHz.

    python3 iso_ripple.py          # out/iso_ripple.json (about a minute per case; ngspice runs in a temporary folder)
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import subprocess
import sys
import tempfile

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
SC = HERE.parents[3]                            # .../scan-controller
SPICE = SC / "sim" / "spice"
OUT = HERE.parent / "out"


def load_isosupply():
    """isosupply.py's PP and LDO subcircuits and MODULES table, imported without running it."""
    sys.path.insert(0, str(SPICE))              # it imports `common`
    spec = importlib.util.spec_from_file_location("isosupply", SPICE / "isosupply.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def buck_inputs():
    """Mean and 20 MHz p-p ripple at PS1.2 and PS2.2, and the switching frequency, for each case of sim_buck.py."""
    d = json.load(open(OUT / "buck_round2.json"))
    cases = {"ideal wire": "ideal: +5V as one node", "as routed": "as routed", "C4, C5 at L1": "C4, C5 at L1's pad"}
    res = {}
    for tag, key in cases.items():
        c = d["cases"][key]
        res[tag] = dict(f_Hz=c["switching"]["f_kHz"] * 1e3,
                        PS1=(c["PS1.2"]["mean"], c["PS1.2"]["pp_20MHz_mV"] * 1e-3),
                        PS2=(c["PS2.2"]["mean"], c["PS2.2"]["pp_20MHz_mV"] * 1e-3))
    r = res["as routed"]
    res["no ripple"] = dict(f_Hz=r["f_Hz"], PS1=(r["PS1"][0], 0.0), PS2=(r["PS2"][0], 0.0))
    return d["board"], res


def deck(iso, mod, n, rs, vmean, app, f, tstop=5e-3):
    """isosupply.sys_deck's circuit at the 'heavy' loads, its input a ramp to vmean plus a triangle of app p-p at f."""
    vnom, ifl, reg, inl = iso.MODULES[mod]
    per = 1.0 / f
    half = per / 2 - 1e-9
    lines = [f"* {mod} fed from the buck's +5V (iso_ripple.py)", iso.PP, iso.LDO,
             f"Vdc vdc 0 PWL(0 0 3m {vmean:.6f})",
             f"Vrip vin vdc PULSE({-app / 2:.6e} {app / 2:.6e} 3m {half:.6e} {half:.6e} 1n {per:.6e})",
             "Rvin vin vi 10m", "Cin vi 0 4.7u",
             f"X1 vi vo 0 0 pp n={n:.5f} rs={rs:.5f} inl={inl}"]
    if mod == "B0505S":
        lines += ["Co vo 0 10u", "Rbleed vo 0 1k",
                  "XU30 vo vreg 0 ldo vset=3.3 vdo=1.0 rdo=0.5 iq=5m", "C33 vreg 0 22u", "Ih vreg 0 0.095"]
    else:
        lines += ["Co vo 0 2.2u",
                  "XU22 vo vreg 0 ldo vset=5.0 vdo=1.7 rdo=1.0 iq=4m", "C5l vreg 0 1u",
                  "I5l vreg 0 0.03325", "I12 vo 0 0.0123"]
    lines += [".options method=gear reltol=1e-4", ".control", f"tran 10n {tstop:.6e} 0 50n uic",
              "wrdata out.txt v(vi) v(vo) v(vreg)", "quit", ".endc", ".end"]
    return "\n".join(lines)


def run(text):
    with tempfile.TemporaryDirectory() as tmp:
        p = pathlib.Path(tmp)
        (p / "deck.cir").write_text(text)
        r = subprocess.run(["ngspice", "-b", "deck.cir"], cwd=tmp, capture_output=True, text=True, timeout=900)
        if not (p / "out.txt").exists():
            raise RuntimeError(r.stdout[-2000:] + r.stderr[-2000:])
        a = np.loadtxt(p / "out.txt")
    # wrdata writes (time, value) pairs per vector
    return dict(t=a[:, 0], vi=a[:, 1], vo=a[:, 3], vreg=a[:, 5])


def tone(t, v, f, t0, t1):
    """Peak-to-peak of the component at f, over a whole number of its periods inside [t0, t1] (uniform resampling)."""
    nper = int((t1 - t0) * f)
    t1 = t0 + nper / f
    tt = np.linspace(t0, t1, nper * 200, endpoint=False)
    vv = np.interp(tt, t, v)
    w = 2 * np.pi * f * tt
    a = 2 * np.mean(vv * np.cos(w))
    b = 2 * np.mean(vv * np.sin(w))
    return 2 * float(np.hypot(a, b))


def main():
    iso = load_isosupply()
    cal = json.load(open(SPICE / "out" / "isosupply.json"))["results"]["calibration"]
    board, cases = buck_inputs()
    t0, t1 = 4.4e-3, 4.95e-3
    res = dict(label="simulated: isosupply.py's module model fed the +5V that sim_buck.py finds at each module's pin "
                     "(mean + triangle at the buck's frequency, 20 MHz p-p); loads: isosupply.py's heavy case",
               board=board, window_ms=[t0 * 1e3, t1 * 1e3], modules={})
    names = {"B0505S": ("PS1", "+5V_H", "+3V3_H (U30 AMS1117)"), "B0512S": ("PS2", "+12V_L", "+5V_L (U22 78L05)")}
    for mod, (ps, rail, reg) in names.items():
        n, rs = cal[mod]["n"], cal[mod]["rs_ohm"]
        rows = {}
        for tag in ("no ripple", "ideal wire", "as routed", "C4, C5 at L1"):
            c = cases[tag]
            vmean, app = c[ps]
            f = c["f_Hz"]
            d = run(deck(iso, mod, n, rs, vmean, app, f))
            m = (d["t"] >= t0) & (d["t"] <= t1)
            rows[tag] = dict(input_mean_V=round(vmean, 4), input_pp_mV=round(app * 1e3, 2), f_kHz=round(f / 1e3, 1),
                             input_pp_at_pin_mV=round(float(np.ptp(d["vi"][m])) * 1e3, 2),
                             rail_mean_V=round(float(np.mean(d["vo"][m])), 4),
                             rail_pp_mV=round(float(np.ptp(d["vo"][m])) * 1e3, 2),
                             rail_at_buck_f_pp_mV=round(tone(d["t"], d["vo"], f, t0, t1) * 1e3, 2),
                             regulator_out_mean_V=round(float(np.mean(d["vreg"][m])), 4))
            print(mod, tag, rows[tag], flush=True)
        res["modules"][mod] = dict(module=ps, rail=rail, regulator=reg, cases=rows,
                                   regulator_note="ideal regulator model: shows no ripple. Bound: at most the rail's "
                                                  "ripple at the buck's frequency, less by the regulator's rejection "
                                                  "there (not in its data sheet)")
    OUT.mkdir(exist_ok=True)
    json.dump(res, open(OUT / "iso_ripple.json", "w"), indent=1)
    print("wrote", OUT / "iso_ripple.json")


if __name__ == "__main__":
    main()
