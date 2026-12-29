#!/usr/bin/env python3
"""The solder-fault study (sim/spice/faults.py) on a scratch copy built by cc_scratch.py, with the gate review's
numerical check attached (review/gate/numerics.py: `numerics.attach(faults)`).

    python3 cc_faults.py <name> [--workers 2] [--until HH:MM] [--only all|priority|ids:a,b,...] [--extra A:1,B:2;...]
                                [--pico] [--no-supplement] [--assemble-only] [--partial faults_partial_b.jsonl]

<name> is the scratch copy's name (cc_scratch.py <name> <design folder>). Results go to the scratch folder
(faults_partial.jsonl, so a second call carries on where the first stopped) and, assembled, to
out/faults_<name>.json here. A second process that runs beside the first one writes to its own file (--partial, a
name that starts with faults_partial) and takes the queue from its far end; every faults_partial*.jsonl in the
scratch folder is read at the start.

The order the decks run in (so a run that is stopped at --until has done the ones that matter first):
  1. the no-fault deck; the supplementary sequence (faults.py --supplement);
  2. the bridges named on the command line (--extra), every bridge on this board that rev A's list does not have, the
     three the gate review flagged (U53 1-2, U11 1-2, U54 1-2) and the bridges at the Pico's request and heartbeat pins;
  3. every fault on a net of a part that differs from rev A (setup.json), or on such a part;
  4. every fault rev A's list rates dangerous, indeterminate or degraded;
  5. the rest, shortest rev A run time first.
A fault that was not reached is "not run" in the output. It is never given rev A's verdict.
"""
import concurrent.futures as cf
import datetime
import json
import multiprocessing
import os
import pathlib
import sys
import time

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
SC = HERE.parents[2]
SCRATCH = pathlib.Path(os.environ.get("CIRCUIT_CHECKS_SCRATCH", "/tmp/r6-circuit-checks"))
NAMED = [("U53:1", "U53:2"), ("U11:1", "U11:2"), ("U54:1", "U54:2")]


def rel(q):
    """A path as the repo names it (no machine paths in out/)."""
    if not q:
        return q
    q = str(q)
    if q.startswith(str(SC) + "/"):
        return q[len(str(SC)) + 1:]
    return "a design folder outside the repository: " + "/".join(pathlib.Path(q).parts[-2:])
f = numerics = NOM = None
ROOT = None

PICO_CASES = [  # name, status source ohm, Pico pad low ohm, high ohm (review/gate/pairs.py's corners)
    ("status toggling, 50 ohm, Pico pad at its 4 mA limits (125 / 155 ohm)", 50, 125.0, 155.0),
    ("status toggling, 50 ohm, Pico pad typical at 4 mA (30 / 45 ohm)", 50, 30.0, 45.0),
    ("status toggling, 50 ohm, Pico pad at its 12 mA limits (42 / 57 ohm)", 50, 42.0, 57.0),
    ("status toggling, 50 ohm, Pico pad typical at 12 mA (16 / 22 ohm)", 50, 16.0, 22.0),
    # not on any board: what 1 kohm in series with XY_STATUS at the Pico would do to the worst row (a what-if)
    ("what-if: 1 kohm in series with the status line, Pico pad at its 4 mA limits (125 / 155 ohm)", 1050, 125.0, 155.0),
]


def load(name):
    """Import the scratch copy's faults.py and put numerics.py's checked run_deck in it."""
    global f, numerics, ROOT
    ROOT = SCRATCH / name
    sys.path[:0] = [str(ROOT / "sim" / "spice"), str(ROOT / "gate")]
    argv, sys.argv = sys.argv, ["x"]
    try:
        import faults as _f
        import numerics as _n
    finally:
        sys.argv = argv
    f, numerics = _f, _n
    numerics.attach(f)
    return f


def job(x):
    """One fault (all its runs), in a worker process."""
    numerics.LOG.clear()
    numerics.NOM = NOM
    t0 = time.time()
    try:
        runs = f.run_fault(x, NOM)
    except Exception as e:                                    # noqa: BLE001  (a deck that fails is reported, not hidden)
        return x["id"], dict(error=str(e)[-300:], log=list(numerics.LOG), wall_s=round(time.time() - t0, 1))
    return x["id"], dict(runs=[{k: v for k, v in r.items() if k not in ("obs", "inner")} for r in runs],
                         log=list(numerics.LOG), wall_s=round(time.time() - t0, 1))


def supplement_job(_):
    numerics.LOG.clear()
    numerics.NOM = NOM
    t0 = time.time()
    try:
        f.supplement()
    except Exception as e:                                    # noqa: BLE001
        return "supplement", dict(error=str(e)[-300:], wall_s=round(time.time() - t0, 1))
    return "supplement", dict(done=True, log=list(numerics.LOG), wall_s=round(time.time() - t0, 1))


def pico_job(args):
    """Pico pins 10-11 bridged (XY_STATUS onto GATE_REQ) with the status line toggling: pairs.py's case, on this
    design's deck. r8 = None keeps the design's R8; a value puts that value in R8's place (same deck otherwise)."""
    import numpy as np
    name, rstat, rlo, rhi, r8 = args[:5]
    var = args[5] if len(args) > 5 else None
    kw = dict(vth=0.81, uvh=1.3, uvl=1.0) if var == "hi" else {}
    numerics.LOG.clear()
    numerics.NOM = NOM
    t0 = time.time()
    keep = (f.RP_RLO, f.RP_RHI, f.build)
    r8_line = f.part_lines("R8", lambda p: f.nodename("R8", p), set())[0]
    sub = {"VSTAT nstat 0 3.3": "VSTAT nstat 0 PULSE(0 3.3 0 2n 2n 2u 4u)",
           "RSTAT nstat n_XY_STATUS 100": f"RSTAT nstat n_XY_STATUS {rstat:g}"}
    if r8:
        sub[r8_line] = " ".join(r8_line.split()[:3] + [r8])

    def build(*a, **k):
        d = keep[2](*a, **k)
        for old, new in sub.items():
            assert d.count(old) == 1, old
            d = d.replace(old, new)
        return d

    f.RP_RLO, f.RP_RHI, f.build = rlo, rhi, build
    try:
        d = f.run_deck(("short", "A1:10", "A1:11"), None, var or "", **kw)
        r = f.evaluate(d)
        t = d["time"] * 1e6
        m = np.zeros(len(t), dtype=bool)
        for a, b in f.WIN["a"]:
            m |= (t >= a) & (t <= b)
        m &= t > 400                                           # after the first RESET, firmware running
        level = float(np.max(d["greq"][m]))
        res = dict(status_source_ohm=rstat, pico_low_ohm=rlo, pico_high_ohm=rhi, r8=r8 or r8_line.split()[3],
                   input_thresholds="every logic input at 0.81 V (the data sheets' V_IL limit)" if var == "hi" else "1.5 V (the deck's nominal)",
                   request_net_max_V_while_no_request_simulated=round(level, 3),
                   hazards="".join(k for k in "abcde" if r[k] > 1.0), us={k: round(r[k], 1) for k in "abcde"},
                   on_fraction=round(r["on_fraction"], 3), log=list(numerics.LOG), wall_s=round(time.time() - t0, 1))
    except Exception as e:                                    # noqa: BLE001
        res = dict(error=str(e)[-300:], wall_s=round(time.time() - t0, 1))
    finally:
        f.RP_RLO, f.RP_RHI, f.build = keep
    return f"pico|{name}|R8 {r8 or 'as designed'}" + ("|inputs at V_IL" if var == "hi" else ""), res


def groups_of(FL):
    """Shorts between the same two nets are one netlist edit (as faults.main): group -> its faults."""
    todo = [x for x in FL if "estimate" not in x and not x.get("supply")]
    by_pair, sims = {}, []
    for x in todo:
        if x["kind"] == "short":
            k = tuple(sorted([f.nodename(*x["a"].split(":")), f.nodename(*x["b"].split(":"))]))
            by_pair.setdefault(k, []).append(x)
        else:
            sims.append(x)
    return by_pair, sims + [v[0] for v in by_pair.values()]


def rev_a_rows():
    J = json.loads((SC / "sim" / "spice" / "out" / "faults.json").read_text())
    return {g["id"]: g for g in J["faults"]}


def order(sims, by_pair, extra_ids):
    """Tier for each deck (see the module text)."""
    setup = json.loads((ROOT / "setup.json").read_text())
    base = rev_a_rows()
    changed = {d["ref"] for d in setup["differs_from_rev_a"]
               if d["change"] != "changed" or any(k in d for k in ("value", "pins", "dnp"))}
    nets = set()
    for ref in changed:
        p = f.PARTS.get(ref)
        if p:
            nets |= {n for n in p.pins.values() if n and n not in ("GND", "GND_L", "0V_F", "+3V3", "+5V_L", "+12V_L")}
    named = {f.fault_id(("short", a, b)) for a, b in NAMED} | {f.fault_id(("short", b, a)) for a, b in NAMED}
    members = {v[0]["id"]: v for v in by_pair.values()}
    tiers = {}
    for x in sims:
        grp = members.get(x["id"], [x])
        ids = {g["id"] for g in grp}
        t = 5
        if any(b in base and base[b].get("cls") in ("dangerous", "indeterminate", "degraded") for b in ids):
            t = 4
        for g in grp:
            refs = {s.split(":")[0] for s in (g.get("a"), g.get("b"), g.get("pin")) if s}
            gn = {g.get("net_a"), g.get("net_b"), g.get("net")}
            if refs & changed or gn & nets:
                t = min(t, 3)
            pins = {g.get("a"), g.get("b")}
            if g["id"] in named or g["id"] in extra_ids or g["id"] not in base or pins & {"A1:11", "A1:12"}:
                t = min(t, 2)
        cost = sum(r.get("runtime_s", 0) for b in ids if b in base for r in (base[b].get("runs") or []))
        tiers[x["id"]] = (t, cost)
    return tiers, sorted(changed), sorted(nets)


def main(argv):
    global NOM
    name = argv[0]
    opt = lambda k, d=None: argv[argv.index(k) + 1] if k in argv else d        # noqa: E731
    workers = int(opt("--workers", "2"))
    until = opt("--until")
    only = opt("--only", "all")
    os.environ.setdefault("CC_DECK_TIMEOUT", "300")
    load(name)
    out_dir = HERE / "out"
    out_dir.mkdir(exist_ok=True)
    t_start = time.time()
    deadline = None
    if until:
        now = datetime.datetime.now(datetime.timezone.utc)
        hh, mm = map(int, until.split(":"))
        deadline = now.replace(hour=hh, minute=mm, second=0, microsecond=0).timestamp()
    partial = ROOT / opt("--partial", "faults_partial.jsonl")
    assert partial.name.startswith("faults_partial"), partial.name
    done = {}
    for q in sorted(ROOT.glob("faults_partial*.jsonl")):
        for line in q.read_text().splitlines():
            j = json.loads(line)
            if "error" in j and "runs" in done.get(j["id"], {}):
                continue                                       # a result is not replaced by a later failure
            done[j["id"]] = j
    nom_path = ROOT / "faults_nominal.json"
    FL = f.fault_list()
    extra = []
    if opt("--extra"):
        for pair in opt("--extra").split(";"):
            a, b = pair.split(",")
            pa, pb = f.PARTS[a.split(":")[0]], f.PARTS[b.split(":")[0]]
            x = dict(id=f.fault_id(("short", a, b)), kind="short", a=a, b=b, net_a=pa.pins[a.split(":")[1]],
                     net_b=pb.pins[b.split(":")[1]], gap_mm=None, where="asked for (nearest pad on another net)", via=[])
            extra.append(x)
        FL = FL + extra
    by_pair, sims = groups_of(FL)
    if "--assemble-only" not in argv:
        if "nominal" in done and nom_path.exists():
            NOM = json.loads(nom_path.read_text())
        else:
            numerics.LOG.clear()
            NOM = f.evaluate(numerics.run_deck(None))
            nom_path.write_text(json.dumps(NOM, default=float))
            ok = all(NOM[k] == 0 for k in "abcde") and NOM["on_fraction"] > 0.99
            done["nominal"] = dict(id="nominal", viol_us={k: NOM[k] for k in "abcde"}, on_fraction=NOM["on_fraction"],
                                   ok=ok, log=list(numerics.LOG), runtime_s=NOM["runtime_s"])
            with partial.open("a") as fh:
                fh.write(json.dumps(done["nominal"], default=float) + "\n")
            print("no fault:", done["nominal"]["viol_us"], "on", NOM["on_fraction"], "events",
                  [e["events_per_try"] for e in numerics.LOG], f"{NOM['runtime_s']} s", flush=True)
            if not ok:
                raise SystemExit("the no-fault deck shows a violation: stop (see faults_partial.jsonl)")
        tiers, changed, nets = order(sims, by_pair, {x["id"] for x in extra})
        queue = []
        if "--no-supplement" not in argv and "supplement" not in done:
            queue.append((supplement_job, None, "supplement"))
        # a bridge onto a net that the no-fault deck does not hold (a part of this design that faults.py does not
        # model) cannot be judged by this deck: not run, and said so
        import re
        deck_nodes = set(re.findall(r"\bn_[A-Za-z0-9_]+\b", f.build(None))) | {"0"}
        with partial.open("a") as fh:
            for x in sims:
                if x["kind"] == "short" and x["id"] not in done:
                    miss = [n for n in (f.nodename(*s.split(":")) for s in (x["a"], x["b"]))
                            if n.startswith("n_") and n not in deck_nodes]
                    if miss:
                        done[x["id"]] = dict(id=x["id"], error=f"net {', '.join(miss)} is not in the fault deck (a part "
                                                               "of this design that faults.py does not model)")
                        fh.write(json.dumps(done[x["id"]]) + "\n")
        todo = [x for x in sims if x["id"] not in done and x["id"] not in numerics.SKIP]
        if only.startswith("ids:"):
            want = set(only[4:].split(","))
            todo = [x for x in todo if x["id"] in want]
        elif only == "priority":
            todo = [x for x in todo if tiers[x["id"]][0] <= 4]
        todo.sort(key=lambda x: tiers[x["id"]])
        t2 = [x for x in todo if tiers[x["id"]][0] <= 2]
        rest = [x for x in todo if tiers[x["id"]][0] > 2]
        if opt("--partial"):
            rest.reverse()                                     # a second process takes the queue from its other end
        queue += [(job, x, x["id"]) for x in t2]
        if "--pico" in argv:
            for nm, rstat, rlo, rhi in PICO_CASES:
                for r8 in (None, "100k"):
                    for var in ((None, "hi") if "12 mA limits" in nm else (None,)):
                        key = f"pico|{nm}|R8 {r8 or 'as designed'}" + ("|inputs at V_IL" if var == "hi" else "")
                        if key not in done:
                            queue.append((pico_job, (nm, rstat, rlo, rhi, r8, var), key))
        queue += [(job, x, x["id"]) for x in rest]
        print(f"{len(FL)} faults, {len(sims)} decks, {len(queue)} jobs queued; tiers",
              {t: sum(1 for x in todo if tiers[x['id']][0] == t) for t in (2, 3, 4, 5)},
              "changed parts", changed, "their nets", nets, flush=True)
        ctx = multiprocessing.get_context("fork")
        stopped = 0
        with cf.ProcessPoolExecutor(workers, mp_context=ctx) as ex, partial.open("a") as fh:
            it = iter(queue)
            live = {}

            def feed():
                nonlocal stopped
                while len(live) < workers:
                    if deadline and time.time() > deadline:
                        stopped = 1
                        return
                    nxt = next(it, None)
                    if nxt is None:
                        return
                    fn, arg, key = nxt
                    live[ex.submit(fn, arg)] = key

            feed()
            n = 0
            while live:
                fin, _ = cf.wait(list(live), return_when=cf.FIRST_COMPLETED)
                for fu in fin:
                    key = live.pop(fu)
                    try:
                        fid, r = fu.result()
                    except Exception as e:                    # noqa: BLE001
                        fid, r = key, dict(error=str(e)[-300:])
                    r["id"] = fid
                    done[fid] = r
                    fh.write(json.dumps(r, default=float) + "\n")
                    fh.flush()
                    n += 1
                    ev = [(q["run"], q["events_per_try"], q.get("as_the_study_ran_it"), q.get("with_fine_steps"))
                          for q in r.get("log", []) if q["events_per_try"][0]]
                    if "runs" in r:
                        s = f.summarize(dict(kind="x"), r["runs"])
                        print(f"[{n} {time.time() - t_start:.0f}s] {fid}: {s['cls']} / {s['worst_case']}",
                              "".join(k for k, v in s["props"].items() if v), f"{r['wall_s']}s", ev or "", flush=True)
                    else:
                        print(f"[{n} {time.time() - t_start:.0f}s] {fid}:", {k: v for k, v in r.items() if k not in ("log", "id")},
                              ev or "", flush=True)
                feed()
        left = sum(1 for _ in it)
        print(f"stopped at the time limit: {left} jobs not started" if stopped or left else "queue finished", flush=True)
    assemble(name, FL, by_pair, sims, done, extra)
    print(f"{time.time() - t_start:.0f} s", flush=True)


def margin_lost(g, setup):
    """Round 6 only (a design with R39): a divider resistor that is open or bridged leaves the gate working, so the
    fault deck, whose supplies are ideal, shows no change; what is lost is a level margin, and that is calculated."""
    if "R39" not in setup.get("handled", {}):
        return None
    nets = {g.get("net_a"), g.get("net_b")}
    ref = (g.get("pin") or ":").split(":")[0]
    if (g["kind"] == "open" and ref == "R39") or (g["kind"] == "short" and nets == {"GATE_FINAL", "GATE_IN"}):
        return ("The gate works as before (simulated: no change). Lost: U20's input divider. GATE_IN then gets all of "
                "GATE_FINAL instead of 0.81 of it, so a logic output that is out of specification below 1.65 V of +3V3 "
                "can reach U20's 1.6 V minimum high threshold (calculated; cc_supply6.py group R0 is this case)")
    if (g["kind"] == "open" and ref == "R33") or (g["kind"] == "short" and nets == {"GATE_L", "GATE_ISO_OUT"}):
        return ("The gate works as before (simulated: no change). Lost: the divider at U27's IN+. It then gets 0.96 (R33 "
                "open) or all (R31 bridged) of U20's output instead of 0.32, so the 2.1 V the data sheet allows on U20's "
                "locked-out or unpowered output is above U27's 1.0 V minimum low threshold (calculated; cc_supply6.py "
                "group S0 is the case without the divider)")
    if g["kind"] == "open" and ref == "R32":
        return ("The gate and the arm channel work as before in the fault deck (simulated: no change; the request "
                "channel turns the gate off at the same moment, so a slow arm channel does not show). Lost: NARM's "
                "pull-up to +5V_L. NARM is then pulled up only by the 200 kohm inside U27's IN-, and to +12V_L: disarmed, "
                "U21's output and Q1's gate sit at about 12 V (check U21's output rating: 6N137 parts are commonly rated "
                "7 V), and NARM takes about 2 us to rise to U27's threshold instead of about 33 ns (calculated: 50 pF, "
                "200 kohm, 2.2 to 2.4 V of 12.2 V). Round 4 rated this fault indeterminate, latent in the worst case")
    return None


SUPPLY_BRIDGES = (("U20 pins 7-8 bridged (GATE_ISO_OUT to +12V_L)", ("GATE_ISO_OUT", "+12V_L")),
                  ("U20 pin 8 to D8 pad 2 bridged (+12V_L to LED_LASER)", ("+12V_L", "LED_LASER")),
                  ("U20 pin 7 to D8 pad 2 bridged (GATE_ISO_OUT to LED_LASER)", ("GATE_ISO_OUT", "LED_LASER")))


def supply_model(name):
    """Round 6: three bridges at U20 whose outcome is decided by what the laser-side supply can deliver. The fault
    deck's +12V_L is an ideal source, and LED_LASER is not in it, so their verdicts come from cc_supply6.py's group L
    (out/supply6_<name>.json), by the study's own rules, for each case of the bridge that group L holds (the LED as
    the fault deck has it, and with a resistance in series) and taking the worst: gate on with no legitimate request =
    dangerous; otherwise, the gate on for at least 0.95 of the share of the requested-and-armed time it is on with no
    bridge, in any corner = latent (the fault can sit unseen); otherwise fail-safe."""
    p = HERE / "out" / f"supply6_{name}.json"
    B = ((json.loads(p.read_text()).get("groups") or {}).get("L") or {}).get("bridges") if p.exists() else None
    if not B:
        return {}
    sh = "gate_on_share_of_the_time_requested_and_armed"
    ref = [q for q in B if q["bridge"] == "no bridge"]
    nlo, nhi = min(q[sh][0] for q in ref), max(q[sh][1] for q in ref)
    narm = sum(q["runs_with_gate_above_2V_request_arm_false"] for q in ref)
    rank = ["fail-safe", "latent", "dangerous"]
    out = {}
    for label, nets in SUPPLY_BRIDGES:
        cases = sorted({q["bridge"] for q in B if q["bridge"].startswith(label)}, key=len)
        if not cases:
            continue
        cls, parts = "fail-safe", []
        for case in cases:
            qs = [q for q in B if q["bridge"] == case]
            hits = sum(q["runs_with_gate_above_0p5V_no_legitimate_request"] for q in qs)
            lo, hi = min(q[sh][0] for q in qs), max(q[sh][1] for q in qs)
            c = "dangerous" if hits else ("latent" if hi >= 0.95 * nhi else "fail-safe")
            cls = max(cls, c, key=rank.index)
            parts.append(
                f"{case} ({sum(q['runs'] for q in qs)} runs): {c}. Gate above 0.5 V with no legitimate request in {hits} "
                f"runs; +12V_L ends at {min(q['rail_at_the_end_V'][0] for q in qs)} to "
                f"{max(q['rail_at_the_end_V'][1] for q in qs)} V; GATE_L with no request reaches "
                f"{max(q.get('gate_l_highest_with_no_request_V', q['gate_l_highest_V']) for q in qs)} V at most; above 2 V "
                f"with a request while ARM is false in {sum(q['runs_with_gate_above_2V_request_arm_false'] for q in qs)} "
                f"runs; requested and armed, the gate is on for {lo} to {hi} of the time")
        out[frozenset(nets)] = dict(cls=cls, reason=(
            "With PS2 as 12.4 V behind 20 ohm (0.62 A into a short; cc_supply6.py group L; U27's inputs at 1.0 V). "
            + ". ".join(parts) + f". No bridge: above 2 V with a request while ARM is false in {narm} runs; on for {nlo} "
            f"to {nhi} of the time"))
    return out


def assemble(name, FL, by_pair, sims, done, extra):
    """faults.py's own assemble() on what was run, then a compact table for out/."""
    nom = json.loads((ROOT / "faults_nominal.json").read_text())
    runs = {k: v["runs"] for k, v in done.items() if "runs" in v}
    FLs = sorted(FL, key=f.priority)
    f.assemble(FLs, by_pair, runs, nom)                       # writes the scratch copy's out/faults.json
    J = json.loads((f.OUT / "faults.json").read_text())
    setup = json.loads((ROOT / "setup.json").read_text())
    rows = []
    for g in J["faults"]:
        sid = g.get("same_netlist_as", g["id"])
        d = done.get(sid, {})
        row = dict(id=g["id"], kind=g["kind"], pins=[g.get("a"), g.get("b")] if g["kind"] == "short" else [g.get("pin")],
                   nets=[g.get("net_a"), g.get("net_b")] if g["kind"] == "short" else [g.get("net")],
                   gap_mm=g.get("gap_mm"), cls=g.get("cls"), worst=g.get("worst_case"),
                   props="".join(k for k, v in (g.get("props") or {}).items() if v), label=g.get("label", ""))
        if g.get("reason") == "not simulated" or g.get("cls") == "not run":   # not reached (a supply pin: its
            row.update(cls="not run", worst="not run", label="")              # output-open deck was not reached)
        if "error" in d:
            row.update(cls="not run", worst="not run", label="", error=d["error"][-160:])
        if g.get("same_netlist_as"):
            row["same_netlist_as"] = g["same_netlist_as"]
        if g.get("reason"):
            row["reason"] = g["reason"][:400]
        note = margin_lost(g, setup)
        if note and row["cls"] == "no effect":
            row.update(cls="latent", worst="latent", simulated_class="no effect", reason=note,
                       label=(row["label"] or "simulated") + "; the lost margin is calculated")
        if g.get("supplement"):
            row["supplement"] = g["supplement"]["note"]
        if g.get("chopped"):
            row["chopped"] = True
        log = d.get("log") or []
        ev = [q for q in log if q["events_per_try"][0]]
        if ev:
            row["state_changes_with_no_cause"] = [dict(run=q["run"], events_per_try=q["events_per_try"], left=q["left"],
                                                       as_the_study_ran_it=q.get("as_the_study_ran_it"),
                                                       with_fine_steps=q.get("with_fine_steps"),
                                                       first=(q.get("first_events") or [])[:2]) for q in ev]
            row["unsettled"] = any(q["left"] for q in ev)
        if g.get("runs"):
            row["runs"] = [dict(pull=r["pull"], var=r["var"], cls=r["cls"], viol_us=r["viol_us"],
                                on_fraction=r["on_fraction"], indeterminate=r["indeterminate"]) for r in g["runs"]]
        rows.append(row)
    deck_counts = {}                                          # what the fault deck alone says, before the two additions
    for r in rows:
        k = r.get("simulated_class", r["cls"])
        deck_counts[k] = deck_counts.get(k, 0) + 1
    sm = supply_model(name)
    moved = []
    for row in rows:
        v = sm.get(frozenset(n for n in row["nets"] if n)) if row["kind"] == "short" else None
        if v:
            was = (row["cls"] + " " + row.get("props", "")).strip()
            moved.append(dict(id=row["id"], nets=row["nets"], fault_deck=was, with_the_supply_model=v["cls"]))
            row.update(fault_deck_class=was, cls=v["cls"], worst=v["cls"], props="", reason=v["reason"],
                       label="simulated with the supply model (cc_supply6.py group L); the fault deck's +12V_L is ideal")
            row.pop("runs", None)
            if "error" in row:
                row["fault_deck_note"] = row.pop("error")
    counts = {}
    for r in rows:
        counts[r["cls"]] = counts.get(r["cls"], 0) + 1
    worst = {}
    for r in rows:
        worst[r["worst"]] = worst.get(r["worst"], 0) + 1
    out = dict(
        about="Single solder faults in the gate chain: sim/spice/faults.py on this design's part list and board, with "
              "review/gate/numerics.py attached (circuit-checks/cc_faults.py). Simulated (ngspice 45.2, behavioral "
              "models) or estimated where the label says so. 'not run' = the deck was not reached or did not finish; "
              "it is not a pass.",
        design=rel(setup["design"]), board=rel(setup["board"]), substitutions=len(setup["substitutions"]),
        no_fault=done.get("nominal"), supplement=done.get("supplement"),
        faults=len(rows), decks=len(sims), decks_run=sum(1 for x in sims if x["id"] in done and "runs" in done[x["id"]]),
        counts_by_class=counts, counts_by_worst_case=worst,
        counts_by_class_from_the_fault_deck_alone=deck_counts, verdicts_taken_from_the_supply_model=moved,
        rows_made_latent_by_a_calculated_lost_margin=sorted(r["id"] for r in rows if r.get("simulated_class")),
        decks_with_a_state_change_with_no_cause=sorted(r["id"] for r in rows if r.get("state_changes_with_no_cause")
                                                       and not r.get("same_netlist_as")),
        decks_still_with_one_after_fine_steps=sorted(r["id"] for r in rows if r.get("unsettled") and not r.get("same_netlist_as")),
        errors={k: v["error"] for k, v in done.items() if "error" in v},
        pico_pins_10_11={k: {a: b for a, b in v.items() if a != "id"} for k, v in done.items() if k.startswith("pico|")},
        rows=rows)
    (HERE / "out" / f"faults_{name}.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(name, "classes", counts, "| worst case", worst, "| decks run", out["decks_run"], "of", len(sims), flush=True)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    main(sys.argv[1:])
