"""Does round 3's fault study lose latch, Schmitt or timer state for a numerical reason? (PR 653 review, second way)

The study's part models (sim/spice/faults_models.py) hold their state in a comparison that reads its own output back
through a 0.1 to 1 ns RC: the latch's `sm`, the Schmitt inputs' `hm`, the one-shots' `am`, `bm` and `qm`, the gate
driver's input and UVLO hysteresis. When ngspice takes a step much longer than that across a switching event, the
solver can land on the other state with nothing at the part's pins to cause it. A latch that drops out this way makes
a fault look fail-safe. The latch's clock edge is a 5 ns window, so a long step can also miss a RESET.

This script runs the study's decks unchanged (same models, same options) and, at every accepted time point, checks
each state change against the part's own pins:
  - a state changed with no cause at its pins from 10 ns before to 1 us after (a change that comes up to 1 us
    early, for example a Schmitt input that switches inside its hysteresis band on a slow edge, is counted but let
    through: it moves an edge and loses no state);
  - the latch's clock rose with D and CLR high and the latch did not set;
  - a one-shot saw a trigger edge at its pins and its trigger window never opened.
A run with such an event is repeated with 1 ns steps forced around that instant (breakpoints from an unconnected PWL
source; no model is changed) until none is left, and the verdicts with and without are compared.

    python3 numerics.py                       # every simulated single fault of round 3 -> out/numerics.json
    python3 numerics.py short,U53:1,U53:2     # one fault, printed
    python3 numerics.py rev-a                 # the same for the ordered board's own study -> out/numerics_rev_a.json
    GATE_CHECK=1 python3 pairs.py             # any other script here that uses round 3's deck, with the check on
                                              # (NUMERICS_LOG=<file> collects the runs that needed finer steps)
"""
import json
import math
import multiprocessing
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
SC = HERE.parents[2]
REV_A = __name__ == "__main__" and "rev-a" in sys.argv[1:]
f = None              # the study's faults module, set by attach()

PORTS = {"lvc175": "clk vss d q vcc clr", "lvc3g14": "a1 y3 a2 vss y2 a3 y1 vcc", "lvc123": "a b clr vss q cext rcx vcc",
         "ucc": "vdd vss inp inn out"}
INNER = {"lvc175": ["sm", "ckl", "ckd"], "lvc3g14": ["hm1", "hm2", "hm3"], "lvc123": ["am", "bm", "qm", "clm", "trigd"],
         "ucc": ["hpm", "hnm", "uvm"]}
SKIP = {"short_U27-5_U27-4"}     # oscillates at tens of MHz and does not finish (the studies estimate it; u27_bridge.py)
LOOK = 10e-9          # a cause must show at the pins within this long before the change,
AHEAD = 1e-6          # or this long after it (the change then came early, which only moves an edge)
MAX_TRIES = 6
LOG = []              # one entry per deck run in this process


def instances(deck):
    """The state-holding parts in a deck: ref -> (model, {port: node}, {parameter: value})."""
    out = {}
    for line in deck.splitlines():
        if not line.startswith("X"):
            continue
        tok = line.split()
        for sub, ports in PORTS.items():
            if sub in tok[1:]:
                i = tok.index(sub, 1)
                pp = ports.split()
                assert len(tok[1:i]) == len(pp), line
                out[tok[0][1:]] = (sub, dict(zip(pp, tok[1:i])), dict(x.split("=") for x in tok[i + 1:] if "=" in x))
    return out


def params(deck):
    m = re.search(r"\.param vth=(\S+) ift=(\S+) uvh=(\S+) uvl=(\S+)", deck)
    return dict(vth=float(m.group(1)), uvh=float(m.group(3)), uvl=float(m.group(4)))


def wanted(deck):
    """Vectors the check needs: the parts' pins and their state nodes."""
    v = set()
    for ref, (sub, pin, _) in instances(deck).items():
        v |= {n.lower() for n in pin.values() if n != "0"}
        v |= {f"x{ref.lower()}.{n}" for n in INNER[sub]}
    return sorted(v)


def simulate(deck, windows):
    """One ngspice run: the study's own linearized vectors, and the check's vectors at every accepted time point."""
    text = deck
    if windows:
        pts, k = [], 0
        for a, b in windows:
            n = int(round((b - a) / 1e-9))
            for i in range(n + 1):
                pts.append(f"{a + i * 1e-9:.13e} {k % 2 * 1e-3:g}"); k += 1
        text += "\nVstep nstep 0 PWL(0 0\n" + "\n".join("+ " + " ".join(pts[i:i + 40]) for i in range(0, len(pts), 40)) + ")\nRstep nstep 0 1k\n"
    with tempfile.TemporaryDirectory(prefix="num_") as td:
        raw, acc = pathlib.Path(td) / "out.raw", pathlib.Path(td) / "acc.raw"
        lets = "\n".join(f"let {k} = {e}" for k, e in f.SAVE.items())
        ctl = (f".control\nset filetype=binary\noption numdgt=7\ntran 100n {f.T_END}u 0 200n\n"
               f"write {acc} " + " ".join(f"v({n})" for n in wanted(deck)) + "\n"
               f"linearize\n{lets}\nwrite {raw} {' '.join(f.SAVE)}\n.endc\n.end\n")
        (pathlib.Path(td) / "deck.cir").write_text(text + "\n" + ctl)
        t0 = time.time()
        r = subprocess.run(["ngspice", "-b", "deck.cir"], capture_output=True, text=True, timeout=1200, cwd=td)
        if not raw.exists() or not acc.exists():
            raise RuntimeError("ngspice failed\n" + (r.stdout + r.stderr)[-2000:])
        d, a = f.read_raw(raw), f.read_raw(acc)
    d["_runtime_s"] = time.time() - t0
    return d, a


def detect(deck, d):
    """State changes with no cause at the part's pins, and clock edges the latch did not take. -> [(what, t0, t1)]"""
    t, P, flags, early = d["time"], params(deck), [], 0

    def V(node):
        return 0.0 if node == "0" else d[node.lower()]

    def check(name, state, rise, fall):
        nonlocal early
        b = state > 0.5
        for j in np.nonzero(b[1:] != b[:-1])[0] + 1:
            lo = min(int(np.searchsorted(t, t[j] - LOOK)), j - 1)
            cause = rise if b[j] else fall
            if cause[lo:j + 1].any():
                continue
            if cause[j:int(np.searchsorted(t, t[j] + AHEAD)) + 1].any():
                early += 1
                continue
            flags.append((f"{name} {'set' if b[j] else 'cleared'} with no cause at its pins", float(t[j - 1]), float(t[j])))

    for ref, (sub, pin, par) in instances(deck).items():
        x = f"x{ref.lower()}."
        vss = V(pin["vss"])
        if sub == "ucc":
            vdd = V(pin["vdd"]) - vss
            for st, p in (("hpm", "inp"), ("hnm", "inn")):
                check(f"{ref} {p} hysteresis", d[x + st], V(pin[p]) - vss > P["uvh"], V(pin[p]) - vss < P["uvl"])
            check(f"{ref} UVLO", d[x + "uvm"], vdd > 4.2, vdd < 3.9)
            continue
        vdd = V(pin["vcc"]) - vss
        thr = P["vth"] * vdd / 3.3
        vp, vn, up = 1.6 / 1.5 * thr, 0.9 / 1.5 * thr, vdd >= 1.0
        if sub == "lvc175":
            hc, hd = V(pin["clr"]) - vss > thr, V(pin["d"]) - vss > thr
            ckl = d[x + "ckl"] > 0.5
            edge = ckl & (d[x + "ckd"] < 0.5)
            sm = d[x + "sm"]
            check(f"{ref} latch", sm, up & hc & edge & hd, up & (~hc | (edge & ~hd)))
            for j in np.nonzero(ckl[1:] & ~ckl[:-1])[0] + 1:       # clock rose: with D and CLR high the latch must set
                hi = min(int(np.searchsorted(t, t[j] + 20e-9)), len(t) - 1)
                if (up & hc & hd)[j - 1:hi + 1].all() and not (sm[j:hi + 1] > 0.5).any():
                    flags.append((f"{ref} latch missed a clock edge", float(t[j - 1]), float(t[j])))
        elif sub == "lvc3g14":
            for n in "123":
                a = V(pin["a" + n]) - vss
                check(f"{ref} Schmitt input {n}", d[x + "hm" + n], a < vn, a > vp)
        elif sub == "lvc123":
            for st in "ab":
                a = V(pin[st]) - vss
                check(f"{ref} input {st.upper()}", d[x + st + "m"], a > vp, a < vn)
            clm, trg = d[x + "clm"] > 0.5, d[x + "trigd"] > 0.5
            done = (V(pin["rcx"]) - vss) > vdd * (1 - math.exp(-float(par["k"])))
            check(f"{ref} timer", d[x + "qm"], up & clm & trg, ~up | ~clm | (~trg & done))
            # a trigger edge (A falling, B rising or CLR rising, with the other two enabling) must open the window
            am, bm = d[x + "am"] > 0.5, d[x + "bm"] > 0.5
            edge = ((am[:-1] & ~am[1:] & bm[1:] & clm[1:]) | (~bm[:-1] & bm[1:] & ~am[1:] & clm[1:])
                    | (~clm[:-1] & clm[1:] & bm[1:] & ~am[1:])) & np.broadcast_to(up, t.shape)[1:]
            for j in np.nonzero(edge)[0] + 1:
                hi = min(int(np.searchsorted(t, t[j] + float(par["tdis"]) + 20e-9)), len(t) - 1)
                if not trg[j - 1:hi + 1].any():
                    flags.append((f"{ref} timer missed a trigger edge", float(t[j - 1]), float(t[j])))
    return sorted(flags, key=lambda z: z[1]), early


def windows_for(flags, old):
    w = list(old) + [(a - 150e-9, b + 250e-9) for _, a, b in flags]
    w.sort()
    out = []
    for a, b in w:
        a = max(a, 1e-9)
        if out and a <= out[-1][1] + 2e-9:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def run_deck(fault, pull=None, var="", keep_deck=False, **kw):
    """Stands in for faults.run_deck: the same deck, checked, and repeated with finer steps where the check fails."""
    deck = f.build(fault, pull, **kw)
    win, first, hist = [], None, []
    for k in range(MAX_TRIES):
        d, acc = simulate(deck, win)
        flags, early = detect(deck, acc)
        hist.append(len(flags))
        if k == 0:
            first = (d, flags, early)
        if not flags:
            break
        win = windows_for(flags, win)
        if sum(b - a for a, b in win) > 150e-6:         # a run that keeps tripping (an oscillating fault): stop refining
            break
    entry = dict(run=f.fault_id(fault, pull, var), events_per_try=hist, left=len(flags), early_changes=first[2])
    if first[1]:
        entry["first_events"] = [dict(what=w, t_us=round(a * 1e6, 3), step_ns=round((b - a) * 1e9, 1)) for w, a, b in first[1][:12]]
        if NOM is not None:
            c0, v0, _ = f.classify(f.evaluate(first[0]), NOM)
            c1, v1, _ = f.classify(f.evaluate(d), NOM)
            entry["as_the_study_ran_it"] = dict(cls=c0, hazards="".join(k for k in "abcde" if v0[k]))
            entry["with_fine_steps"] = dict(cls=c1, hazards="".join(k for k in "abcde" if v1[k]))
    LOG.append(entry)
    if first[1] and os.environ.get("NUMERICS_LOG"):
        with open(os.environ["NUMERICS_LOG"], "a") as fh:
            fh.write(json.dumps(entry, default=float) + "\n")
    return d


NOM = None


def attach(fmod):
    """Put the checked run_deck in place of the study's own."""
    global f
    f = fmod
    fmod.run_deck = run_deck


def study(rev_a):
    """Import the study's faults module (round 3's, or the ordered board's own) and put the checked run_deck in it."""
    from scratch import load
    if rev_a:                                # faults.py as it is, from the scratch copy, without round 3's parts
        root = pathlib.Path(os.environ.get("GATE_SCRATCH") or (pathlib.Path(tempfile.gettempdir()) / "gate-review-r3"))
        if not (root / "sim" / "spice" / "faults.py").exists():
            load(root)
            for m in [k for k in sys.modules if k in ("faults", "faults_a1", "circuit_a1")]:
                del sys.modules[m]
        sys.path.insert(0, str(root / "sim" / "spice"))
        import faults
        attach(faults)
    else:
        attach(load()[0])


def _init(nom_path, rev_a):
    """Pool workers start as fresh interpreters (forkserver), so each one sets itself up."""
    global NOM
    if f is None:
        study(rev_a)
    NOM = json.loads(pathlib.Path(nom_path).read_text())


def job(x):
    LOG.clear()
    try:
        s = f.summarize(x, f.run_fault(x, NOM))
    except Exception as e:                    # noqa: BLE001
        return x["id"], dict(error=str(e)[-300:], runs=list(LOG))
    return x["id"], dict(cls=s["cls"], worst=s["worst_case"], props=[p for p, v in s["props"].items() if v], runs=list(LOG))


def unique_sims():
    F = f.fault_list()
    todo = [x for x in F if "estimate" not in x and not x.get("supply")]
    groups = {}
    for x in todo:
        k = tuple(sorted(f.nodename(*s.split(":")) for s in (x["a"], x["b"]))) if x["kind"] == "short" else x["id"]
        groups.setdefault(k, []).append(x)
    return groups


def study_rows():
    if REV_A:
        J = json.loads((SC / "sim" / "spice" / "out" / "faults.json").read_text())
        rows = J["faults"] if isinstance(J, dict) and "faults" in J else J
        return {r["id"]: dict(cls=r.get("cls"), worst=r.get("worst_case", r.get("worst")),
                              props=[p for p, v in (r.get("props") or {}).items() if v]) for r in rows if isinstance(r, dict) and "id" in r}
    return {json.loads(l)["id"]: json.loads(l) for l in (SC / "study-rev-a1" / "round3" / "faults.jsonl").open()}


if __name__ == "__main__":
    t_start = time.time()
    study(REV_A)
    nom_d = run_deck(None)
    nom = f.evaluate(nom_d)
    nom_path = pathlib.Path(tempfile.gettempdir()) / f"numerics_nom_{os.getpid()}.json"
    nom_path.write_text(json.dumps(nom, default=float))
    _init(nom_path, REV_A)
    print("no fault:", {k: nom[k] for k in "abcde"}, "on", nom["on_fraction"], "events per try", LOG[-1]["events_per_try"], flush=True)
    nominal_log = dict(LOG[-1])
    if [a for a in sys.argv[1:] if "," in a]:
        p = [a for a in sys.argv[1:] if "," in a][0].split(",")
        x = dict(id="one", kind="short", a=p[1], b=p[2]) if p[0] == "short" else dict(id="one", kind="open", pin=p[1])
        print(json.dumps(job(x)[1], indent=1, default=float))
        sys.exit(0)
    groups = {k: v for k, v in unique_sims().items() if v[0]["id"] not in SKIP}
    sims = [v[0] for v in groups.values()]
    print(len(sims), "decks to check", flush=True)
    res = {}
    with multiprocessing.Pool(4, initializer=_init, initargs=(nom_path, REV_A)) as pool:
        for n, (fid, r) in enumerate(pool.imap_unordered(job, sims, chunksize=1)):
            res[fid] = r
            ev = [q for q in r.get("runs", []) if q["events_per_try"][0]]
            if ev or "error" in r:
                print(n + 1, fid, r.get("cls"), r.get("worst"), "".join(r.get("props", [])), "|",
                      [(q["run"], q["events_per_try"], q.get("as_the_study_ran_it"), q.get("with_fine_steps")) for q in ev], r.get("error", ""), flush=True)
            elif (n + 1) % 25 == 0:
                print(n + 1, "done,", round(time.time() - t_start), "s", flush=True)
    study = study_rows()
    changed, differs_anyway, affected = [], [], []
    for k, members in groups.items():
        r = res[members[0]["id"]]
        if "error" in r:
            continue
        had = any(q["events_per_try"][0] for q in r["runs"])
        if had:
            affected.append(members[0]["id"])
        for m in members:
            s = study.get(m["id"])
            if s is None:
                continue
            same = (s["cls"], s["worst"], sorted(s["props"])) == (r["cls"], r["worst"], sorted(r["props"]))
            if not same:
                (changed if had else differs_anyway).append(dict(
                    id=m["id"], study=dict(cls=s["cls"], worst=s["worst"], props="".join(sorted(s["props"]))),
                    checked=dict(cls=r["cls"], worst=r["worst"], props="".join(sorted(r["props"])))))
    out = dict(
        about=("The ordered board's" if REV_A else "Round 3's") + " single-fault decks rerun unchanged, with every "
              "latch, Schmitt and timer state change checked "
              "against the part's own pins at each accepted time point, and 1 ns steps forced where the check failed "
              "(review/gate/numerics.py). A model result, not a measurement.",
        no_fault=nominal_log, decks=len(sims), decks_with_an_unexplained_state_change=len(affected),
        decks_still_with_one_after_fine_steps=[k for k, r in res.items() if any(q["left"] for q in r.get("runs", []))],
        errors={k: r["error"] for k, r in res.items() if "error" in r},
        verdict_changed_with_fine_steps=changed, verdict_differs_from_the_study_with_no_event=differs_anyway,
        affected={k: res[k] for k in affected})
    name = "numerics_rev_a.json" if REV_A else "numerics.json"
    (HERE / "out" / name).write_text(json.dumps(out, indent=1, default=float) + "\n")
    print("decks", len(sims), "with events", len(affected), "verdicts changed", len(changed), "differ with no event", len(differs_anyway),
          "errors", len(out["errors"]), round(time.time() - t_start), "s")
    for c in changed:
        print("  changed:", c)
