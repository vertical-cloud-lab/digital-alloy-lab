"""The lid opened, or the E-stop pressed, while the program is not armed (rig.py). README finding C-38.

The procedures say of the E-stop: "It opens the laser's interlock loops and drops the heaters; ftctl then safe-stops
the stages" (PR 505, procedures/06a-operating-sop.md:236 and 07b-spill-response.md:20). The supervisor checks
SAFETY_OK only while it is armed (supervisor.py:313-316 on PR 556), and nothing reads LID_CLOSED. So each is tried in
three states: in a recoat during the build (armed), while both stages home at start-up (not armed), and 60 s into the
heat-up (not armed).

    python unarmed_stops.py [--control <control folder>] [--tag pr556] [--now-set]

Writes out/unarmed-stops-<tag>.json. The plant is ftctl's own simulator: there the E-stop also drops the heaters'
contactor (its third contact, as drawn), the lid switch does not, and neither removes the stages' supply. An open lid
lets no air in there, so the oxygen readings do not move as they would on the machine.
"""
import argparse
import json
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import faults  # noqa: E402
import rig  # noqa: E402

PR556 = "/tmp/wt/pr556/desktop-lpbf/fast-track/control"


def one(control, what, state, layers):
    rig.use_control(control)
    prog = rig.load_program(faults.PROGRAM)
    r = rig.Rig(prog, f"/tmp/rigout/unarmed/{what}-{state}")
    r.inj = None
    seen = {}

    def when(r):
        if r.sup is None or r.sup.sm.state.name != state:
            return False
        if state == "HEAT":
            return faults.in_state("HEAT", 60.0)(r)
        return getattr(r.w.axes["recoater"], "move", None) is not None      # the recoater is on its way

    def inject(r):
        faults.mark(r, f"{'the lid is opened' if what == 'lid' else 'the E-stop is pressed'} in {state}")
        seen.update(recoater=r.w.axes["recoater"].pos, piston=r.piston_mm(), plate=r.w.Tp, armed=bool(r.sup.armed),
                    heaters=sorted(k for k, z in r.w.zones.items() if z.running))
        if what == "lid":
            r.w.lid_closed = False
        else:
            r.w.estop_ok = False

    plate_max = [0.0]
    r.when(when, inject)
    r.when(lambda r: (plate_max.__setitem__(0, max(plate_max[0], r.w.Tp)) if r.inj else None) and False, lambda r: None,
           once=False)
    s = r.run(layers)
    f = s.get("fault") or {}
    t = r.inj["t"]
    return dict(case=f"{what} in {state}", armed_when_it_happened=seen["armed"], result=s.get("result"),
                fault=f.get("code"), message=str(f.get("message"))[:160],
                program_reacted_after_s=round(f["t"] - t, 2) if f.get("t") is not None else None,
                recoater_moved_after_mm=round(abs(r.w.axes["recoater"].pos - seen["recoater"]), 2),
                piston_moved_after_mm=round(abs(r.piston_mm() - seen["piston"]), 3),
                plate_C_when_it_happened=round(seen["plate"], 1), plate_C_max_after=round(plate_max[0], 1),
                heaters_on_when_it_happened=seen["heaters"],
                argon_used_after_L=None, states=s.get("states"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--control", default=PR556)
    ap.add_argument("--tag", default="pr556")
    ap.add_argument("--now-set", action="store_true")
    a = ap.parse_args()
    if a.now_set:
        os.environ["AUDIT_NOW_SET"] = "1"
    layers = faults.passing_layers(a.control, 6)
    rows = [one(a.control, what, state, layers) for what in ("lid", "estop") for state in ("SPREAD", "HOME", "HEAT")]
    for r in rows:
        r.pop("argon_used_after_L")
    (HERE / "out" / f"unarmed-stops-{a.tag}.json").write_text(json.dumps(rows, indent=1, default=str) + "\n")
    for r in rows:
        print(f"{r['case']:16s} armed {r['armed_when_it_happened']!s:5s} | {r['fault']!s:15s} after {r['program_reacted_after_s']} s | "
              f"recoater moved {r['recoater_moved_after_mm']} mm, piston {r['piston_moved_after_mm']} mm | "
              f"plate {r['plate_C_when_it_happened']} C then up to {r['plate_C_max_after']} C")


if __name__ == "__main__":
    main()
