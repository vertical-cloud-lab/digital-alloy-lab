"""Small ngspice helpers for the gate review (issue 551, PR 653): run a deck, read the binary raw file."""
import pathlib, re, subprocess, tempfile
import numpy as np


def run(deck: str, tran: str, save: dict, timeout=1800, options=""):
    """deck: netlist text without .control; tran: the tran line; save: {name: expression}. Returns {name: array} + time."""
    with tempfile.TemporaryDirectory(prefix="gate_") as td:
        raw = pathlib.Path(td) / "o.raw"
        lets = "\n".join(f"let {k} = {e}" for k, e in save.items())
        text = (deck + f"\n{options}\n.control\nset filetype=binary\n{tran}\n{lets}\nwrite {raw} {' '.join(save)}\n.endc\n.end\n")
        (pathlib.Path(td) / "d.cir").write_text(text)
        r = subprocess.run(["ngspice", "-b", "d.cir"], capture_output=True, text=True, timeout=timeout, cwd=td)
        if not raw.exists():
            raise RuntimeError("ngspice failed:\n" + (r.stdout + r.stderr)[-3000:])
        data = raw.read_bytes()
    i = data.index(b"Binary:\n") + 8
    head = data[:i].decode(errors="replace")
    nv = int(re.search(r"No\. Variables:\s*(\d+)", head).group(1))
    npts = int(re.search(r"No\. Points:\s*(\d+)", head).group(1))
    names = re.findall(r"^\s*\d+\s+(\S+)\s+\S+", head.split("Variables:")[-1], re.M)[:nv]
    arr = np.frombuffer(data[i:i + 8 * nv * npts], dtype=np.float64).reshape(npts, nv)
    return {re.sub(r"^[vi]\((.*)\)$", r"\1", n): arr[:, k] for k, n in enumerate(names)}


def cross(t, y, level, t0=0.0, rising=True):
    """First time after t0 that y crosses level in the given direction (linear interpolation); None if never."""
    m = np.nonzero(t >= t0)[0]
    for k in m[:-1]:
        a, b = y[k], y[k + 1]
        if (rising and a < level <= b) or (not rising and a > level >= b):
            return float(t[k] + (level - a) / (b - a) * (t[k + 1] - t[k])) if b != a else float(t[k])
    return None


def unexplained(d, elements, look=10e-9, ahead=0.0, tol=0.0):
    """For hysteresis elements written as `in > hi ? 1 : (in < lo ? 0 : hold)`, where the hold reads the element's own
    output back through a small RC: count the state changes that have no cause at the input within `look` before.
    The solver can land on the other state when it steps far across an edge elsewhere (see numerics.py).
    With `ahead`, a cause that arrives within that time after the change counts too: on a fast edge the solver can
    switch a comparator a few ns before its input reaches the threshold, which moves an edge and loses no state.
    With `tol`, an input within that many volts of the threshold counts as a cause: on a slow ramp the same thing
    amounts to a threshold that is off by under a millivolt.
    elements: [(state vector, input vector, hi, lo)]. d must hold every accepted time point (no `linearize`)."""
    t, n = d["time"], 0
    for st, vin, hi, lo in elements:
        b = d[st] > 0.5
        for j in np.nonzero(b[1:] != b[:-1])[0] + 1:
            k = min(int(np.searchsorted(t, t[j] - look)), j - 1)
            seg = d[vin][k:max(int(np.searchsorted(t, t[j] + ahead, side="right")), j + 1)]
            if not ((seg > hi - tol).any() if b[j] else (seg < lo + tol).any()):
                n += 1
    return n


def state_changes(d, elements, look=10e-9, ahead=1e-6, tol=0.0):
    """The same test as unexplained(), with the changes sorted. Returns (changes with no cause from `look` before to
    `ahead` after, changes whose cause comes only after, the longest such lead in seconds). The lead is measured to
    the first accepted time point at which the input is past the threshold."""
    t, none, early, lead = d["time"], 0, 0, 0.0
    for st, vin, hi, lo in elements:
        b = d[st] > 0.5
        above, below = d[vin] > hi - tol, d[vin] < lo + tol
        for j in np.nonzero(b[1:] != b[:-1])[0] + 1:
            hit = above if b[j] else below
            if hit[min(int(np.searchsorted(t, t[j] - look)), j - 1):j + 1].any():
                continue
            later = np.nonzero(hit[j + 1:int(np.searchsorted(t, t[j] + ahead, side="right"))])[0]
            if len(later):
                early, lead = early + 1, max(lead, float(t[j + 1 + later[0]] - t[j]))
            else:
                none += 1
    return none, early, lead
