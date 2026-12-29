"""Second way for the logic model (cutsets.py), using round 3's own SPICE deck (PR 653, items 2 and 6).

    python3 pairs.py            # writes out/pairs.json

1. Compares the model's verdict on single faults with round 3's own SPICE results (round3/faults.jsonl).
2. Runs chosen two-fault combinations through round 3's deck: the first fault through faults.py, the second as an
   extra 10 mohm bridge.
3. Pico pins 10-11 bridged (XY_STATUS onto GATE_REQ) with the status line toggling, which faults.py holds high,
   for several strengths of the Pico pad and of the isolator that drives XY_STATUS.

Hazards as in faults.py: a = gate on with no request, b = with a permit missing, c = past T_max, d = with frames or
heartbeat stopped, e = with no RESET. Times are simulated microseconds on faults.py's scaled clock.
"""
import json
import multiprocessing
import pathlib

from scratch import load

HERE = pathlib.Path(__file__).resolve().parent
f, A = load()
_build = f.build
STATE = dict(extra=[], sub={})


def build(*a, **k):
    d = _build(*a, **k)
    for old, new in STATE["sub"].items():
        assert old in d, old
        d = d.replace(old, new)
    return d + "\n" + "\n".join(STATE["extra"])


f.build = build


def bridge(a, b, n=2):
    return f"RFAULT{n} {f.nodename(*a.split(':'))} {f.nodename(*b.split(':'))} 10m"


def run(first, pull=None, extra=(), sub=None):
    """One deck with extra lines. Not thread-safe (STATE is a module global): call from one thread per process."""
    STATE.update(extra=list(extra), sub=dict(sub or {}))
    deck_fault = None if first is None else tuple(first)
    r = f.evaluate(f.run_deck(deck_fault, pull))
    STATE.update(extra=[], sub={})
    return r


# model fault -> the solder fault in round3/faults.jsonl that causes it, and what the model says about it
CROSS = {
    "GATE_FINAL stuck high": ("short_U57-5_U57-4", "hidden"), "GATE_B stuck high": ("short_U59-4_U59-5", "hidden"),
    "NGATE stuck low": ("short_U20-6_U20-5", "hidden"), "NARM stuck low": ("short_U21-6_U21-5", "hidden"),
    "NARM stuck low (Q2 1-2)": ("short_Q2-1_Q2-2", "hidden"), "ARM_L stuck high (Q2 drain open)": ("open_Q2-3", "hidden"),
    "ARM_L stuck high (Q2 source open)": ("open_Q2-2", "hidden"), "pin Q2.1 reads low": ("open_Q2-1", "hidden"),
    "ARM_L stuck high (R32 open)": ("open_R32-1", "hidden"), "PERMIT stuck high": ("short_U57-6_U57-5", "hidden"),
    "PERMIT_B stuck high": ("short_U61-4_U61-5", "hidden"), "PERMIT_B stuck high (U59 5-6)": ("short_U59-5_U59-6", "hidden"),
    "PERMITS_B stuck high": ("short_U58-4_U58-5", "hidden"), "PERMITS_B stuck high (U61 5-6)": ("short_U61-5_U61-6", "hidden"),
    "P1_OK_B stuck high": ("short_U60-4_U60-5", "hidden"), "NFAULT stuck high": ("short_U58-5_U58-6", "dangerous e"),
    "IN1 stuck low": ("short_U41-4_U41-3", "dangerous be"), "IN2 stuck low": ("short_U42-4_U42-3", "dangerous be"),
    "P2_OK stuck high": ("short_U51-7_U51-6", "dangerous be"), "T_max timer never runs out": ("short_U52-7_U52-6", "dangerous ce"),
    "T_max timer never runs out (JP2)": ("short_JP2-1_JP2-2", "dangerous ce"),
    "pin U59.1 reads high": ("open_U59-1", "hidden"), "pin U59.6 reads high": ("open_U59-6", "hidden"),
    "pin U58.1 reads high": ("open_U58-1", "hidden"), "pin U61.6 reads high": ("open_U61-6", "hidden"),
    "pin U60.1 reads low": ("open_U60-1", "hidden"), "GATE_REQ stuck high": ("short_A1-11_A1-12", "dangerous a"),
}

PAIRS = {  # name: (first fault through faults.py, pull for an open, [bridges added]); expectation from the model
    "U57 4-5 + U59 4-5 (both channel outputs to +3V3)": (("short", "U57:4", "U57:5"), None, [("U59:4", "U59:5")], "abcde"),
    "U20 5-6 + U21 5-6 (both isolator outputs to GND_L)": (("short", "U20:6", "U20:5"), None, [("U21:6", "U21:5")], "abcde"),
    "U57 4-5 + Q2 drain open": (("open", "Q2:3"), "up", [("U57:4", "U57:5")], "abcde"),
    "U20 5-6 + U59 4-5": (("short", "U20:6", "U20:5"), None, [("U59:4", "U59:5")], "abcde"),
    "U56 4-5 + U61 4-5 (both latch outputs to +3V3)": (("short", "U56:4", "U56:5"), None, [("U61:4", "U61:5")], "be"),
    "U55 4-5 + U58 4-5 (both permit ANDs to +3V3)": (("short", "U55:4", "U55:5"), None, [("U58:4", "U58:5")], "be"),
    "U50 4-5 + U60 4-5 (both O2/valve NORs to +3V3)": (("short", "U50:4", "U50:5"), None, [("U60:4", "U60:5")], "b"),
}


def crosscheck():
    rows = {json.loads(l)["id"]: json.loads(l) for l in (HERE.parents[1] / "round3" / "faults.jsonl").open()}
    out, agree = [], 0
    for model_fault, (sid, verdict) in CROSS.items():
        r = rows.get(sid)
        if r is None:
            out.append(dict(model_fault=model_fault, solder_fault=sid, model=verdict, spice="not in faults.jsonl")); continue
        spice_says = r["worst"] + (" " + "".join(r["props"]) if r["props"] else "")
        if verdict == "hidden":
            ok = r["worst"] == "latent"
        else:
            ok = r["worst"] in ("dangerous", "degraded") and set(verdict.split()[1]) & set(r["props"])
        agree += bool(ok)
        out.append(dict(model_fault=model_fault, solder_fault=sid, model=verdict, spice=spice_says, agree=bool(ok)))
    return dict(compared=len(out), agree=agree, rows=out)


def pair_job(name):
    first, pull, bridges, expect = PAIRS[name]
    r = run(first, pull, extra=[bridge(a, b, n=i + 2) for i, (a, b) in enumerate(bridges)])
    got = "".join(k for k in "abcde" if r[k] > 1.0)
    return name, dict(model_expects=expect, spice_hazards=got, us={k: round(r[k], 1) for k in "abcde"},
                      on_fraction=round(r["on_fraction"], 3), agree=set(expect) <= set(got))


def status_job(args):
    name, rstat, rlo, rhi = args
    f.RP_RLO, f.RP_RHI = rlo, rhi           # read by pico_lines when the deck is built
    sub = {"VSTAT nstat 0 3.3": "VSTAT nstat 0 PULSE(0 3.3 0 2n 2n 2u 4u)", "RSTAT nstat n_XY_STATUS 100": f"RSTAT nstat n_XY_STATUS {rstat:g}"}
    r = run(("short", "A1:10", "A1:11"), sub=sub)
    low = 3.3 * rlo / (rlo + rstat)          # the Pico holding the request low against the status driver's high
    note = {}
    if abs(low - 1.5) < 0.1:                 # 1.5 V is where the deck's gates switch
        note = dict(note="The level sits on the deck's 1.5 V input threshold, so the simulated on-time depends on the "
                         "solver's steps and is not reliable: with numerics.py's check on, the T_max timer model "
                         "still loses state here with 1 ns steps, and the on-time comes out different. What stands "
                         "is the level, which is not a valid low (0.8 V maximum).")
    return name, dict(status_source_ohm=rstat, pico_low_ohm=rlo, pico_high_ohm=rhi,
                      request_low_level_V=round(low, 2),
                      hazards="".join(k for k in "abcde" if r[k] > 1.0), us={k: round(r[k], 1) for k in "abcde"},
                      on_fraction=round(r["on_fraction"], 3), **note)


if __name__ == "__main__":
    out = dict(about="SPICE checks of the logic model (review/gate/pairs.py), on round 3's own deck. A model result, "
                     "not a measurement.")
    out["single faults: model against round3/faults.jsonl"] = crosscheck()
    print("crosscheck:", out["single faults: model against round3/faults.jsonl"]["agree"], "of",
          out["single faults: model against round3/faults.jsonl"]["compared"], flush=True)
    for r in out["single faults: model against round3/faults.jsonl"]["rows"]:
        if not r.get("agree"):
            print("   differs:", r, flush=True)
    nom = f.evaluate(f.run_deck(None))
    out["no fault"] = {k: round(nom[k], 1) for k in "abcde"}
    # separate processes, not threads: STATE (the extra netlist lines) is a module global, and threads would share it
    with multiprocessing.Pool(4) as pool:
        out["pairs"] = dict(pool.map(pair_job, list(PAIRS), chunksize=1))
    for k, v in out["pairs"].items():
        print(k, v, flush=True)
    # Pico pins 10-11 with a live status line. Sequential: the pad strengths are module globals.
    cases = [("as faults.py: status held high", None, 125.0, 155.0)]
    res = {}
    f.RP_RLO, f.RP_RHI = 125.0, 155.0
    r0 = run(("short", "A1:10", "A1:11"))
    res["status held high, 100 ohm, Pico pad at its 4 mA limits (as faults.py)"] = dict(
        hazards="".join(k for k in "abcde" if r0[k] > 1.0), us={k: round(r0[k], 1) for k in "abcde"},
        on_fraction=round(r0["on_fraction"], 3))
    for name, rstat, rlo, rhi in (
            ("status toggling, 100 ohm, Pico pad at its 4 mA limits", 100, 125.0, 155.0),
            ("status toggling, 50 ohm, Pico pad at its 4 mA limits", 50, 125.0, 155.0),
            ("status toggling, 50 ohm, Pico pad typical at 4 mA (30 / 45 ohm)", 50, 30.0, 45.0),
            ("status toggling, 50 ohm, Pico pad at its 12 mA limits (42 / 57 ohm)", 50, 42.0, 57.0),
            ("status toggling, 50 ohm, Pico pad typical at 12 mA (16 / 22 ohm)", 50, 16.0, 22.0),
            ("status toggling, 25 ohm, Pico pad typical at 12 mA (16 / 22 ohm)", 25, 16.0, 22.0)):
        k, v = status_job((name, rstat, rlo, rhi))
        res[k] = v
        print(k, v, flush=True)
    f.RP_RLO, f.RP_RHI = 125.0, 155.0
    out["Pico pins 10-11 bridged"] = res
    (HERE / "out" / "pairs.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
