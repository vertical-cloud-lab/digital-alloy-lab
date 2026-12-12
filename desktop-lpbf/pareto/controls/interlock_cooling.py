"""The cooling run's K5 in the bought chain (issue #392): write out/interlock-cooling.json and .txt.

The cooling run (PR #417, fast-track/cooling/README.md section 2.5) puts a force-guided relay, which it also calls K5,
in series in the safety relay's two input channels: its coil is held by the flow switches, the tank's level switch,
the temperature alarms and the leak detector, and its two NO contacts sit in the two channels beside FT-1's switches.
(It is a different relay from the control README's K5, which a one-loop laser needs.) Here it is one more two-contact
device in the series chain, "cooling_k5", checked as interlock_run.py checks the glovebox: every transition with the
YLR's two loops, and every single fault, for the four relays that pass the bought chain: the picks' LG5925, the
G9SE-201 as drawn, the PNOZ s4 and the SC10-2roe. Its NC contact to the Pi's
WATER_OK input isn't a safety input, so it isn't modeled.

    python3 interlock_cooling.py
"""
from __future__ import annotations

import json
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
CONTROL = HERE.parents[1] / "fast-track" / "control"
sys.path.insert(0, str(CONTROL))

from ftctl import interlock_bought as ib  # noqa: E402
from ftctl.interlock import DEVICES, LID_CYCLE  # noqa: E402

COOLING_DEVICES = DEVICES + ["cooling_k5"]


def check(relay: str) -> dict:
    t0 = time.time()
    r = ib.reachability(relay, "2 loops", devices=COOLING_DEVICES)
    sf = ib.single_faults(relay, "2 loops", devices=COOLING_DEVICES, cycles={"lid_cycle": LID_CYCLE})
    r["single_faults"] = len(sf)
    r["single_fault_unsafe"] = sum(1 for x in sf if x["unsafe_demands"])
    r["single_fault_undetected_alone"] = [x["fault"] for x in sf if not x["detected_when_operated_alone"]]
    r["k5_faults_masked_by_a_lid_opening"] = [x["fault"] for x in sf if ":cooling_k5:" in x["fault"]
                                              and not x["detected_by_lid_cycle"]]
    # how many of the demands (every non-empty set of devices opened together) leave each K5 fault undetected:
    # all but one means only K5 opening by itself (a cooling trip with the lid closed) finds it
    r["k5_faults"] = [dict(fault=x["fault"], demands=x["demands"], masked_by_n=x["masked_by_n"],
                           detected_when_operated_alone=x["detected_when_operated_alone"])
                      for x in sf if ":cooling_k5:" in x["fault"]]
    r["passes"] = (r["emission_with_a_contact_open"] == 0 and r["outputs_closed_without_reset"] == 0 and
                   r["single_fault_unsafe"] == 0 and not r["single_fault_undetected_alone"])
    r["relay"] = relay
    print(f"{relay}: {time.time() - t0:.1f} s", file=sys.stderr)      # not written, so the outputs are reproducible
    return r


def main() -> None:
    res = [check(relay) for relay in ("LG5925", "G9SE-201", "PNOZ s4", "SC10-2roe")]
    out = HERE / "out"
    (out / "interlock-cooling.json").write_text(json.dumps(dict(
        model="ftctl/interlock_bought.py", devices=COOLING_DEVICES, laser="2 loops", results=res), indent=1) + "\n")
    lines = ["The cooling run's K5 in the series chain: " + ", ".join(COOLING_DEVICES) + " (2 loops)"]
    for r in res:
        lines.append(f"  {r['relay']}: {r['states']} states, {r['transitions']:,} transitions; emission with a contact "
                     f"open {r['emission_with_a_contact_open']}, outputs closed without reset "
                     f"{r['outputs_closed_without_reset']}; single faults {r['single_faults']}, unsafe "
                     f"{r['single_fault_unsafe']}, undetected when operated alone "
                     f"{len(r['single_fault_undetected_alone'])}; K5 faults masked by a lid opening "
                     f"{len(r['k5_faults_masked_by_a_lid_opening'])} (each masked by "
                     f"{r['k5_faults'][0]['masked_by_n']} of {r['k5_faults'][0]['demands']} demands: only K5 opening "
                     f"by itself finds it) -> {'PASS' if r['passes'] else 'FAIL'}")
    (out / "interlock-cooling.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
