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
    with the model's two lid switches (lid_a, lid_b) and the two caps each opened together as their normal cycles."""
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


def _faults_in(rows, devices, cycle):
    """The faults in `devices` that a demand opening exactly `cycle` leaves undetected."""
    return [x["fault"] for x in rows if any(f":{d}:" in x["fault"] for d in devices) and not x[f"detected_by_{cycle}"]]


def own_inputs() -> dict:
    """The fixes for series fault masking, checked: a configurable controller (SC10-2roe) with its own two-channel
    input per group. (a) The glovebox with the window cover and each cap on its own input, the rest of the chain on a
    fourth. (b) FT-1 with the beam tube on its own input, opened together with the lid in service; the same demand on
    the series chain for comparison."""
    gb_groups = [list(DEVICES), ["window_cover"], ["glove_cap_1"], ["glove_cap_2"]]
    cycles = {"cap_cycle": CAPS, "cover_and_caps": ("window_cover",) + CAPS, "lid_cycle": LID_CYCLE}
    r = ib.reachability_inputs("SC10-2roe", "2 loops", gb_groups)
    sf = ib.single_faults_inputs("SC10-2roe", "2 loops", gb_groups, cycles=cycles)
    r.update(groups=gb_groups, single_faults=len(sf), single_fault_unsafe=sum(1 for x in sf if x["unsafe_demands"]),
             single_fault_undetected_alone=[x["fault"] for x in sf if not x["detected_when_operated_alone"]],
             masked_when_both_caps_open_together=_faults_in(sf, CAPS, "cap_cycle"),
             masked_when_cover_and_caps_open_together=_faults_in(sf, ("window_cover",) + CAPS, "cover_and_caps"))
    r["passes"] = (r["emission_with_a_contact_open"] == 0 and r["outputs_closed_without_reset"] == 0 and
                   r["single_fault_unsafe"] == 0 and not r["single_fault_undetected_alone"] and
                   not r["masked_when_both_caps_open_together"] and not r["masked_when_cover_and_caps_open_together"])
    small = [["estop", "lid_a"], ["glove_cap_1"], ["glove_cap_2"]]
    a = ib.reachability_inputs("SC10-2roe", "2 loops", small)
    b = ib.reachability_inputs("SC10-2roe", "2 loops", small, contact_level=True)
    r["cross_check_contact_level"] = dict(groups=small, by_inputs=a, by_contacts=b,
                                          same=(a["states"], a["emission_with_a_contact_open"],
                                                a["outputs_closed_without_reset"]) ==
                                               (b["states"], b["emission_with_a_contact_open"],
                                                b["outputs_closed_without_reset"]))
    service = ("lid_a", "beam_tube")
    bt_groups = [[d for d in DEVICES if d != "beam_tube"], ["beam_tube"]]
    own = ib.single_faults_inputs("SC10-2roe", "2 loops", bt_groups, cycles={"service": service})
    series = ib.single_faults("G9SE-201", "2 loops", cycles={"service": service})
    bt = dict(service_demand=list(service), groups=bt_groups,
              own_input_unsafe=sum(1 for x in own if x["unsafe_demands"]),
              own_input_masked=_faults_in(own, ("beam_tube",), "service"),
              series_masked=_faults_in(series, ("beam_tube",), "service"))
    return dict(glovebox=r, beam_tube=bt)


def main():
    results = ib.check_all()
    gb = [glovebox(relay) for relay in ("G9SE-201", "LG5925")]
    oi = own_inputs()
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    (out / "interlock-bought.json").write_text(json.dumps(
        dict(model="ftctl/interlock_bought.py", devices=list(DEVICES), contacts=len(CONTACTS), results=results,
             glovebox_devices=list(ib.GLOVEBOX_DEVICES), glovebox=gb, own_inputs=oi),
        indent=1))
    lines = [ib.report(results)]
    lines += ["", "Relays: " + "; ".join(f"{k}: {v['part']} ({v['source']})" for k, v in ib.RELAYS.items())]
    lines += ["", "Two contactors K5 and K6 in the laser's supply (the 2K rows; pl_estimate.py's output stage) need a "
                  "third safety output, so they are checked only with: " +
              ", ".join(k for k in ib.RELAYS if ib.applies(k, "2 loops + 2K")) + " (the G9SE-201's two outputs both "
              "drive the laser's loops; the LG5924's output count wasn't read)"]
    lines += ["", "The chamber run's glovebox (CH-12): " + ", ".join(ib.GLOVEBOX_DEVICES) + " (2 loops)"]
    for r in gb:
        lines.append(f"{r['relay']:20s} {r['devices']} devices {r['states']} states {r['transitions']:>12,d} transitions, "
                     f"open+emit {r['emission_with_a_contact_open']}, no-reset {r['outputs_closed_without_reset']}, "
                     f"unsafe single faults {r['single_fault_unsafe']}/{r['single_faults']}, undetected alone: "
                     f"{', '.join(r['single_fault_undetected_alone']) or 'none'} -> {'PASS' if r['passes'] else 'FAIL'}; "
                     f"masked when both caps come off together: {', '.join(r['masked_when_both_caps_open_together'])}")
    g, bt = oi["glovebox"], oi["beam_tube"]
    lines += ["", "Own inputs (SC10-2roe, one two-channel input per group; the fix for series fault masking):",
              f"glovebox, inputs {' | '.join(', '.join(x) for x in g['groups'])}: {g['states']} states, "
              f"{g['transitions']:,} transitions over every input channel state (exact: the controller sees only each "
              f"input's channel ANDs; contact-level cross-check on {g['cross_check_contact_level']['groups']}: "
              f"{'same' if g['cross_check_contact_level']['same'] else 'DIFFERENT'}), open+emit "
              f"{g['emission_with_a_contact_open']}, no-reset {g['outputs_closed_without_reset']}, unsafe single faults "
              f"{g['single_fault_unsafe']}/{g['single_faults']}, undetected alone: "
              f"{', '.join(g['single_fault_undetected_alone']) or 'none'}; masked when both caps come off together: "
              f"{', '.join(g['masked_when_both_caps_open_together']) or 'none'}; masked when the cover and both caps "
              f"come off together: {', '.join(g['masked_when_cover_and_caps_open_together']) or 'none'} -> "
              f"{'PASS' if g['passes'] else 'FAIL'}",
              f"FT-1, beam tube opened with the lid in service ({', '.join(bt['service_demand'])}): in series (G9SE-201) "
              f"its faults masked: {', '.join(bt['series_masked']) or 'none'}; on its own input (SC10-2roe): "
              f"{', '.join(bt['own_input_masked']) or 'none'} (unsafe single faults {bt['own_input_unsafe']})"]
    (out / "interlock-bought.txt").write_text("\n".join(lines) + "\n")
    for r in results:
        print(f"{r['relay']:20s} {r['laser']:12s} {r['transitions']:>10,d}  {r['verdict']}")
    print("\n".join(lines[-6:]))


if __name__ == "__main__":
    main()
