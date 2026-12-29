"""The exhaust's percent O2 transmitter (G6, a Macurco OX-6) in its trouble condition, on the joined rig (rig.py).

The maker's manual: in a trouble condition "the 4-20 mA current loop will go to 24 mA", and its error codes include
"t01 Sensor missing" and "t100 Under range". The manual tests the unit only between 17 % and 20.9 % oxygen and does
not say what it does near zero, where FT-1's exhaust sits for a whole build (README C-37). hw/pinode.py caps a
current above 20.5 mA and scales it, so 24 mA reads as 25.78 % (pinode_check.py). Two runs:

  purge   the transmitter reads 25.78 % from the start
  vent    it reads normally until the vent starts, then 25.78 %

    python pct_trouble.py [--control <control folder>] [--tag pr556]

Writes out/pct-trouble-<tag>.json.
"""
import argparse
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import faults  # noqa: E402
import rig  # noqa: E402

PR556 = "/tmp/wt/pr556/desktop-lpbf/fast-track/control"
TROUBLE_PCT = 25.78


def run(control, name):
    rig.use_control(control)
    prog = rig.load_program(faults.PROGRAM)
    r = rig.Rig(prog, f"/tmp/rigout/pct-trouble/{name}")
    r.inj = None
    if name == "purge":
        r.pct_frozen = TROUBLE_PCT
    else:
        def f(r):
            faults.mark(r, "the exhaust transmitter goes to its trouble signal as the vent starts")
            r.pct_frozen = TROUBLE_PCT
            r.o2_true_at_trouble = r.w.o2
        r.when(faults.in_state("VENT", 1.0), f)
    s = r.run(faults.passing_layers(control, 6))
    f = s.get("fault") or {}
    ev = [(round(e["t"], 1), e["kind"], e.get("code"), str(e.get("text", ""))[:150]) for e in r.log.events
          if e["kind"] in ("fault", "warning", "state", "error")]
    row = dict(case=name, result=s.get("result"), fault=f.get("code"), message=f.get("message"),
               layers_done=s.get("layers_done"), states=s.get("states"), t_end_s=round(r.clock.now(), 1),
               argon_used_L=round(r.w.argon_used_L, 1), o2_true_ppm_at_end=round(r.w.o2, 1),
               trace_reading_ppm_at_end=round(r.w.o2_reading, 1),
               outputs_on=sorted(k for k, v in r.m.io.out.items() if v), events=ev[-12:])
    if r.inj:
        row["t_trouble_s"] = round(r.inj["t"], 1)
        row["o2_true_ppm_at_trouble"] = round(r.o2_true_at_trouble, 1)
        safe = [e for e in ev if e[2] == "SAFE_TO_OPEN"]
        row["safe_to_open_after_s"] = round(safe[0][0] - r.inj["t"], 1) if safe else None
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--control", default=PR556)
    ap.add_argument("--tag", default="pr556")
    a = ap.parse_args()
    rows = [run(a.control, n) for n in ("purge", "vent")]
    (HERE / "out" / f"pct-trouble-{a.tag}.json").write_text(json.dumps(rows, indent=1, default=str) + "\n")
    for r in rows:
        print({k: v for k, v in r.items() if k != "events"})
        for e in r["events"][-6:]:
            print("   ", e)


if __name__ == "__main__":
    main()
