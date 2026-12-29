#!/usr/bin/env python3
"""Rev A, round 2 and round 4 side by side, from the files in out/ (round 4 circuit checks, issue 551, PR 653).

    python3 cc_table.py [<name of the design under test, default round4>]

Reads out/gate_*.json, out/permit_*.json, out/supply_*.json and out/faults_*.json (written by cc_gate.py,
cc_supply.py, cc_faults.py and cc_e9.py), the ordered board's committed fault table (sim/spice/out/faults.json), the
gate review's check of it (review/gate/out/numerics_rev_a.json) and its supply runs (review/gate/out/supply.json).
Writes out/compare_<name>.json, out/table_<name>.csv and out/faults_compare_<name>.csv. Runs nothing. A file that
is missing gives "not run" rows.

Where each column comes from:
  rev A    circuit decks: run here from a scratch copy of kicad/design.py (out/*_revA.json).
           Fault list: the committed table with the gate review's three corrected verdicts (the "numerical fix"),
           plus this folder's own rerun of rev A's decks where out/faults_revA.json has them.
  round 2  rev A's circuit on round 2's board. The circuit decks have no board in them, so they are rev A's. The
           fault list is rev A's if round 2's board has the same bridge candidates (checked here from
           out/boards_<name>.json).
  round 4  run here from study-rev-a1/round4/design.py and its board.
"""
import csv
import hashlib
import json
import os
import pathlib
import sys
import time

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
SC = HERE.parents[2]
OUT = HERE / "out"
ORDER = ["dangerous", "indeterminate", "degraded", "latent", "no effect", "fail-safe", "not run"]
NAMED = ["short_U53-1_U53-2", "short_U11-1_U11-2", "short_U54-1_U54-2"]

# why a verdict differs between rev A and round 4, written after reading the runs (out/faults_compare.csv has the
# numbers). A differing fault with no entry here is printed as "reason not written". Written for round 4; a variant
# whose verdicts differ elsewhere gets "reason not written" until someone reads its runs.
REASONS = {
    "short_R13-1_R13-2": (
        "With R13 bridged, U11 drives U21's LED with no series resistor, and ARM sits at the LED's forward voltage. "
        "The deck's LED for the Lite-On part is fitted to its 1.70 V maximum at 10 mA (rev A's deck: 1.86 V at 10 mA, "
        "for Everlight's 1.8 V maximum), so ARM sits at 1.871 V where rev A's sat at 2.013 V (simulated, "
        "out/levels_*.json): 0.13 V under the 2.0 V line where rev A's was 0.013 V over it, and the study calls a "
        "logic net between 0.8 and 2.0 V indeterminate. Both reruns end without a hazard: no effect with every input "
        "threshold at 0.81 V, fail-safe at 1.99 V (U13 reads ARM as low and the gate stays off). The class is worse, "
        "the worst case is the same, and rev A's own level was on the line. Not rated by the study: with R13 (or R12) "
        "bridged the LED carries about 38 mA (calculated from the simulated level and the deck's LED model), against "
        "a 20 mA absolute maximum for the Lite-On part (data sheet; Everlight 50 mA, 34 mA in rev A's deck)."),
}
# why a number in the circuit decks is worse than rev A's (the row's text starts with the key)
REV_A_T = ("the slowest-parts row above: Everlight's 75 ns limit is given for -40 to 85 C (data sheet), so rev A has no "
           "slower corner")
WORSE = {
    "gate on / off delay with the optocoupler at 100 ns":
        "Data sheets, 5 V tables: Lite-On gives 75 ns maximum at 25 C and 100 ns from -40 to 85 C; Everlight gives 75 ns "
        "for -40 to 85 C. So over temperature the new part may be 25 ns slower on each edge. The deck gives both edges "
        "the same delay, so its pulse width does not change; the parts' own pulse-width distortion (Everlight 35 ns "
        "maximum; Lite-On 8 ns typical, no maximum given) is not in the deck for either design.",
    "frames stop, longest, optocoupler at 100 ns":
        "the same 25 ns, on a limit of 37.6 us.",
}


def load(name):
    p = OUT / name
    return json.loads(p.read_text()) if p.exists() else None


def inputs(name):
    """The files a scratch copy was made from: their sha256 then (the copies) and now (the design folder)."""
    root = pathlib.Path(os.environ.get("CIRCUIT_CHECKS_SCRATCH", "/tmp/r4-circuit-checks")) / name
    try:
        setup = json.loads((root / "setup.json").read_text())
    except Exception:                                          # noqa: BLE001
        return "the scratch copy is not there"
    out = {}
    for k, copy in (("design", root / "kicad" / "design.py"), ("board", root / "kicad" / "scan-controller.kicad_pcb")):
        src = pathlib.Path(setup[k]) if setup.get(k) else None
        if not src or not copy.exists():
            continue
        h = lambda q: hashlib.sha256(q.read_bytes()).hexdigest()     # noqa: E731
        ts = lambda q: time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime(q.stat().st_mtime))   # noqa: E731
        out[k] = dict(file=(str(src)[len(str(SC)) + 1:] if str(src).startswith(str(SC) + "/") else
                            "a design folder outside the repository: " + "/".join(src.parts[-2:])),
                      sha256_as_simulated=h(copy), copied=ts(copy),
                      sha256_now=h(src) if src.exists() else "file is gone",
                      changed_since=(h(src) != h(copy)) if src.exists() else True,
                      last_changed=ts(src) if src.exists() else None)
    return out


def key(r):
    return (r.get("cls"), r.get("worst"), "".join(sorted(r.get("props") or "")))


def rev_a_rows():
    """The committed table, and the same with the gate review's corrected verdicts."""
    J = json.loads((SC / "sim" / "spice" / "out" / "faults.json").read_text())
    N = json.loads((SC / "study-rev-a1" / "review" / "gate" / "out" / "numerics_rev_a.json").read_text())
    com = {}
    for g in J["faults"]:
        com[g["id"]] = dict(id=g["id"], kind=g["kind"], cls=g.get("cls"), worst=g.get("worst_case"),
                            props="".join(k for k, v in (g.get("props") or {}).items() if v), label=g.get("label", ""),
                            pins=[g.get("a"), g.get("b")] if g["kind"] == "short" else [g.get("pin")],
                            nets=[g.get("net_a"), g.get("net_b")] if g["kind"] == "short" else [g.get("net")],
                            runs=[dict(pull=r["pull"], var=r["var"], cls=r["cls"], viol_us=r["viol_us"],
                                       on_fraction=r["on_fraction"]) for r in (g.get("runs") or [])])
    fixed = {k: dict(v) for k, v in com.items()}
    for c in N["verdict_changed_with_fine_steps"]:
        fixed[c["id"]].update(cls=c["checked"]["cls"], worst=c["checked"]["worst"], props=c["checked"]["props"],
                              label="simulated, with the gate review's check (numerics_rev_a.json)")
    for fid in N["decks_still_with_one_after_fine_steps"]:
        fixed[fid]["unsettled"] = True
    return com, fixed, N


def counts(rows, field):
    c = {}
    for r in rows:
        c[r.get(field) or "not run"] = c.get(r.get(field) or "not run", 0) + 1
    return {k: c.get(k, 0) for k in ORDER if c.get(k, 0) or k != "not run"}


def faults(name):
    com, fixed, N = rev_a_rows()
    R = load(f"faults_{name}.json")
    A2 = load("faults_revA.json")
    boards = load(f"boards_{name}.json") or {}
    out = dict(
        inputs=dict(
            rev_a="sim/spice/out/faults.json (committed; rev A's part list, kicad/scan-controller.kicad_pcb) with the three "
                  "verdicts review/gate/out/numerics_rev_a.json corrected",
            round_2="rev A's circuit and round2/round2.kicad_pcb: " + (boards.get("round2_against_rev_a", {}).get("summary")
                                                                    or "board comparison not run"),
            round_4=(R or {}).get("design", "not run") if R else "not run"),
        rev_a_committed=dict(by_class=counts(com.values(), "cls"), by_worst_case=counts(com.values(), "worst"), faults=len(com)),
        rev_a_with_the_numerical_fix=dict(by_class=counts(fixed.values(), "cls"), by_worst_case=counts(fixed.values(), "worst"),
                                         faults=len(fixed), unsettled=[k for k, v in fixed.items() if v.get("unsettled")]),
    )
    if not R:
        out["round_4"] = "not run"
        return out, []
    rows = {r["id"]: r for r in R["rows"]}
    ran = {k for k, r in rows.items() if r["cls"] != "not run"}
    out[name] = dict(by_class=counts(rows.values(), "cls"), by_worst_case=counts(rows.values(), "worst"), faults=len(rows),
                     decks=R["decks"], decks_run=R["decks_run"], not_run=sorted(set(rows) - ran),
                     no_fault=R["no_fault"], unsettled=R["decks_still_with_one_after_fine_steps"],
                     decks_with_a_state_change_with_no_cause=R["decks_with_a_state_change_with_no_cause"],
                     errors=R["errors"])
    same = [k for k in ran if k in fixed]
    out["on_the_faults_run_for_" + name] = dict(
        faults=len(same), rev_a_by_class=counts([fixed[k] for k in same], "cls"),
        rev_a_by_worst_case=counts([fixed[k] for k in same], "worst"),
        this_by_class=counts([rows[k] for k in same], "cls"), this_by_worst_case=counts([rows[k] for k in same], "worst"))
    diff = []
    for k in sorted(same):
        a, b = fixed[k], rows[k]
        if key(a) != key(b):
            d = dict(id=k, pins=b["pins"], nets=b["nets"], rev_a=dict(cls=a["cls"], worst=a["worst"], props=a["props"]),
                     this=dict(cls=b["cls"], worst=b["worst"], props=b["props"]), label=b.get("label"),
                     rev_a_runs=a.get("runs"), this_runs=b.get("runs"), same_netlist_as=b.get("same_netlist_as"),
                     state_changes_with_no_cause=b.get("state_changes_with_no_cause"),
                     reason=REASONS.get(k) or REASONS.get(b.get("same_netlist_as")) or "reason not written")
            if A2:
                ra = {r["id"]: r for r in A2["rows"]}.get(k)
                if ra and ra["cls"] != "not run" and ra.get("runs"):
                    d["rev_a_rerun_here"] = dict(cls=ra["cls"], worst=ra["worst"], props=ra["props"],
                                                 agrees_with_committed=key(ra) == key(a), runs=ra.get("runs"))
            diff.append(d)
    out["verdict_differs_from_rev_a"] = diff
    out["only_in_" + name] = [rows[k] for k in sorted(set(rows) - set(fixed))]
    out["the_three_the_gate_review_flagged"] = {
        k: dict(rev_a_committed=dict(cls=com[k]["cls"], worst=com[k]["worst"], props=com[k]["props"]),
                rev_a_with_the_numerical_fix=dict(cls=fixed[k]["cls"], worst=fixed[k]["worst"], props=fixed[k]["props"],
                                                  unsettled=bool(fixed[k].get("unsettled"))),
                this=rows.get(k)) for k in NAMED}
    if A2:
        ra = {r["id"]: r for r in A2["rows"] if r["cls"] != "not run" and r.get("runs")}     # simulated here, not estimates
        both = [k for k in ra if k in fixed]
        bad = [dict(id=k, committed_with_fix=key(fixed[k]), rerun_here=key(ra[k])) for k in both if key(ra[k]) != key(fixed[k])]
        out["rev_a_rerun_here"] = dict(faults_run=len(both), agree_with_the_committed_table_with_the_fix=len(both) - len(bad),
                                       differ=bad, no_fault=A2["no_fault"], by_class=counts(ra.values(), "cls"),
                                       by_worst_case=counts(ra.values(), "worst"), decks=A2["decks"], decks_run=A2["decks_run"],
                                       unsettled=A2["decks_still_with_one_after_fine_steps"])
        for k in NAMED:
            out["the_three_the_gate_review_flagged"][k]["rev_a_rerun_here"] = ra.get(k)
    out["pico_pins_10_11"] = R.get("pico_pins_10_11")
    # csv: one line per fault
    with (OUT / f"faults_compare_{name}.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "kind", "pins", "nets", "rev_a_class", "rev_a_worst_case", "rev_a_hazards", "rev_a_class_with_fix",
                    "rev_a_worst_case_with_fix", "rev_a_hazards_with_fix", f"{name}_class", f"{name}_worst_case",
                    f"{name}_hazards", f"{name}_label", "differs", "unsettled", "same_netlist_as"])
        for k in sorted(set(rows) | set(fixed)):
            a0, a, b = com.get(k, {}), fixed.get(k, {}), rows.get(k, {})
            ref = b or a
            w.writerow([k, ref.get("kind"), " ".join(x for x in ref.get("pins", []) if x), " ".join(x or "" for x in ref.get("nets", [])),
                        a0.get("cls", "not in rev A"), a0.get("worst", ""), a0.get("props", ""), a.get("cls", "not in rev A"),
                        a.get("worst", ""), a.get("props", ""), b.get("cls", "not in this design"), b.get("worst", ""),
                        b.get("props", ""), b.get("label", ""),
                        "" if not (a and b) or b.get("cls") == "not run" else ("yes" if key(a) != key(b) else "no"),
                        "yes" if b.get("unsettled") or a.get("unsettled") else "", b.get("same_netlist_as", "")])
    return out, diff


def circuit(name):
    """Rows: (simulation, number, rev A, this, note)."""
    rows = []
    ga, gb = load("gate_revA.json"), load(f"gate_{name}.json")
    com = json.loads((SC / "sim" / "spice" / "out" / "gate.json").read_text())

    def g(J, case, field):
        try:
            return J["results"][case][field]
        except Exception:                                      # noqa: BLE001
            return "not run"

    if ga:
        rows.append(("gate.py", "rev A rerun here equals the committed sim/spice/out/gate.json", ga["results"] == com["results"], "", "control"))
    for case, field, what in (
            ("gate_edges_typ", "on_delay_ns", "gate on delay, typical parts (ns)"),
            ("gate_edges_typ", "off_delay_ns", "gate off delay, typical parts (ns)"),
            ("gate_edges_long", "on_delay_ns", "gate on delay, slowest parts at 25 C (ns)"),
            ("gate_edges_long", "off_delay_ns", "gate off delay, slowest parts at 25 C (ns)"),
            ("gate_edges_long", "pulse_width_change_ns", "pulse width change, slowest parts (ns)"),
            ("gate_edges_typ", "gate_high_at_laser_V", "gate level at the laser input (V)"),
            ("gate_sync_stop_low_short", "gate_below_1V_after_last_sync_edge_us", "frames stop: gate low after the last SYNC edge, shortest (us)"),
            ("gate_sync_stop_low_typ", "gate_below_1V_after_last_sync_edge_us", "frames stop: gate low after the last SYNC edge, typical (us)"),
            ("gate_sync_stop_low_long", "gate_below_1V_after_last_sync_edge_us", "frames stop: gate low after the last SYNC edge, longest (us)"),
            ("gate_sync_stop_low_long", "opto_and_driver_delay_ns", "frames stop: SYNC_OK low to gate low, slowest parts (ns)"),
            ("gate_hb_stop_low_short", "gate_below_1V_after_last_heartbeat_edge_ms", "heartbeat stops: gate low after the last edge, shortest (ms)"),
            ("gate_hb_stop_low_typ", "gate_below_1V_after_last_heartbeat_edge_ms", "heartbeat stops: gate low after the last edge, typical (ms)"),
            ("gate_hb_stop_low_long", "gate_below_1V_after_last_heartbeat_edge_ms", "heartbeat stops: gate low after the last edge, longest (ms)"),
            ("gate_power_up_logic", "gate_max_before_firmware_V", "logic-side power-up, GATE_REQ stuck high: gate before the firmware runs (V)"),
            ("gate_power_up_logic", "gate_on_after_first_edges_us", "logic-side power-up: gate on after the first SYNC and heartbeat edges (us)"),
            ("gate_power_up_laser", "gate_max_V", "laser-side power-up, logic side off: gate maximum (V)")):
        rows.append(("gate.py", what, g(ga, case, field), g(gb, case, field), "simulated"))
    x = (gb or {}).get("slowest_corner_with_the_optocoupler_delay_over_temperature", {}).get("results")
    if x:
        rows.append(("gate.py, extra corner", "gate on / off delay with the optocoupler at 100 ns, its -40 to 85 C limit (ns)",
                     REV_A_T, f"{x['gate_edges_longT']['on_delay_ns']} / {x['gate_edges_longT']['off_delay_ns']}", "simulated"))
        rows.append(("gate.py, extra corner", "frames stop, longest, optocoupler at 100 ns (us)", REV_A_T,
                     x["gate_sync_stop_low_longT"]["gate_below_1V_after_last_sync_edge_us"], "simulated"))
    aa, ab = (ga or {}).get("arm_path_alone", {}).get("results"), (gb or {}).get("arm_path_alone", {}).get("results")
    for corner in ("typ", "long"):
        for field, what in (("arm_high_to_gate_above_6V_ns", "arm path alone: ARM high to gate on (ns)"),
                            ("syncok_low_to_gate_below_1V_ns", "arm path alone: SYNC_OK low to gate off (ns)"),
                            ("narm_while_armed_V", "arm path: NARM while armed (V)"),
                            ("arml_while_armed_V", "arm path: ARM_L while armed (V)"),
                            ("arml_disarmed_V", "arm path: ARM_L disarmed (V)")):
            k = f"gate_arm_path_{corner}"
            rows.append(("gate.py, arm path alone", what + (", typical parts" if corner == "typ" else ", slowest parts"),
                         aa[k][field] if aa else "not run", ab[k][field] if ab else "not run", "simulated"))
    pa, pb = load("permit_revA.json"), load(f"permit_{name}.json")
    pc = json.loads((SC / "sim" / "spice" / "out" / "permit.json").read_text())
    if pa:
        rows.append(("permit.py", "rev A rerun here equals the committed sim/spice/out/permit.json (summary)", pa["summary"] == pc["summary"], "", "control"))
    src_a = pa["summary"] if pa else pc["summary"]
    lab_a = "" if pa else " (committed run, not rerun here)"
    for k, v in src_a.items():
        for f2, val in v.items():
            if f2 == "label" or isinstance(val, (dict, list)):
                continue
            b = pb["summary"].get(k, {}).get(f2, "not run") if pb else "not run"
            rows.append(("permit.py", f"{k} {f2}", f"{val}{lab_a}", b, "simulated"))
    sa, sb = load("supply_revA.json"), load(f"supply_{name}.json")
    # rev A as the gate review ran it (committed): R33 10k rows of supply.json, 1,035 runs for each Q2 threshold
    try:
        G = json.loads((SC / "study-rev-a1" / "review" / "gate" / "out" / "supply.json").read_text())
        a, b = G["ramps, dips and stalls, no request"], G["+5V_L lost alone, +12V_L stays"]
        n10 = a["by_r33"].get("10k", 0) + b["by_r33"].get("10k", 0)
        only = set(a["by_q2_threshold"]) | set(b["by_q2_threshold"])
        rows.append(("supply.py", "2N7002, R33 10k: runs with the gate above 2 V and no request, by Q2 threshold "
                                  "(1.0, 1.6, 2.0 and 2.5 V; 1,035 runs each)",
                     f"{n10} of 1035 at 2.5 V ({a['by_r33'].get('10k', 0)} in ramps and stalls, {b['by_r33'].get('10k', 0)} with "
                     f"+5V_L lost alone); 0 at the others (thresholds with any: {', '.join(sorted(only))}) "
                     "(committed run, review/gate/out/supply.json)", "", "simulated"))
    except Exception as e:                                     # noqa: BLE001
        rows.append(("supply.py", "rev A, committed run", f"not read: {e}", "", ""))
    for J, col in ((sa, "rev A"), (sb, name)):
        if not J:
            rows.append(("supply.py", f"{col}: power-up and drop-out cases", "not run", "not run", ""))
            continue
        for th, s in J["by_threshold"].items():
            txt = (f"{s['runs_with_gate_above_2V']} of {s['runs']} runs with the gate above 2 V and no request"
                   + (f" (longest {s['longest_us']} us, highest {s['highest_V']} V)" if s["runs_with_gate_above_2V"] else "")
                   + (f"; {s['failed_to_simulate']} failed" if s["failed_to_simulate"] else "")
                   + (f"; {s['runs_left_with_a_state_change_with_no_cause']} left with an unexplained state change"
                      if s["runs_left_with_a_state_change_with_no_cause"] else ""))
            rows.append(("supply.py", f"{J['q2']} at {th} ({s['what']}), R33 {J['r33']}",
                         txt if col == "rev A" else "", txt if col != "rev A" else "", "simulated"))
        m = J.get("q2_margin")
        if m:
            for r in m["rows"]:
                rows.append(("q2_margin.py", f"{J['q2']}: lowest Q2 threshold that lets the gate on; U27 IN+ {r['in_plus_threshold_V']} V, "
                                             f"IN- {r['in_minus_above_in_plus_mV']} mV above it, R33 {r['r33']}",
                             (r["lowest_q2_threshold_with_gate_on_V"] or "none up to 2.5 V") if col == "rev A" else "",
                             (r["lowest_q2_threshold_with_gate_on_V"] or "none up to 2.5 V") if col != "rev A" else "", "simulated"))
    return rows


def main(name):
    F, diff = faults(name)
    rows = circuit(name)
    e9 = load(f"e9_{name}.json")
    out = dict(about="Rev A, round 2 and the design under test side by side (circuit-checks/cc_table.py). Simulated "
                     "unless a row says otherwise; nothing here was measured on a board.",
               design_under_test=name, levels_with_r13_or_r12_bridged=dict(rev_a=load("levels_revA.json"), this=load(f"levels_{name}.json")),
               analog_deck=dict(rev_a=(load("analog_revA.json") or {}).get("differs_from_the_committed_rev_a_run", "not run"),
                                this=(load(f"analog_{name}.json") or {}).get("differs_from_the_committed_rev_a_run", "not run")),
               inputs={n: inputs(n) for n in ("revA", "round2", name)},
               boards=load(f"boards_{name}.json"), circuit_decks=[dict(simulation=a, number=b, rev_a=c, round_2="as rev A (same circuit)",
                                                           this=d, label=e) for a, b, c, d, e in rows],
               faults=F, pico_pad_left_as_an_input=e9)
    (OUT / f"compare_{name}.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    with (OUT / f"table_{name}.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["simulation", "number", "rev_a", "round_2", name, "label", "why_worse"])
        for a, b, c, d, e in rows:
            why = next((v for k, v in WORSE.items() if b.startswith(k)), "")
            w.writerow([a, b, c, "" if e == "control" else "as rev A (same circuit)", d, e, why])
        if isinstance(F.get(name), dict):
            fx, me = F["rev_a_with_the_numerical_fix"], F[name]
            for c in ORDER:
                w.writerow(["faults.py with numerics.py", f"faults rated {c}", fx["by_class"].get(c, 0),
                            "as rev A (same circuit, same bridge candidates)", me["by_class"].get(c, 0), "simulated", ""])
            for c in ORDER:
                w.writerow(["faults.py with numerics.py", f"faults whose worst case is {c}", fx["by_worst_case"].get(c, 0),
                            "as rev A (same circuit, same bridge candidates)", me["by_worst_case"].get(c, 0), "simulated", ""])
            for d in diff:
                w.writerow(["faults.py with numerics.py", f"{d['id']} ({' - '.join(x or '' for x in d['nets'])})",
                            f"{d['rev_a']['cls']}, worst case {d['rev_a']['worst']} {d['rev_a']['props']}".strip(), "as rev A",
                            f"{d['this']['cls']}, worst case {d['this']['worst']} {d['this']['props']}".strip(), "simulated",
                            d["reason"]])
    print(len(rows), "circuit rows;", "fault verdicts that differ:", len(diff))
    for d in diff:
        print("  ", d["id"], d["nets"], d["rev_a"], "->", d["this"], "|", d["reason"][:80])
    if isinstance(F.get(name), dict):
        print("rev A committed", F["rev_a_committed"]["by_class"], "\nrev A fixed    ", F["rev_a_with_the_numerical_fix"]["by_class"],
              "\n" + name + "         ", F[name]["by_class"], "decks run", F[name]["decks_run"], "of", F[name]["decks"])
        if "rev_a_rerun_here" in F:
            print("rev A rerun here:", {k: v for k, v in F["rev_a_rerun_here"].items() if k != "no_fault"})


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "round4")
