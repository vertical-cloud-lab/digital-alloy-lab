"""Run the bought-chain interlock check and write out/interlock-bought.json and .txt (issue #392).

The model is fast-track/control/ftctl/interlock_bought.py: every safety relay in its RELAYS with every laser interlock
type in its LASERS; 1,048,576 transitions per two-loop pairing, plus every single fault. options.py reads the JSON
for the CTL-SAFE-* rows. Takes a few minutes.

    python3 interlock_run.py
"""
from __future__ import annotations

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
CONTROL = HERE.parents[1] / "fast-track" / "control"
sys.path.insert(0, str(CONTROL))

from ftctl import interlock_bought as ib  # noqa: E402
from ftctl.interlock import CONTACTS, DEVICES, LID_CYCLE  # noqa: E402

CAPS = ("glove_cap_1", "glove_cap_2")


def glovebox(relay: str) -> dict:
    """The chamber run's glovebox (CH-12): the same chain with three more tongue switches (window cover, two glove-port
    caps), 20 contacts, every transition (2^20 contact states x 16 inputs per reachable state); and every single fault,
    with the lid's two switches and the two caps each opened together as their normal cycles."""
    r = ib.reachability(relay, "2 loops", devices=ib.GLOVEBOX_DEVICES)
    sf = ib.single_faults(relay, "2 loops", devices=ib.GLOVEBOX_DEVICES,
                          cycles={"lid_cycle": LID_CYCLE, "cap_cycle": CAPS})
    r["single_faults"] = len(sf)
    r["single_fault_unsafe"] = sum(1 for x in sf if x["unsafe_demands"])
    r["single_fault_undetected_alone"] = [x["fault"] for x in sf if not x["detected_when_operated_alone"]]
    r["masked_when_both_caps_open_together"] = [x["fault"] for x in sf if any(c in x["fault"] for c in CAPS)
                                                and not x["detected_by_cap_cycle"]]
    r["passes"] = (r["emission_with_a_contact_open"] == 0 and r["outputs_closed_without_reset"] == 0 and
                   r["single_fault_unsafe"] == 0 and not r["single_fault_undetected_alone"])
    return r


def main():
    results = ib.check_all()
    gb = [glovebox(relay) for relay in ("G9SE-201", "LG5925")]
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    (out / "interlock-bought.json").write_text(json.dumps(
        dict(model="ftctl/interlock_bought.py", devices=list(DEVICES), contacts=len(CONTACTS), results=results,
             glovebox_devices=list(ib.GLOVEBOX_DEVICES), glovebox=gb),
        indent=1))
    lines = [ib.report(results)]
    lines += ["", "Relays: " + "; ".join(f"{k}: {v['part']} ({v['source']})" for k, v in ib.RELAYS.items())]
    lines += ["", "The chamber run's glovebox (CH-12): " + ", ".join(ib.GLOVEBOX_DEVICES) + " (2 loops)"]
    for r in gb:
        lines.append(f"{r['relay']:20s} {r['devices']} devices {r['states']} states {r['transitions']:>12,d} transitions, "
                     f"open+emit {r['emission_with_a_contact_open']}, no-reset {r['outputs_closed_without_reset']}, "
                     f"unsafe single faults {r['single_fault_unsafe']}/{r['single_faults']}, undetected alone: "
                     f"{', '.join(r['single_fault_undetected_alone']) or 'none'} -> {'PASS' if r['passes'] else 'FAIL'}; "
                     f"masked when both caps come off together: {', '.join(r['masked_when_both_caps_open_together'])}")
    (out / "interlock-bought.txt").write_text("\n".join(lines) + "\n")
    for r in results:
        print(f"{r['relay']:20s} {r['laser']:12s} {r['transitions']:>10,d}  {r['verdict']}")
    print("\n".join(lines[-3:]))


if __name__ == "__main__":
    main()
