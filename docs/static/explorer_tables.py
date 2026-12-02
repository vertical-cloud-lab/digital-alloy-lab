"""Precompute the tables behind the network explorer in docs/index.html (#nx).

The explorer runs the synthetic aluminum network in the browser, with the equations of
benchmarks/bofn-paper/bofn_alloy.py at 712d7ea (lines 102 to 128). To say how close a design
is to the best possible, it needs the optimum at each kappa, and the best score among alloys
the CALPHAD screen passes (freezing range f <= F_SAFE = 0.25, policies.py at 712d7ea). Both are
found here, at kappa = 0, 0.01, ..., 1, and printed as the OPT and CEIL arrays the page stores.

The process is tuned analytically for each alloy (atomizer at a*, laser on the dense ridge,
scan speed zero), so the search is over the four composition variables; a full 7-D
differential-evolution search lands on the same optima at kappa = 0, 0.5 and 1.

    pip install numpy scipy
    python docs/static/explorer_tables.py > /tmp/tables.js
"""
import numpy as np
from scipy.optimize import minimize

F_SAFE = 0.25


def sig(z):
    return 1 / (1 + np.exp(-z))


def score(c, k):
    """Objective y and freezing range f for composition c at its tuned process."""
    c1, c2, c3, c4 = np.clip(c, 0, 1)
    s = (1 - np.exp(-(1.4 * c1 + 0.9 * c2 + 1.5 * c1 * c2)) + 0.1 * c3 + 0.3 * c4) / 1.2
    f = 0.65 * c1 + 0.55 * c2 - 0.25 * c1 * c2 + 0.05 * c3 + 0.03 * c4
    g = (0.6 * c3 ** 1.5 + 0.9 * c4 ** 1.2) * (1 + 0.2 * c1) / 1.8
    q = 0.9 + 0.1 * (1 - g)                          # a = a* = 0.3 + 0.45 g
    w = 1 - 0.35 * sig((0.05 + 0.25 * f - 0.85) / 0.05)  # P = 0.05 + 0.25 f, v = 0, so u = 0
    crack = sig((f * (1 - k * 0.85 * g / (g + 0.12)) - 0.38) / 0.05)
    rho = w * q ** 0.3 * (1 - 0.75 * crack)
    B = 0.15 * c1 + 0.1 * c2 + 0.2 * c3 + c4
    return (0.25 + 0.75 * s) * rho - 0.3 * B, f


g1 = np.linspace(0, 1, 31)
GRID = np.array(np.meshgrid(g1, g1, g1, g1, indexing="ij")).reshape(4, -1).T[::3]


def best(k, screened):
    """Best composition at kappa k, optionally only among alloys the screen passes."""
    ys = np.array([score(c, k)[0] if not screened or score(c, k)[1] <= F_SAFE else -9 for c in GRID])
    cons = [{"type": "ineq", "fun": lambda c: F_SAFE - score(c, k)[1]}] if screened else []
    found = None
    for c0 in GRID[np.argsort(ys)[-10:]]:
        r = minimize(lambda c: -score(c, k)[0], c0, bounds=[(0, 1)] * 4, method="SLSQP",
                     constraints=cons, options={"ftol": 1e-12, "maxiter": 500})
        if r.success and (not screened or score(r.x, k)[1] <= F_SAFE + 1e-4) and (found is None or r.fun < found.fun):
            found = r
    return np.clip(found.x, 0, 1), -found.fun


def js(values, digits):
    return "[" + ",".join(("%.*f" % (digits, v)).rstrip("0").rstrip(".") if v else "0" for v in values) + "]"


if __name__ == "__main__":
    kappas = np.round(np.linspace(0, 1, 101), 2)
    opt = [best(k, False) for k in kappas]
    ceil = [best(k, True)[1] for k in kappas]
    assert max(c[3] for c, _ in opt) == 0, "the optimum uses no Sc at any kappa"
    print("var OPT = {")
    for i, name in enumerate(("c1", "c2", "c3")):
        print(f"  {name}: {js([c[i] for c, _ in opt], 3)},")
    print(f"  y: {js([y for _, y in opt], 4)}")
    print("};")
    print(f"var CEIL = {js(ceil, 4)};")
