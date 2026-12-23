"""Jeffcott (Laval) rotor with rotating (internal, material) and stationary (external, bearing) damping.

Complex coordinate z = x + i y in the fixed frame. Internal damping acts on the velocity seen
in the rotating frame, z' - i*Omega*z, so

    m z'' + (c_e + c_i) z' + (k - i Omega c_i) z = m eps (Omega^2 - i Omega') e^{i phi}

Characteristic equation: m s^2 + (c_e + c_i) s + k - i Omega c_i = 0.
Viscous internal damping:  threshold Omega_th = w_n (1 + c_e/c_i) = w_n (1 + 2 zeta_e / eta)
                           with c_i = eta k / w_n (loss factor eta at the natural frequency)
Hysteretic internal damping (c_i,eq = eta k / |w - Omega|): unstable for every Omega > w_n
                           if eta > 2 zeta_e, stable at all speeds otherwise (Genta 2005, Crandall 1980).

Outputs (next to this script): jeffcott_threshold.json, jeffcott_runup.npz (used by the animation),
jeffcott_threshold.png.
"""
import json
import pathlib

import numpy as np
from scipy.integrate import solve_ivp

HERE = pathlib.Path(__file__).resolve().parent
MAT = json.loads((HERE.parent / "materials.json").read_text())["materials"]


def eig_viscous(Omega, zeta_e, eta, wn=1.0):
    """Roots of s^2 + (2 zeta_e wn + eta wn) s + wn^2 - i Omega eta wn = 0 (unit mass)."""
    ce, ci, k = 2 * zeta_e * wn, eta * wn, wn**2
    return np.roots([1.0, ce + ci, k - 1j * Omega * ci])


def threshold_viscous(zeta_e, eta):
    return 1.0 + 2.0 * zeta_e / eta


def runup(eta, zeta_e, Omega_max=3.0, ramp=0.0015, eps=1.0, clip=200.0):
    """Unbalanced Jeffcott rotor spun up at constant angular acceleration (nondimensional:
    m = w_n = 1, lengths in units of the mass eccentricity eps). Integration stops if the
    orbit radius exceeds `clip` (a stand-in for the touchdown-bearing clearance)."""
    ce, ci = 2 * zeta_e, eta
    T = Omega_max / ramp

    def rhs(t, y):
        x, yy, vx, vy, phi = y
        Om = min(ramp * t, Omega_max)
        dOm = ramp if ramp * t < Omega_max else 0.0
        z, v = x + 1j * yy, vx + 1j * vy
        f = eps * (Om**2 - 1j * dOm) * np.exp(1j * phi)
        a = f - (ce + ci) * v - (1.0 - 1j * Om * ci) * z
        return [vx, vy, a.real, a.imag, Om]

    def hit(t, y):
        return np.hypot(y[0], y[1]) - clip
    hit.terminal = True

    t_eval = np.linspace(0, T, 6000)
    sol = solve_ivp(rhs, (0, T), [0, 0, 0, 0, 0], t_eval=t_eval, rtol=1e-7, atol=1e-9,
                    max_step=0.2, events=hit)
    return sol


def main():
    out = {"model": "Jeffcott rotor, viscous internal damping c_i = eta*k/w_n, external c_e = 2*zeta_e*m*w_n",
           "threshold_formula": "Omega_th/w_n = 1 + 2*zeta_e/eta (viscous); hysteretic: unstable above w_n iff eta > 2*zeta_e",
           "cases": []}
    bearings = {"passive magnetic / SMB (zeta_e=0.002)": 0.002,
                "lightly damped (zeta_e=0.01)": 0.01,
                "active magnetic (zeta_e=0.05)": 0.05}
    for mname, m in MAT.items():
        for bname, ze in bearings.items():
            th = threshold_viscous(ze, m["eta"])
            # numerical check of the threshold from the eigenvalues: growth rate must change sign at th
            below = eig_viscous(0.999 * th, ze, m["eta"]).real.max()
            above = eig_viscous(1.001 * th, ze, m["eta"]).real.max()
            Om = np.linspace(0.5, th * 1.5, 20000)
            growth = np.array([eig_viscous(o, ze, m["eta"]).real.max() for o in Om])
            cross = Om[np.argmax(growth > 0)] if (growth > 0).any() else None
            assert below < 0 < above, (mname, bname, below, above)
            out["cases"].append({"material": mname, "eta": m["eta"], "bearing": bname, "zeta_e": ze,
                                 "Omega_th_over_wn_formula": th,
                                 "Omega_th_over_wn_eigen": None if cross is None else float(cross),
                                 "hysteretic_unstable_above_wn": bool(m["eta"] > 2 * ze)})
    (HERE / "jeffcott_threshold.json").write_text(json.dumps(out, indent=2) + "\n")
    for c in out["cases"]:
        print(f"{c['material']:24s} eta={c['eta']:<7g} {c['bearing']:38s} "
              f"th={c['Omega_th_over_wn_formula']:9.2f} eig={c['Omega_th_over_wn_eigen']}  hyst_unstable={c['hysteretic_unstable_above_wn']}")

    # run-ups for the animation: steel rotor vs a high-damping (Mn-Cu-class) rotor on lightly damped bearings
    runs = {}
    for key, eta in [("steel_eta3e-4", MAT["AISI 4340 Q&T"]["eta"]), ("MnCu_eta3e-2", MAT["Mn-Cu M2052"]["eta"])]:
        sol = runup(eta, zeta_e=0.01)
        runs[key] = sol
        r = np.hypot(sol.y[0], sol.y[1])
        print(key, "t_end", sol.t[-1], "Omega_end", 0.0015 * sol.t[-1], "max r", r.max(), "status", sol.status)
    np.savez_compressed(HERE / "jeffcott_runup.npz",
                        **{f"{k}_{n}": v for k, s in runs.items() for n, v in
                           [("t", s.t), ("x", s.y[0]), ("y", s.y[1]), ("phi", s.y[4])]},
                        ramp=0.0015, zeta_e=0.01)


if __name__ == "__main__":
    main()
