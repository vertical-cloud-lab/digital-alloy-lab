"""The laser safety chain built from bought parts, for each safety relay and each kind of laser interlock (issue #392).

Same contact-level model and exhaustive check as ftctl.interlock (7 devices x 2 channels = 14 contacts; every
combination of contacts, RESET, START, EMON and LASERON at every step), with the parts as variants:

Relays (manual reset; the model only needs how each treats a mismatch between its two input channels):
- "G9SE-201" (Omron, as drawn): a mismatch between the inputs latches until both are off (instruction sheet 4022078).
- "LG5925" (Dold LG5925-48-61-24, the safety run's cheaper pick; S2 set to manual start): the same latch, from Dold's
  operating instructions: after a one-channel switch-off, K1 or K2 stays off until the other channel is switched off
  too ("Troubleshooting"); manual start with line-fault detection on the On-button.
- "SC10-2roe" (Banner, one two-channel input): the same latch, from Banner's instruction manual 174868 Rev. P: with
  both channels in Run, one channel going to Stop and back is a concurrency fault (fault code 2.1, "Cycle Input"),
  and an input lockout clears only once the fault is repaired and the input cycled off and on (section 12.5). So a
  stuck channel keeps the outputs off until it is repaired. Its "Simultaneous" setting also lets the channels reach
  Run up to 3 s apart, which a model without time can't show; latching on every mismatch is stricter than that, and
  only on closing.
- "PNOZ s4" (Pilz 750104, set to two-channel operation with detection of shorts across contacts): the same latch,
  from Pilz's operating manual 21396-EN-23, p. 20: "Power-up blocked due to short-term interruption at S12; channels
  in the input circuit not opened simultaneously", cleared by opening both channels and closing them again.
- "LG5924" (Dold LG5924-02-61-24): a one-channel E-stop module (AutomationDirect's LG5924 sheet, "Single channel
  operation", 2 NO outputs). Its two-channel E-stop wiring breaks A1(+) and S21(-) with no cross-monitoring between
  the two, and Dold rates it PL e / Cat. 4 only for an E-stop button in the same cabinet (IEC 60947-5-5). So it has
  no mismatch latch, like the counter-example below, and a stuck contact goes undetected.
- "no cross-monitoring": a counter-example (a relay wired or configured without mismatch detection: any open input
  drops the outputs, and they re-arm as soon as both inputs close again).

Lasers:
- "2 loops" (IPG YLR, the YLR-300-AC assumed the same): the laser's own channel mismatch latches until both open,
  and it needs START after the loops close (IPG YLR guide, "Interlock Description").
- "1 loop + K5": a laser with one interlock loop (JPT/Raycus type) on safety output 1; output 2 drives a contactor
  K5 in the laser's 48 V supply, with K5's mirror contact in the relay's reset (feedback) loop, so a welded K5 blocks
  re-arming.
- "1 loop": a counter-example, output 2 not used.
- "2 loops + 2K", "1 loop + 2K": the laser's loops as above, plus two contactors K5 and K6 in series in the laser's
  supply, both on the relay's third safety output, with their mirror contacts in series in its feedback loop, so
  either one welded blocks re-arming. This output stage doesn't rely on the laser's loops (pareto/controls
  pl_estimate.py), so it is checked only with relays that have a third safety output ("outputs" in RELAYS).

Emission = laser supply active AND K5 closed (if any) AND K6 closed (if any) AND EMON AND LASERON.

Own inputs (step_inputs, reachability_inputs, single_faults_inputs): a configurable controller (the SC10-2roe) with
one two-channel input per group of devices, each input with its own mismatch latch. This is the fix ISO/TR 24119
points to for series fault masking; the glovebox's cover and caps, or FT-1's beam tube, on their own inputs.
"""
from __future__ import annotations

import itertools
from dataclasses import dataclass
from typing import Dict, List, Tuple

from .interlock import CONTACTS, DEVICES, LID_CYCLE, N_C

RELAYS = {
    "G9SE-201": dict(latch=True, part="Omron G9SE-201", source="Omron instruction sheet 4022078 (as interlock.py)",
                     outputs=2),
    "PNOZ s4": dict(latch=True, part="Pilz PNOZ s4 (750104), two-channel with detection of shorts across contacts",
                    source="Pilz operating manual 21396-EN-23, p. 20: power-up blocked after a short interruption of "
                           "one channel until both channels are opened together and closed again", outputs=3),
    "LG5924": dict(latch=False, part="Dold LG5924-02-61-24 (a one-channel E-stop module)",
                   source="AutomationDirect's LG5924 sheet: single channel operation; the two-channel E-stop wiring "
                          "has no cross-monitoring, and PL e / Cat. 4 holds only for an E-stop in the same cabinet",
                   outputs=2),
    "LG5925": dict(latch=True, part="Dold LG5925-48-61-24 (S2: manual start)",
                   source="Dold LG 5925 operating instructions, Troubleshooting: a 1-channel switch-off keeps the "
                          "other relay off until that channel is switched off too", outputs=3),
    "SC10-2roe": dict(latch=True, part="Banner SC10-2roe (two-channel input, manual reset)",
                      source="Banner instruction manual 174868 Rev. P: a channel going to Stop and back while the "
                             "other stays in Run is a concurrency fault (code 2.1), cleared only by cycling the "
                             "input off and on (section 12.5)", outputs=6),
    "no cross-monitoring": dict(latch=False, part="counter-example", source="-", outputs=3),
}
# The chamber run's glovebox (CH-12, claude/pareto-chamber-20261212): three more tongue switches in the same series
# chain, on the viewing window's steel cover and the two glove-port caps. 10 devices x 2 channels = 20 contacts.
GLOVEBOX_DEVICES = DEVICES + ["window_cover", "glove_cap_1", "glove_cap_2"]

LASERS = {
    "2 loops": dict(channels=2, k5=False, part="IPG YLR (YLR-300-AC assumed the same)"),
    "1 loop + K5": dict(channels=1, k5=True, part="one-loop laser, K5 on output 2 with feedback"),
    "1 loop": dict(channels=1, k5=False, part="counter-example: one-loop laser, output 2 unused"),
    "2 loops + 2K": dict(channels=2, k5=False, kk=True,
                         part="IPG YLR's two loops, plus contactors K5 and K6 in its supply on output 3"),
    "1 loop + 2K": dict(channels=1, k5=False, kk=True,
                        part="one-loop laser, plus contactors K5 and K6 in its supply on output 3"),
}


def applies(relay: str, laser: str) -> bool:
    """A two-contactor stage needs a third safety output (G9SE-201: two, both on the laser's loops)."""
    return not LASERS[laser].get("kk") or (RELAYS[relay].get("outputs") or 0) >= 3


@dataclass
class St:
    g: bool = False            # relay outputs closed
    lock: bool = False         # relay mismatch latched
    ps: bool = False           # laser supply active
    llock: bool = False        # laser's channel mismatch latched (2 loops)
    k5: bool = False           # contactor K5 closed
    k6: bool = False           # contactor K6 closed (two-contactor stage)

    def key(self):
        return (self.g, self.lock, self.ps, self.llock, self.k5, self.k6)


def step(st: St, contacts: Dict[Tuple[str, int], bool], reset: bool, start: bool, emon: bool, laseron: bool,
         relay: dict, laser: dict, welded=(False, False), k5_welded: bool = False,
         k6_welded: bool = False) -> Tuple[St, bool]:
    kk = laser.get("kk", False)
    c1 = all(v for (d, ch), v in contacts.items() if ch == 1)
    c2 = all(v for (d, ch), v in contacts.items() if ch == 2)
    g, lock = st.g, st.lock
    if c1 != c2:
        g, lock = False, relay["latch"]
    elif not c1:
        g, lock = False, False
    elif reset and not lock:
        if kk:
            feedback_ok = not st.k5 and not st.k6                # both mirror contacts: both open to re-arm
        else:
            feedback_ok = (not st.k5) if laser["k5"] else True   # K5's mirror contact: K5 must be open to re-arm
        if feedback_ok:
            g = True
    o1, o2 = g or welded[0], g or welded[1]
    o3 = g or (welded[2] if len(welded) > 2 else False)
    ps, llock = st.ps, st.llock
    if laser["channels"] == 2:
        if o1 != o2:
            ps, llock = False, True
        elif not o1:
            ps, llock = False, False
        elif start and not llock:
            ps = True
    else:
        if not o1:
            ps = False
        elif start:
            ps = True
        llock = False
    if kk:
        k5, k6 = o3 or k5_welded, o3 or k6_welded
        gate_ok = k5 and k6
    else:
        k5 = (o2 or k5_welded) if laser["k5"] else False
        k6 = False
        gate_ok = k5 if laser["k5"] else True
    new = St(g, lock, ps, llock, k5, k6)
    return new, bool(ps and gate_ok and emon and laseron)


def reachability(relay: str, laser: str, devices=None) -> dict:
    R, L = RELAYS[relay], LASERS[laser]
    contacts_list = [(d, ch) for d in (devices or DEVICES) for ch in (1, 2)]
    n_c = len(contacts_list)
    seen = {St().key()}
    frontier = [St()]
    transitions = violations = out_without_reset = 0
    emitted = False
    while frontier:
        nxt = []
        for st in frontier:
            for bits in range(1 << n_c):
                contacts = {c: bool(bits >> i & 1) for i, c in enumerate(contacts_list)}
                all_closed = bits == (1 << n_c) - 1
                for reset, start, emon, laseron in itertools.product((False, True), repeat=4):
                    new, em = step(st, contacts, reset, start, emon, laseron, R, L)
                    transitions += 1
                    if em:
                        emitted = True
                        if not all_closed:
                            violations += 1
                    if new.g and not st.g and not reset:
                        out_without_reset += 1
                    if new.key() not in seen:
                        seen.add(new.key())
                        nxt.append(new)
        frontier = nxt
    return dict(relay=relay, laser=laser, devices=len(contacts_list) // 2, states=len(seen), transitions=transitions,
                emission_reachable=emitted, emission_with_a_contact_open=violations,
                outputs_closed_without_reset=out_without_reset)


def _armed(R, L, contacts_list, welded, k5w, k6w=False):
    allc = {c: True for c in contacts_list}
    st = St()
    st, _ = step(st, allc, True, False, False, False, R, L, welded, k5w, k6w)
    st, _ = step(st, allc, False, True, True, True, R, L, welded, k5w, k6w)
    return st


def single_faults(relay: str, laser: str, devices=None, cycles=None) -> List[dict]:
    """Each contact stuck closed, each relay output welded, K5 welded: does every demand stop the beam, and is the
    fault found when the device is operated alone (otherwise it can accumulate)? `cycles` names groups of devices
    that open together in normal use (default: the model's two lid switches); each gets a detected_by_<name> field."""
    R, L = RELAYS[relay], LASERS[laser]
    devices = devices or DEVICES
    contacts_list = [(d, ch) for d in devices for ch in (1, 2)]
    faults = [("stuck_closed", c) for c in contacts_list] + [("welded", 0), ("welded", 1)]
    if L["k5"]:
        faults.append(("k5_welded", None))
    if L.get("kk"):
        faults += [("welded", 2), ("k5_welded", None), ("k6_welded", None)]
    subsets = [x for r in range(1, len(devices) + 1) for x in itertools.combinations(devices, r)]
    lid_cycle = tuple(d for d in LID_CYCLE if d in devices)
    cyc = {name: tuple(d for d in devices if d in group) for name, group in (cycles or {}).items()}
    rows = []
    for kind, where in faults:
        welded = (where == 0, where == 1, where == 2) if kind == "welded" else (False, False, False)
        k5w, k6w = kind == "k5_welded", kind == "k6_welded"
        unsafe, masked = [], []
        for opened in subsets:
            st = _armed(R, L, contacts_list, welded, k5w, k6w)
            contacts = {c: (c[0] not in opened) for c in contacts_list}
            if kind == "stuck_closed":
                contacts[where] = True
            st, em = step(st, contacts, False, False, True, True, R, L, welded, k5w, k6w)
            if em:
                unsafe.append(opened)
            allc = {c: True for c in contacts_list}
            st, _ = step(st, allc, False, False, True, True, R, L, welded, k5w, k6w)    # close everything
            st, _ = step(st, allc, True, False, True, True, R, L, welded, k5w, k6w)     # RESET
            st, em2 = step(st, allc, False, True, True, True, R, L, welded, k5w, k6w)   # START
            if em2:
                masked.append(opened)
        if kind == "stuck_closed":
            name, alone = f"stuck_closed:{where[0]}:ch{where[1]}", (where[0],) in masked
        elif kind == "welded":
            name, alone = f"welded:relay output {where + 1}", bool(masked)
        else:
            name, alone = ("welded:K6" if k6w else "welded:K5"), bool(masked)
        row = dict(fault=name, unsafe_demands=len(unsafe), demands=len(subsets),
                   detected_when_operated_alone=not alone, detected_by_lid_cycle=lid_cycle not in masked,
                   masked_by_n=len(masked))
        for cname, group in cyc.items():
            row[f"detected_by_{cname}"] = group not in masked
        rows.append(row)
    return rows


def check_all() -> List[dict]:
    out = []
    for relay, laser in itertools.product(RELAYS, LASERS):
        if not applies(relay, laser):
            continue
        r = reachability(relay, laser)
        sf = single_faults(relay, laser)
        r["single_faults"] = len(sf)
        r["single_fault_unsafe"] = sum(1 for x in sf if x["unsafe_demands"])
        r["single_fault_undetected"] = [x["fault"] for x in sf if not x["detected_when_operated_alone"]]
        safe = (r["emission_with_a_contact_open"] == 0 and r["outputs_closed_without_reset"] == 0 and
                r["single_fault_unsafe"] == 0)
        r["passes"] = safe and not r["single_fault_undetected"]
        r["verdict"] = ("PASS" if r["passes"] else
                        "SAFE ON ANY SINGLE FAULT, but some faults go undetected (proof-test them)" if safe else "FAIL")
        out.append(r)
    return out


# ---- A configurable safety controller with one two-channel input per device group (SC10-2roe) ----------------------
# The fix that ISO/TR 24119 points to for series fault masking: each guard on its own two-channel input, so a stuck
# contact is caught when its own guard opens, whatever else opens with it. Each input has the relay's mismatch latch
# (for the SC10-2roe, Banner's manual 174868 Rev. P: fault code 2.1 and section 12.5, as in RELAYS); the outputs close
# on reset only when every input is closed and none is latched. The laser side is step()'s.

@dataclass
class StM:
    g: bool = False
    locks: Tuple[bool, ...] = ()
    ps: bool = False
    llock: bool = False
    k5: bool = False

    def key(self):
        return (self.g, self.locks, self.ps, self.llock, self.k5)


def step_inputs(st: StM, inputs: Tuple[Tuple[bool, bool], ...], reset: bool, start: bool, emon: bool, laseron: bool,
                relay: dict, laser: dict, welded=(False, False), k5_welded: bool = False) -> Tuple[StM, bool]:
    """One step with each input's two channels given (each the AND of its devices' contacts on that channel)."""
    if laser.get("kk"):
        raise NotImplementedError("the two-contactor stage is checked in the series model (step), not per input")
    locks = list(st.locks) if st.locks else [False] * len(inputs)
    g, any_open = st.g, False
    for i, (c1, c2) in enumerate(inputs):
        if c1 != c2:
            locks[i], any_open = relay["latch"], True
        elif not c1:
            locks[i], any_open = False, True
    if any_open:
        g = False
    elif reset and not any(locks):
        if (not st.k5) if laser["k5"] else True:
            g = True
    o1, o2 = g or welded[0], g or welded[1]
    ps, llock = st.ps, st.llock
    if laser["channels"] == 2:
        if o1 != o2:
            ps, llock = False, True
        elif not o1:
            ps, llock = False, False
        elif start and not llock:
            ps = True
    else:
        if not o1:
            ps = False
        elif start:
            ps = True
        llock = False
    k5 = (o2 or k5_welded) if laser["k5"] else False
    new = StM(g, tuple(locks), ps, llock, k5)
    return new, bool(ps and (k5 if laser["k5"] else True) and emon and laseron)


def _inputs_of(groups, contacts):
    return tuple((all(contacts[(d, 1)] for d in grp), all(contacts[(d, 2)] for d in grp)) for grp in groups)


def reachability_inputs(relay: str, laser: str, groups, contact_level: bool = False) -> dict:
    """Every reachable state, every input combination, every RESET/START/EMON/LASERON. The controller sees only each
    input's two channel ANDs, so enumerating the 4^n channel states is exact; contact_level=True enumerates every
    contact instead (2^(2 x devices)), as a cross-check on small groups."""
    R, L = RELAYS[relay], LASERS[laser]
    n = len(groups)
    if contact_level:
        contacts_list = [(d, ch) for grp in groups for d in grp for ch in (1, 2)]
        combos = []
        for bits in range(1 << len(contacts_list)):
            c = {k: bool(bits >> i & 1) for i, k in enumerate(contacts_list)}
            combos.append(_inputs_of(groups, c))
    else:
        combos = list(itertools.product(itertools.product((False, True), repeat=2), repeat=n))
    start_st = StM(locks=(False,) * n)
    seen = {start_st.key()}
    frontier = [start_st]
    transitions = violations = out_without_reset = 0
    emitted = False
    while frontier:
        nxt = []
        for st in frontier:
            for inp in combos:
                all_closed = all(a and b for a, b in inp)
                for reset, start, emon, laseron in itertools.product((False, True), repeat=4):
                    new, em = step_inputs(st, inp, reset, start, emon, laseron, R, L)
                    transitions += 1
                    if em:
                        emitted = True
                        if not all_closed:
                            violations += 1
                    if new.g and not st.g and not reset:
                        out_without_reset += 1
                    if new.key() not in seen:
                        seen.add(new.key())
                        nxt.append(new)
        frontier = nxt
    return dict(relay=relay, laser=laser, inputs=n, devices=sum(len(g) for g in groups), states=len(seen),
                transitions=transitions, contact_level=contact_level, emission_reachable=emitted,
                emission_with_a_contact_open=violations, outputs_closed_without_reset=out_without_reset)


def single_faults_inputs(relay: str, laser: str, groups, cycles=None) -> List[dict]:
    """single_faults() for a controller with one input per group: each contact stuck closed and each output welded,
    against every set of devices opened together; `cycles` as in single_faults()."""
    R, L = RELAYS[relay], LASERS[laser]
    devices = [d for grp in groups for d in grp]
    contacts_list = [(d, ch) for d in devices for ch in (1, 2)]
    faults = [("stuck_closed", c) for c in contacts_list] + [("welded", 0), ("welded", 1)]
    if L["k5"]:
        faults.append(("k5_welded", None))
    subsets = [x for r in range(1, len(devices) + 1) for x in itertools.combinations(devices, r)]
    cyc = {name: tuple(d for d in devices if d in group) for name, group in (cycles or {}).items()}
    allc = {c: True for c in contacts_list}
    rows = []
    for kind, where in faults:
        welded = (where == 0, where == 1) if kind == "welded" else (False, False)
        k5w = kind == "k5_welded"
        unsafe, masked = [], []
        for opened in subsets:
            st = StM(locks=(False,) * len(groups))
            st, _ = step_inputs(st, _inputs_of(groups, allc), True, False, False, False, R, L, welded, k5w)
            st, _ = step_inputs(st, _inputs_of(groups, allc), False, True, True, True, R, L, welded, k5w)
            contacts = {c: (c[0] not in opened) for c in contacts_list}
            if kind == "stuck_closed":
                contacts[where] = True
            st, em = step_inputs(st, _inputs_of(groups, contacts), False, False, True, True, R, L, welded, k5w)
            if em:
                unsafe.append(opened)
            st, _ = step_inputs(st, _inputs_of(groups, allc), False, False, True, True, R, L, welded, k5w)
            st, _ = step_inputs(st, _inputs_of(groups, allc), True, False, True, True, R, L, welded, k5w)
            st, em2 = step_inputs(st, _inputs_of(groups, allc), False, True, True, True, R, L, welded, k5w)
            if em2:
                masked.append(opened)
        if kind == "stuck_closed":
            name, alone = f"stuck_closed:{where[0]}:ch{where[1]}", (where[0],) in masked
        elif kind == "welded":
            name, alone = f"welded:relay output {where + 1}", bool(masked)
        else:
            name, alone = "welded:K5", bool(masked)
        row = dict(fault=name, unsafe_demands=len(unsafe), demands=len(subsets),
                   detected_when_operated_alone=not alone, masked_by_n=len(masked))
        for cname, group in cyc.items():
            row[f"detected_by_{cname}"] = group not in masked
        rows.append(row)
    return rows


def report(results: List[dict] = None) -> str:
    lines = ["Bought-parts laser safety chain: each safety relay with each laser interlock (contact-level model)", "",
             f"{'relay':20s} {'laser':12s} {'states':>6s} {'transitions':>12s} {'open+emit':>9s} {'no-reset':>8s} "
             f"{'unsafe':>6s}  undetected single faults -> verdict"]
    for r in (check_all() if results is None else results):
        und = ", ".join(r["single_fault_undetected"]) or "none"
        lines.append(f"{r['relay']:20s} {r['laser']:12s} {r['states']:>6d} {r['transitions']:>12,d} "
                     f"{r['emission_with_a_contact_open']:>9d} {r['outputs_closed_without_reset']:>8d} "
                     f"{r['single_fault_unsafe']:>3d}/{r['single_faults']:<2d}  {und} -> {r['verdict']}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(report())
