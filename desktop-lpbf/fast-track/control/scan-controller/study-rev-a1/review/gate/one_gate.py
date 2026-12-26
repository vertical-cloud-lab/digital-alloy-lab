"""The "one more gate" circuit in SPICE, beside round 3, on round 3's own deck (PR 653, item 7).

    python3 one_gate.py         # writes out/one_gate.json

One-gate = round 3 without U58, U60, U61 and their resistors: U59 takes PERMIT from U56, so channel B is
GATE_REQ AND ARM AND PERMIT into U21. The same faults are run on both circuits to see what the three extra ICs buy.
The scratch copy is built the way check_fixes.py builds its own; nothing in round3/ is edited.
"""
import importlib
import json
import multiprocessing
import os
import pathlib
import shutil
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
SC = HERE.parents[2]
DROP = ["U58", "U60", "U61", "C73", "C74", "C77", "R79", "R80", "R83", "R84"]

FAULTS = {  # name: (fault through faults.py, pull, extra bridge or None)
    "none": (None, None, None),
    "U57 pins 4-5 (channel A's output to +3V3)": (("short", "U57:4", "U57:5"), None, None),
    "U59 pins 4-5 (channel B's output to +3V3)": (("short", "U59:4", "U59:5"), None, None),
    "U20 pins 5-6 (channel A's isolator output to GND_L)": (("short", "U20:6", "U20:5"), None, None),
    "U21 pins 5-6 (channel B's isolator output to GND_L)": (("short", "U21:6", "U21:5"), None, None),
    "U13 pins 4-5 (GATE_DRV to +3V3)": (("short", "U13:4", "U13:5"), None, None),
    "U57 pins 4-5 and U59 pins 4-5": (("short", "U57:4", "U57:5"), None, ("U59:4", "U59:5")),
    "U56 pins 4-5 (PERMIT to +3V3)": (("short", "U56:4", "U56:5"), None, None),
    "U55 pins 4-5 (PERMITS_OK to +3V3)": (("short", "U55:4", "U55:5"), None, None),
    "U50 pins 4-5 (P1_OK to +3V3)": (("short", "U50:4", "U50:5"), None, None),
    "U41 pins 3-4 (O2 input shorted)": (("short", "U41:4", "U41:3"), None, None),
    "U51 pins 6-7 (host timer never ends)": (("short", "U51:7", "U51:6"), None, None),
    "U52 pins 6-7 (T_max timer never ends)": (("short", "U52:7", "U52:6"), None, None),
}


def load(variant):
    root = pathlib.Path(tempfile.gettempdir()) / f"gate-review-{variant}"
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    for d in ("kicad", "sim"):
        shutil.copytree(SC / d, root / d)
    shutil.copy(SC / "study-rev-a1" / "round3" / "circuit_a1.py", root / "circuit_a1_orig.py")
    shutil.copy(SC / "study-rev-a1" / "round3" / "faults_a1.py", root / "sim" / "spice" / "faults_a1.py")
    (root / "sim" / "spice" / "out").mkdir(exist_ok=True)
    if variant == "one-gate":
        shim = ("import circuit_a1_orig as _o\nD, P = _o.D, _o.P\n"
                f"DROP = {DROP!r}\n"
                "D.PARTS[:] = [p for p in D.PARTS if p.ref not in DROP]\n"
                "next(p for p in D.PARTS if p.ref == 'U59').pins['6'] = 'PERMIT'\n"
                "NEW_IC = {k: v for k, v in _o.NEW_IC.items() if k not in DROP}\n"
                "NEW_PASSIVE = [r for r in _o.NEW_PASSIVE if r not in DROP]\n")
    else:
        shim = "from circuit_a1_orig import *\nimport circuit_a1_orig as _o\nNEW_IC, NEW_PASSIVE = _o.NEW_IC, _o.NEW_PASSIVE\n"
    (root / "circuit_a1.py").write_text(shim)
    sys.path[:0] = [str(root / "sim" / "spice"), str(root)]
    argv, sys.argv = sys.argv, ["x"]
    A = importlib.import_module("faults_a1")
    sys.argv = argv
    if os.environ.get("GATE_CHECK"):          # numerics.py: check every state change, finer steps where one fails
        import numerics
        numerics.attach(A.f)
    return A.f


def worker(args):
    """One fault on one circuit. Each circuit variant runs in its own process (run_variant), one deck at a time."""
    variant, name = args
    f = load_cached(variant)
    fault, pull, extra = FAULTS[name]
    build = f._orig_build
    lines = [] if extra is None else [f"RFAULT2 {f.nodename(*extra[0].split(':'))} {f.nodename(*extra[1].split(':'))} 10m"]
    # the one-gate circuit has no U61, so its latch start-up line goes
    strip = " v(xu61.sm)=1" if variant == "one-gate" else "\x00"
    f.build = lambda *a, **k: build(*a, **k).replace(strip, "") + "\n" + "\n".join(lines)
    r = f.evaluate(f.run_deck(fault, pull))
    nom = NOM[variant]
    if fault is None:
        verdict = "no fault"
    else:
        verdict = f.classify(r, nom)[0]
    return variant, name, dict(verdict=verdict, hazards="".join(k for k in "abcde" if r[k] > 1.0),
                               us={k: round(r[k], 1) for k in "abcde"}, requested_gate_delivered=round(r["on_fraction"], 3))


_F, NOM = {}, {}


def load_cached(variant):
    return _F[variant]


def run_variant(variant):
    """Runs in its own process: the scratch modules of the two variants have the same names."""
    f = load(variant)
    f._orig_build = f.build
    _F[variant] = f
    strip = " v(xu61.sm)=1" if variant == "one-gate" else "\x00"
    f.build = lambda *a, **k: f._orig_build(*a, **k).replace(strip, "")
    NOM[variant] = f.evaluate(f.run_deck(None))
    out = {}
    for name in FAULTS:
        _, _, r = worker((variant, name))
        out[name] = r
        print(variant, "|", name, "|", r, flush=True)
    return variant, out


if __name__ == "__main__":
    with multiprocessing.Pool(2) as pool:
        res = dict(pool.map(run_variant, ["round3", "one-gate"], chunksize=1))
    rows = [dict(fault=name, round3=res["round3"][name], one_gate=res["one-gate"][name]) for name in FAULTS]
    (HERE / "out" / "one_gate.json").write_text(json.dumps(dict(
        about="Round 3 and the one-gate circuit on round 3's own deck (review/gate/one_gate.py). Simulated. Verdicts "
              "are faults.py's: latent = no hazard and nothing shows; dangerous = a hazard with nothing else needed.",
        dropped_for_one_gate=DROP, rows=rows), indent=1) + "\n")
