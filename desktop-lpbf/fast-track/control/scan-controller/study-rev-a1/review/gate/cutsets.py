"""Logic-level model of the gate chain: every single fault and every pair, checked against every input sequence.

A second method, independent of the ngspice fault study (faults_a1.py). The chain is written as Boolean gates from
kicad/design.py and round3/circuit_a1.py; the timers are abstracted (a watchdog output is "alive" or not, the T_max
window expires in a step marked `held`). A fault is a net stuck at 0 or 1, one input pin stuck at 0 or 1 (an open pin
can read either way), two neighboring pins bridged (wired-AND and wired-OR both tried), or a timer that never runs out.
A bridge is tried both ways because the model has no drive strengths: SPICE with real output resistances can be
kinder (round 3's study rates U13 pins 1-2 fail-safe, where "high wins" here defeats the watchdogs). A bridge that
closes a feedback loop keeps the state it had in the step before, and both starting states are tried.

For each fault set the model explores every reachable state under all 256 input vectors (bit-parallel) next to the
fault-free machine, and reports
  a  gate on with GATE_REQ low            b  gate on with O2, valve or host missing
  c  gate on past T_max                   d  gate on with frames or heartbeat stopped
  e  gate on with no RESET since the last drop
and what an observer sees differ from the fault-free board: the gate itself, or only what the Pico can read back.

  python3 cutsets.py            # -> out/cutsets.json and a summary on stdout

This is a model: no voltages, no timing races, no analog levels. It finds which combinations matter; the ngspice runs
(pairs.py) then check chosen ones.
"""
import itertools, json, pathlib, sys, time
from multiprocessing import Pool

HERE = pathlib.Path(__file__).resolve().parent
ENV = ["greq", "hb", "sync", "o2", "valve", "host", "held", "reset", "greqb"]
NV = 1 << len(ENV)
ALL = (1 << NV) - 1
EV = {}                                   # env name -> NV-bit mask (bit i = value of that input in vector i)
for k, name in enumerate(ENV):
    m = 0
    for i in range(NV):
        if (i >> k) & 1:
            m |= 1 << i
    EV[name] = m


def circuit(variant):
    """Gates in evaluation order: (net, op, [(pin, source net)]). op: and, nor, not, buf. Latches and U52 are special."""
    G = [("GATE_REQ", "env", "greq"), ("SYNC_OK", "env", "sync"), ("HB_OK", "env", "hb"), ("P2_OK", "env", "host"),
         ("IN1", "envn", "o2"), ("IN2", "envn", "valve"), ("BTN", "env", "reset"),
         ("ARM", "and", [("U11.1", "SYNC_OK"), ("U11.2", "HB_OK")])]
    split = variant.endswith("-split")       # each channel asked for by its own Pico pin
    base = variant.replace("-split", "")
    r3 = base == "round3"
    two = base in ("round3", "one-gate")
    if split:
        G.append(("GATE_REQ_B", "env", "greqb"))
    rb = "GATE_REQ_B" if split else "GATE_REQ"
    G += [("GREQ_A", "buf", [("R70", "GATE_REQ")])] if two else [("GREQ_A", "buf", [("net", "GATE_REQ")])]
    G += [("GATE_DRV", "and", [("U13.1", "GREQ_A"), ("U13.2", "ARM")]),
          ("DWELL_WIN", "u52", [("U52.2", "GATE_DRV"), ("U52.3", "GATE_DRV")]),
          ("NDWELL", "not", [("U53.1", "DWELL_WIN")]),
          ("FAULT_RAW", "and", [("U54.1", "GATE_DRV"), ("U54.2", "NDWELL")]),
          ("FAULT_F", "buf", [("R62", "FAULT_RAW")]),
          ("NFAULT", "not", [("U53.6", "FAULT_F")])]
    if r3:
        G += [("IN1_A", "buf", [("R77", "IN1")]), ("IN2_A", "buf", [("R78", "IN2")]),
              ("IN1_B", "buf", [("R79", "IN1")]), ("IN2_B", "buf", [("R80", "IN2")]),
              ("P1_OK", "nor", [("U50.1", "IN1_A"), ("U50.2", "IN2_A")]),
              ("P1_OK_B", "nor", [("U60.1", "IN1_B"), ("U60.2", "IN2_B")])]
    else:
        G += [("P1_OK", "nor", [("U50.1", "IN1"), ("U50.2", "IN2")])]
    G += [("PERMITS_OK", "and", [("U55.1", "P1_OK"), ("U55.3", "P2_OK"), ("U55.6", "NFAULT")]),
          ("PERMIT", "latch", [("U56.1", "BTN"), ("U56.3", "PERMITS_OK"), ("U56.6", "PERMITS_OK")], "LA")]
    if r3:
        G += [("PERMITS_B", "and", [("U58.1", "P1_OK_B"), ("U58.3", "P2_OK"), ("U58.6", "NFAULT")]),
              ("PERMIT_B", "latch", [("U61.1", "BTN"), ("U61.3", "PERMITS_B"), ("U61.6", "PERMITS_B")], "LB")]
    G += [("GATE_FINAL", "and", [("U57.1", "GATE_DRV"), ("U57.3", "DWELL_WIN"), ("U57.6", "PERMIT")])]
    if r3:
        G += [("GREQ_B", "buf", [("R71", rb)]),
              ("GATE_B", "and", [("U59.1", "GREQ_B"), ("U59.3", "ARM"), ("U59.6", "PERMIT_B")])]
    elif base == "one-gate":             # spec.md's first bullet: one more 74LVC1G11 = GATE_REQ AND ARM AND PERMIT
        G += [("GREQ_B", "buf", [("R71", rb)]),
              ("GATE_B", "and", [("U59.1", "GREQ_B"), ("U59.3", "ARM"), ("U59.6", "PERMIT")])]
    else:                                 # rev A and round 2: U21 carries ARM
        G += [("GATE_B", "buf", [("R13", "ARM")])]
    G += [("NGATE", "not", [("U20.2", "GATE_FINAL")]), ("NARM", "not", [("U21.2", "GATE_B")]),
          ("ARM_L", "not", [("Q2.1", "NARM")]),
          ("NGATE_N", "not", [("U27.4", "NGATE")]),
          ("OUT", "and", [("U27.3", "ARM_L"), ("U27.4n", "NGATE_N")])]
    return G


# what the Pico can read on each board: rev A's read-backs, the planned GP6 gate read-back, and a fuller set
READ_NOW = ["PERMIT", "P2_OK", "ARM", "IN1", "IN2"]
READ_PLANNED = READ_NOW + ["GATE_FINAL"]
READ_FULL = READ_PLANNED + ["PERMIT_B", "GATE_B", "OUT", "P1_OK", "P1_OK_B"]


class Machine:
    def __init__(self, variant, faults=()):
        self.G = circuit(variant)
        self.nets = [g[0] for g in self.G]
        self.stuck = {}; self.pin = {}; self.bridge = []; self.special = set()
        for f in faults:
            if f[0] == "net": self.stuck[f[1]] = f[2]
            elif f[0] == "pin": self.pin[f[1]] = f[2]
            elif f[0] == "bridge": self.bridge.append(f[1:])
            else: self.special.add(f[1])
        self.has_b = "PERMIT_B" in self.nets

    def keys(self):
        """Names of the state bits: the latches, the T_max window, the previous clocks, and for each bridge what its
        two outputs were driving in the step before (a bridge that closes a feedback loop keeps its previous state)."""
        return ["LA", "LB", "win", "trig", "cLA", "cLB"] + [f"br{k}{x}" for k in range(len(self.bridge)) for x in "ab"]

    def step(self, state):
        """state = (latch A, latch B, window open, previous trigger, previous clock A, previous clock B, and two bits
        per bridge)."""
        la, lb, win, ptrig, pca, pcb = [ALL if x else 0 for x in state[:6]]
        held = EV["held"]
        v, raw, new = {}, {}, {}
        partner, seed = {}, {}
        for k, (a_, b_, mode) in enumerate(self.bridge):
            partner[a_] = (b_, mode); partner[b_] = (a_, mode)
            seed[a_] = ALL if state[6 + 2 * k] else 0
            seed[b_] = ALL if state[7 + 2 * k] else 0
        for _ in range(10):
            before = dict(v)
            for g in self.G:
                net, op = g[0], g[1]
                if op == "env": x = EV[g[2]]
                elif op == "envn": x = ALL ^ EV[g[2]]
                else:
                    ins = []
                    for pin, src in g[2]:
                        y = v.get(src, 0)
                        if pin in self.pin: y = ALL if self.pin[pin] else 0
                        ins.append(y)
                    if op == "and":
                        x = ALL
                        for y in ins: x &= y
                    elif op == "nor":
                        x = 0
                        for y in ins: x |= y
                        x ^= ALL
                    elif op == "not": x = ALL ^ ins[0]
                    elif op == "buf": x = ins[0]
                    elif op == "u52":       # opens on a rising edge of (B and CLR); closes when that falls or T_max runs out
                        trig = ins[0] & ins[1]
                        opened = trig & (win | (ALL ^ ptrig))
                        expire = 0 if "TMAX_DEAD" in self.special else (held & ptrig & trig)
                        x = opened & (ALL ^ expire)
                        new["win"], new["trig"] = x, trig
                    elif op == "latch":     # 74LVC1G175: D on the clock's rising edge, cleared while CLR is low
                        cur, pc = (la, pca) if g[3] == "LA" else (lb, pcb)
                        clk, d, clr = ins
                        edge = ALL if "BTN_AUTO" in self.special else (clk & (ALL ^ pc))
                        x = ((edge & d) | ((ALL ^ edge) & cur)) & clr
                        new[g[3]] = x; new["c" + g[3]] = clk
                if net in self.stuck: x = ALL if self.stuck[net] else 0
                raw[net] = x
                if net in partner:
                    o, mode = partner[net]
                    ro = raw[o] if o in raw else seed[o]      # not worked out yet in this step: what it drove before
                    x = (x & ro) if mode == "and" else (x | ro)
                    v[o] = x
                v[net] = x
            if v == before: break
        for k, (a_, b_, mode) in enumerate(self.bridge):
            new[f"br{k}a"], new[f"br{k}b"] = raw[a_], raw[b_]
        return v, new


def explore(variant, faults, reads=READ_PLANNED, mode="hazard"):
    """Reachability of (faulty machine, fault-free machine, spec) from power-up.
    mode "hazard": every input vector, the two request pins equal (the firmware drives them together).
    mode "ordinary": as hazard, and the gate is asked for only while frames, heartbeat, O2, valve and host are all fine
      and never past T_max (with the gate not asked for, anything may happen).
    mode "test": every input vector, the two request pins independent (a self-test may ask one channel at a time)."""
    F, N = Machine(variant, faults), Machine(variant)
    perm = EV["o2"] & EV["valve"] & EV["host"]
    both = EV["greq"] & EV["greqb"] if variant.endswith("-split") else EV["greq"]
    gd = both & EV["sync"] & EV["hb"]
    fine = perm & EV["sync"] & EV["hb"] & (ALL ^ EV["held"])
    same = ALL ^ (EV["greq"] ^ EV["greqb"])
    allowed = {"hazard": same, "ordinary": same & (((ALL ^ EV["greq"]) & (ALL ^ EV["held"])) | fine), "test": ALL}[mode]
    # the 74LVC1G175 has no power-on reset: start the faulty board's latches both ways (the fault-free one clears at
    # power-up because the host one-shot starts cleared)
    # and a bridge's two outputs may start either way
    KF, KN = F.keys(), N.keys()
    starts = [((a_, b_, 0, 0, 0, 0) + br, (0, 0, 0, 0, 0, 0), 0, 0, 1) for a_ in (0, 1) for b_ in (0, 1)
              for br in itertools.product((0, 1), repeat=len(KF) - 6)]
    seen, todo = set(starts), list(starts)
    haz = set(); diff_out = lost = diff_read = False
    while todo:
        fs, ns, rv, pg, first = todo.pop()
        vf, nf = F.step(fs); vn, nn = N.step(ns)
        rvm, pgm = (ALL if rv else 0), (ALL if pg else 0)
        expired = EV["held"] & pgm & gd
        rv2 = ((EV["reset"] & perm) | rvm) & perm & (ALL ^ expired)
        want = gd & perm & rv2 & (ALL ^ expired)
        on = vf["OUT"]
        valid = allowed if not first else allowed & (ALL ^ EV["host"]) & (ALL ^ EV["held"])
        valid &= (ALL ^ EV["held"]) | (pgm & gd)          # `held` only means something while the gate has stayed asked for
        bad = on & (ALL ^ want) & valid
        if bad:
            if bad & (ALL ^ both): haz.add("a")
            b2 = bad & both
            if b2 & (ALL ^ (EV["sync"] & EV["hb"])): haz.add("d")
            b3 = b2 & EV["sync"] & EV["hb"]
            if b3 & (ALL ^ perm): haz.add("b")
            b4 = b3 & perm
            if b4 & expired: haz.add("c")
            if b4 & (ALL ^ expired): haz.add("e")
        if (ALL ^ on) & vn["OUT"] & valid: lost = True
        if (on ^ vn["OUT"]) & valid: diff_out = True
        for r in reads:
            if r in vf and (vf[r] ^ vn[r]) & valid: diff_read = True
        v, i = valid, 0
        while v:
            if v & 1:
                bit = 1 << i
                nfs = tuple(1 if nf.get(k, 0) & bit else 0 for k in KF)
                nns = tuple(1 if nn.get(k, 0) & bit else 0 for k in KN)
                st = (nfs, nns, 1 if rv2 & bit else 0, 1 if gd & bit else 0, 0)
                if st not in seen:
                    seen.add(st); todo.append(st)
            v >>= 1; i += 1
    return dict(haz="".join(sorted(haz)), gate_differs=diff_out, gate_lost=lost, readback_differs=diff_read)


def check(variant, faults, reads):
    """hazards; whether ordinary use shows anything at the gate; whether any test could show it on the read-backs."""
    full = explore(variant, faults, reads, "hazard")
    ordi = explore(variant, faults, reads, "ordinary")
    test = explore(variant, faults, reads, "test")
    return dict(haz=full["haz"], shows_in_ordinary_use=ordi["gate_differs"], gate_lost_in_ordinary_use=ordi["gate_lost"],
                a_test_could_see_it_at_the_gate=test["gate_differs"], a_test_could_see_it_on_readbacks=test["readback_differs"])


def universe(variant):
    """Single faults: every net stuck at 0 / 1, every input pin stuck at 0 / 1, bridges between signal pins, dead timers."""
    G = circuit(variant)
    F = []
    for g in G:
        net = g[0]
        if net in ("NGATE_N", "BTN"): continue
        for val in (0, 1):
            F.append(("net", net, val))
        if g[1] in ("and", "nor", "not", "u52", "latch"):
            for pin, src in g[2]:
                if pin.endswith("n"): continue
                for val in (0, 1):
                    F.append(("pin", pin, val))
    nets = {g[0] for g in G}
    # neighboring signal pins: U13 1-2, U11 1-2, U54 1-2, U53 1-2 / 5-6 / 6-7, U50 1-2, U60 1-2
    BR = [("GREQ_A", "ARM"), ("SYNC_OK", "HB_OK"), ("GATE_DRV", "NDWELL"), ("DWELL_WIN", "NFAULT"), ("BTN", "FAULT_F"),
          ("FAULT_F", "NDWELL"), ("IN1_A", "IN2_A"), ("IN1_B", "IN2_B"), ("IN1", "IN2")]
    for a, b in BR:
        if a in nets and b in nets:
            for mode in ("and", "or"):
                F.append(("bridge", a, b, mode))
    F += [("special", "TMAX_DEAD"), ("special", "BTN_AUTO")]
    return F


def name(f):
    if f[0] == "net": return f"{f[1]} stuck {'high' if f[2] else 'low'}"
    if f[0] == "pin": return f"pin {f[1]} reads {'high' if f[2] else 'low'}"
    if f[0] == "bridge": return f"{f[1]}-{f[2]} bridged ({'low wins' if f[3] == 'and' else 'high wins'})"
    return {"TMAX_DEAD": "T_max timer never runs out", "BTN_AUTO": "RESET edge on its own (BTN chatters)"}[f[1]]


# the solder faults behind some model faults (pins 0.35 mm apart on the SOT-23-6 parts, 0.76 mm on the 6N137s)
SOLDER = {"GATE_FINAL stuck high": "U57 pins 4-5 bridged", "PERMIT stuck high": "U56 pins 4-5 or U57 pins 5-6 bridged",
          "PERMITS_OK stuck high": "U55 pins 4-5 or U56 pins 5-6 bridged", "NFAULT stuck high": "U55 pins 5-6 or U58 pins 5-6 bridged",
          "GATE_B stuck high": "U59 pins 4-5 bridged", "PERMIT_B stuck high": "U61 pins 4-5 or U59 pins 5-6 bridged",
          "PERMITS_B stuck high": "U58 pins 4-5 or U61 pins 5-6 bridged", "NGATE stuck low": "U20 pins 5-6 bridged",
          "NARM stuck low": "U21 pins 5-6 or Q2 pins 1-2 bridged", "ARM_L stuck high": "Q2 drain or source open, or R32 open",
          "pin Q2.1 reads low": "Q2 gate open", "pin U27.4 reads low": "U27 pin 4 open, or pins 4-5 bridged",
          "pin U27.3 reads high": "U27 pin 3 open with a leak to +12V_L", "OUT stuck high": "U27 failed with its output high",
          "IN1 stuck low": "U41 pins 3-4 bridged, U41 shorted, or R51 open with a pull-down on the Pico pad",
          "IN2 stuck low": "U42 pins 3-4 bridged, U42 shorted, or R52 open with a pull-down on the Pico pad",
          "P2_OK stuck high": "U51 pins 6-7 bridged, C60 shorted or R60 open (the host timer never runs out)",
          "SYNC_OK stuck high": "U10 pins 6-7 bridged, or its timing parts open or shorted",
          "HB_OK stuck high": "U12 pins 6-7 bridged, or its timing parts open or shorted",
          "T_max timer never runs out": "U52 pins 6-7 bridged, C61 shorted, R61 open or JP2's node leaking to ground",
          "ARM stuck high": "U11 pins 4-5 bridged"}


def _job(args):
    variant, fs, reads = args
    return check(variant, fs, reads)


if __name__ == "__main__":
    t0 = time.time()
    out = dict(about="Logic-level cut sets (review/gate/cutsets.py): a model, not a measurement. Hazards: a = gate on with "
                     "GATE_REQ low, b = with O2, valve or host missing, c = past T_max, d = with frames or heartbeat stopped, "
                     "e = with no RESET since the last drop. Counts depend on how faults are listed (a net stuck high and "
                     "each pin on it reading high count separately); the lists are the result, not the counts.",
               solder_faults=SOLDER, variants={})
    for variant in ("rev-a", "one-gate", "round3", "one-gate-split", "round3-split"):
        nom = check(variant, (), READ_FULL)
        assert not nom["haz"] and not nom["a_test_could_see_it_at_the_gate"] and not nom["shows_in_ordinary_use"], (variant, nom)
        U = universe(variant)
        with Pool(4) as p:
            S1 = dict(zip(U, p.map(_job, [(variant, (f,), READ_PLANNED) for f in U], chunksize=8)))
            S2 = dict(zip(U, p.map(_job, [(variant, (f,), READ_FULL) for f in U], chunksize=8)))
            quiet = [f for f in U if not S1[f]["haz"]]
            jobs = list(itertools.combinations(quiet, 2))
            R = p.map(_job, [(variant, ab, READ_PLANNED) for ab in jobs], chunksize=128)
        res = dict(single_faults=len(U),
                   single_dangerous={name(f): r["haz"] for f, r in S1.items() if r["haz"]},
                   single_fail_safe=[name(f) for f, r in S1.items() if not r["haz"] and r["gate_lost_in_ordinary_use"]],
                   single_hidden_in_ordinary_use=[name(f) for f, r in S1.items() if not r["haz"] and not r["shows_in_ordinary_use"]])
        hidden = [f for f in U if not S1[f]["haz"] and not S1[f]["shows_in_ordinary_use"]]
        res["hidden_and_no_test_can_see_it_with_planned_readbacks"] = [name(f) for f in hidden if not S1[f]["a_test_could_see_it_on_readbacks"]]
        res["hidden_and_no_test_can_see_it_with_fuller_readbacks"] = [name(f) for f in hidden if not S2[f]["a_test_could_see_it_on_readbacks"]]
        res["hidden_and_no_test_can_see_it_even_at_the_gate"] = [name(f) for f in hidden if not S2[f]["a_test_could_see_it_on_readbacks"] and not S1[f]["a_test_could_see_it_at_the_gate"]]
        blind1 = {f for f in hidden if not S1[f]["a_test_could_see_it_on_readbacks"]}
        blind2 = {f for f in hidden if not S2[f]["a_test_could_see_it_on_readbacks"]}
        pairs = {}
        for (a_, b_), r in zip(jobs, R):
            if r["haz"]:
                pairs[f"{name(a_)} + {name(b_)}"] = dict(
                    haz=r["haz"], both_hidden_in_ordinary_use=a_ in hidden and b_ in hidden,
                    both_blind_planned=a_ in blind1 and b_ in blind1, both_blind_fuller=a_ in blind2 and b_ in blind2)
        res["pairs"] = dict(
            tried=len(jobs), dangerous=len(pairs),
            by_hazard={h: sum(h in q["haz"] for q in pairs.values()) for h in "abcde"},
            gate_on_with_no_request=dict(
                all=sum("a" in q["haz"] for q in pairs.values()),
                both_hidden_in_ordinary_use=sum("a" in q["haz"] and q["both_hidden_in_ordinary_use"] for q in pairs.values()),
                both_blind_with_planned_readbacks=sum("a" in q["haz"] and q["both_blind_planned"] for q in pairs.values()),
                both_blind_with_fuller_readbacks=sum("a" in q["haz"] and q["both_blind_fuller"] for q in pairs.values()),
                list_both_blind_with_planned_readbacks=sorted(k for k, q in pairs.items() if "a" in q["haz"] and q["both_blind_planned"])),
            all=pairs)
        out["variants"][variant] = res
        print(variant, "done", round(time.time() - t0), "s:", len(U), "single faults,", len(res["single_dangerous"]), "dangerous alone,",
              len(hidden), "hidden,", len(jobs), "pairs,", len(pairs), "dangerous pairs,", res["pairs"]["gate_on_with_no_request"]["all"], "with 'a'", flush=True)
    (HERE / "out" / "cutsets.json").write_text(json.dumps(out, indent=1) + "\n")
