"""Pico pins 10-11 bridged (XY_STATUS onto GATE_REQ) with the pad at its 12 mA limits: both sides of the corner.

pairs.py's run of this case puts the request at 1.51 V when it should be low, which is the deck's own input
threshold (1.5 V), so its on-time there is not reliable. This script moves the deck's thresholds off that level, to
the study's own 'hi' variant (inputs switch at 0.81 V) and 'lo' variant (1.99 V), with numerics.py's state check on.
The status line toggles from 50 ohm; the pad is 42 ohm low and 57 ohm high (the 12 mA data sheet limits).

Levels by hand: request low against status high 3.3 * 42 / 92 = 1.51 V; request high against status low
3.3 * 50 / 107 = 1.54 V. Neither is a valid logic level (0.8 V and 2.0 V).

    python3 pico_corner.py        -> out/pico_corner.json (about 1 min)
"""
import json
import os
import pathlib

os.environ.setdefault("GATE_CHECK", "1")          # read by scratch.load(): every run goes through the state check

import pairs                                       # noqa: E402  (loads round 3's deck through scratch.py)

HERE = pathlib.Path(__file__).resolve().parent
f = pairs.f
VARIANTS = {"inputs switch at 0.81 V (the study's 'hi' variant)": dict(vth=0.81, ift=1e-3, uvh=1.3, uvl=1.0),
            "inputs switch at 1.99 V (the study's 'lo' variant)": dict(vth=1.99, ift=5e-3, uvh=2.5, uvl=2.0)}
RSTAT, RLO, RHI = 50.0, 42.0, 57.0


def main():
    out = dict(about="Simulated (review/gate/pico_corner.py, round 3's deck, state check on): Pico pins 10-11 bridged, "
                     "status line toggling from 50 ohm, pad at its 12 mA limits (42 / 57 ohm), with the deck's input "
                     "thresholds moved off the level the request reaches. Hazards as in faults.py; times are "
                     "simulated microseconds on its scaled clock.",
               request_level_when_it_should_be_low_V=round(3.3 * RLO / (RLO + RSTAT), 2),
               request_level_when_it_should_be_high_V=round(3.3 * RSTAT / (RSTAT + RHI), 2))
    for name, kw in VARIANTS.items():
        f.RP_RLO, f.RP_RHI = RLO, RHI               # read by pico_lines when the deck is built
        pairs.STATE.update(extra=[], sub={"VSTAT nstat 0 3.3": "VSTAT nstat 0 PULSE(0 3.3 0 2n 2n 2u 4u)",
                                          "RSTAT nstat n_XY_STATUS 100": f"RSTAT nstat n_XY_STATUS {RSTAT:g}"})
        r = f.evaluate(f.run_deck(("short", "A1:10", "A1:11"), None, **kw))
        pairs.STATE.update(extra=[], sub={})
        out[name] = dict(hazards="".join(k for k in "abcde" if r[k] > 1.0), us={k: round(r[k], 1) for k in "abcde"},
                         requested_gate_delivered=round(r["on_fraction"], 3))
        print(name, out[name], flush=True)
    (HERE / "out" / "pico_corner.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
