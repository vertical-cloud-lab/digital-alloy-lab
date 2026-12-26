"""U54 pins 1-2 bridged (finding 7): how much light does the gate isolator's LED get from a chopped drive?

In the fault deck that bridge makes GATE_FINAL a pulse train of about 53 MHz and 21 % duty. The deck's isolator
model has no LED capacitance, so this asks the question by hand: a 0 / 3.2 V pulse train through R12 (150 ohm) into
a diode with the LED's forward voltage (1.38 V at 10 mA, Lite-On's typical) and input capacitance (34 pF for
Lite-On's 6N137-L, data sheet; 60 pF as a larger guess), with and without stored charge (transit time).
The average terminal current over a period is the current that makes light.

The diode parameters are assumed, not from a maker's model, and the real loop's frequency and duty are not known
(the deck's timer model is the limit there). Read the result as a sensitivity, not a verdict.

    python3 led_chop.py        -> out/led_chop.json (seconds)
"""
import itertools
import json
import os
import re
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def run(duty, f, cj, tt, vhi=3.2):
    per = 1 / f
    pw = max(duty * per - 1e-9, 1e-10)
    deck = f"""* chopped LED drive
V1 a 0 PULSE(0 {vhi} 0 1n 1n {pw:g} {per:g})
R12 a k 150
D1 k 0 led
.model led d is=2.6e-14 n=2 cjo={cj:g} tt={tt:g} rs=2
.tran 50p {400 * per:g} {300 * per:g} 50p
.control
run
meas tran iavg avg i(V1) from={300 * per:g} to={400 * per:g}
meas tran vpk max v(k) from={300 * per:g} to={400 * per:g}
.endc
.end
"""
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, "d.cir"), "w").write(deck)
        out = subprocess.run(["ngspice", "-b", "d.cir"], capture_output=True, text=True, cwd=d).stdout
    i = float(re.search(r"iavg\s*=\s*([-\d.e+]+)", out).group(1))
    v = float(re.search(r"vpk\s*=\s*([-\d.e+]+)", out).group(1))
    return round(-i * 1e3, 3), round(v, 2)


def main():
    steady = run(0.999, 1e6, 34e-12, 5e-9)
    rows = []
    for duty, f in ((0.21, 53e6), (0.3, 53e6), (0.5, 53e6), (0.21, 25e6)):
        for cj, tt in itertools.product((34e-12, 60e-12), (0, 5e-9, 20e-9)):
            i, v = run(duty, f, cj, tt)
            rows.append(dict(duty=duty, f_MHz=f / 1e6, led_capacitance_pF=round(cj * 1e12), transit_time_ns=round(tt * 1e9),
                             led_average_mA=i, led_peak_V=v))
            print(rows[-1])
    out = dict(about="Hand model (review/gate/led_chop.py): average current in the gate isolator's LED for a chopped "
                     "0 / 3.2 V drive through 150 ohm. Diode parameters assumed. Thresholds for comparison (data "
                     "sheets): Everlight 6N137 2.5 mA typical, Lite-On 6N137-L 1.35 mA typical, both 5 mA maximum; "
                     "Lite-On's output is specified as off at 0.25 mA or less.",
               steady_drive_mA=steady[0], rows=rows)
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, "out", "led_chop.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
