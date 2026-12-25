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
