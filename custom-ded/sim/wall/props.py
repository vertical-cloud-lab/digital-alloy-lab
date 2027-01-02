"""Thermal and mechanical properties for the wall distortion model (issue 469).

Thermal properties (k(T), c(T), density, solidus, liquidus, latent heat) are the same values and sources as
the melt-pool worker's ``../meltpool/materials.py`` (frozen copy, so this folder runs on its own);
``check_against_meltpool()`` compares the two when that file is present.

Mechanical properties are new here. Room-temperature values come from the Copper Development Association
(CDA) / Concast datasheets named next to each number; the temperature dependence of E and the yield strength
is an ESTIMATE (a generic hot-strength curve for copper alloys in homologous temperature, see ``_yield_frac``),
because no open source tabulates E(T) and yield(T) for C71500 or C95800 up to the solidus.

Units: SI (K for temperatures in the thermal functions, deg C where the name says _C).
"""
from __future__ import annotations

import importlib.util
import os
from dataclasses import dataclass

import numpy as np

L0 = 2.44e-8  # Lorenz number, W Ohm / K^2
IACS_RHO = 1.7241e-8  # Ohm m at 100 % IACS


def wf_k(T, iacs_pct, tcr, k_lat):
    """Wiedemann-Franz conductivity (W/m K), as in ../meltpool/materials.py (estimate above the data)."""
    rho0 = IACS_RHO * 100.0 / iacs_pct
    T = np.asarray(T, float)
    return L0 * T / (rho0 * (1.0 + tcr * (T - 293.0))) + k_lat


_T_a = np.linspace(293, 1550, 30)
_T_cu = np.array([293, 400, 500, 600, 800, 1000, 1200, 1358.0])


@dataclass
class Mat:
    key: str
    name: str
    Ts: float  # solidus, K
    Tl: float  # liquidus, K
    rho: float  # kg/m3
    L: float  # J/kg
    kT: tuple  # (T K, k W/m K), solid branch
    k_liq: float
    cT: tuple  # (T K, c J/kg K), solid branch
    c_liq: float
    # mechanical, room temperature
    E0: float  # Pa
    nu: float
    alpha0: float  # mean CTE 20-300 C, 1/K
    sy0: float  # yield strength, Pa
    H_frac: float  # linear hardening modulus / E0 (estimate)
    eps_rad: float  # total hemispherical emissivity of the deposit (estimate)
    src: str = ""

    # ---- thermal ----
    def k(self, T):
        T = np.asarray(T, float)
        ks = np.interp(T, *self.kT)
        fl = np.clip((T - self.Ts) / max(self.Tl - self.Ts, 1e-9), 0.0, 1.0)
        kts = np.interp(self.Ts, *self.kT)
        return np.where(T < self.Ts, ks, (1 - fl) * kts + fl * self.k_liq)

    def c(self, T):
        T = np.asarray(T, float)
        return np.where(T < self.Tl, np.interp(T, *self.cT), self.c_liq)

    def _h_table(self):
        if not hasattr(self, "_HT"):
            Tg = np.linspace(250.0, 3500.0, 3251)
            cg = self.c(Tg)
            # latent heat spread over a mushy range of at least 20 K (pure Cu melts congruently)
            lo, hi = self.Ts, max(self.Tl, self.Ts + 20.0)
            lat = np.clip((Tg - lo) / (hi - lo), 0.0, 1.0) * self.L
            sens = np.concatenate([[0.0], np.cumsum(0.5 * (cg[1:] + cg[:-1]) * np.diff(Tg))])
            self._HT = (Tg, sens + lat)
        return self._HT

    def H(self, T):
        """Specific enthalpy (J/kg) relative to 250 K, including latent heat."""
        Tg, Hg = self._h_table()
        return np.interp(T, Tg, Hg)

    def T_of_H(self, H):
        Tg, Hg = self._h_table()
        return np.interp(H, Hg, Tg)

    def c_app(self, T):
        """dH/dT (apparent heat capacity), J/kg K."""
        Tg, Hg = self._h_table()
        dH = np.gradient(Hg, Tg)
        return np.interp(T, Tg, dH)

    # ---- mechanical (T in deg C) ----
    def Tsol_C(self):
        return self.Ts - 273.15

    def E(self, T_C):
        """Young's modulus: linear fall to 55 % of E0 at the solidus (estimate), 2 % floor when molten."""
        th = np.clip((np.asarray(T_C, float) - 20.0) / (self.Tsol_C() - 20.0), 0.0, None)
        e = self.E0 * (1.0 - 0.45 * np.clip(th, 0.0, 1.0))
        return np.where(th >= 1.0, 0.02 * self.E0, e)

    def sy(self, T_C):
        th = np.clip((np.asarray(T_C, float) - 20.0) / (self.Tsol_C() - 20.0), 0.0, 1.0)
        return np.maximum(self.sy0 * _yield_frac(th), 1.0e6)

    def eps_th(self, T_C):
        """Thermal strain from 20 C: instantaneous CTE rising linearly to 1.5 alpha0 at the solidus (estimate)."""
        d = np.asarray(T_C, float) - 20.0
        D = self.Tsol_C() - 20.0
        dc = np.minimum(d, D)
        e = self.alpha0 * (dc + 0.25 * dc ** 2 / D)
        # above the solidus no further strain accumulates in the solid skeleton (the element is reset anyway)
        return e


# Generic hot-strength curve of copper alloys vs homologous temperature theta = (T-20)/(Tsol-20) (ESTIMATE):
# about 90 % retained at theta 0.3, 60 % at 0.5, 25 % at 0.7, 8 % at 0.85, 2 % at the solidus.
_TH = np.array([0.0, 0.3, 0.5, 0.7, 0.85, 1.0])
_SF = np.array([1.0, 0.9, 0.6, 0.25, 0.08, 0.02])


def _yield_frac(theta):
    return np.interp(theta, _TH, _SF)


MATS: dict[str, Mat] = {}

# Pure Cu: thermal as ../meltpool/materials.py (Ho, Powell & Liley 1972; NIST WebBook).
# Mechanical: C10200 E = 17,000 ksi (117 GPa), CTE 9.8 uin/in/F at 68-572 F (17.6e-6/K), annealed (O60)
# yield 10 ksi (69 MPa): CDA, https://alloys.copper.org/alloy/C10200. nu 0.34 (estimate, handbook value).
MATS["Cu"] = Mat(
    key="Cu", name="Pure Cu (C10200)", Ts=1352.8, Tl=1362.8, rho=8960.0, L=208.7e3,
    kT=(_T_cu, np.array([401, 393, 386, 379, 366, 352, 339, 330.0])), k_liq=165.0,
    cT=(_T_cu, np.array([385, 397, 408, 417, 433, 451, 473, 492.0])), c_liq=517.0,
    E0=117e9, nu=0.34, alpha0=17.6e-6, sy0=69e6, H_frac=0.01, eps_rad=0.3,
    src="CDA C10200; thermal: ../meltpool/materials.py")

# CuNi 70/30 (C71500): thermal as ../meltpool/materials.py (CDA; Wiedemann-Franz k(T)).
# Mechanical: E = 22,000 ksi (152 GPa), CTE 9.0 uin/in/F at 68-572 F (16.2e-6/K): CDA,
# https://alloys.copper.org/alloy/C71500; annealed yield 20 ksi (138 MPa) typical for annealed strip/tube
# (same CDA page lists 18-20 ksi for annealed tempers; estimate within that range).
MATS["CuNi70"] = Mat(
    key="CuNi70", name="CuNi 70/30 (C71500)", Ts=1443.0, Tl=1513.0, rho=8940.0, L=235.4e3,
    kT=(_T_a, wf_k(_T_a, 4.6, 1.5e-4, 10.0)), k_liq=70.0,
    cT=(np.array([293, 600, 900, 1200, 1513.0]), np.array([377, 425, 460, 500, 530.0])), c_liq=550.0,
    E0=152e9, nu=0.33, alpha0=16.2e-6, sy0=138e6, H_frac=0.01, eps_rad=0.4,
    src="CDA C71500; thermal: ../meltpool/materials.py")

# NAB (C95800): thermal as ../meltpool/materials.py (CDA/Concast; DKI CuAl10Fe5Ni5-C measured k to 400 C).
# Mechanical: E = 16,500 ksi (114 GPa), CTE 9.0 uin/in/F at 68-572 F (16.2e-6/K), typical yield 38 ksi
# (262 MPa) as cast: Concast, https://www.concast.com/c95800.php. As-deposited laser-DED NAB is stronger
# (YS about 455-650 MPa, Fraunhofer IPK via the PR 245 survey); 262 MPa is the base case here.
MATS["NAB"] = Mat(
    key="NAB", name="NAB (C95800)", Ts=1316.0, Tl=1333.0, rho=7640.0, L=230.0e3,
    kT=(_T_a, wf_k(_T_a, 8.02, 4.65e-4, 17.0)), k_liq=75.0,
    cT=(np.array([293, 600, 900, 1200, 1333.0]), np.array([440, 470, 505, 540, 560.0])), c_liq=580.0,
    E0=114e9, nu=0.32, alpha0=16.2e-6, sy0=262e6, H_frac=0.01, eps_rad=0.4,
    src="Concast C95800; thermal: ../meltpool/materials.py")

ORDER = ["NAB", "CuNi70", "Cu"]


def check_against_meltpool():
    """Compare k, c and the melting range with ../meltpool/materials.py if that module exists."""
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "..", "meltpool", "materials.py")
    if not os.path.exists(path):
        return "../meltpool/materials.py not present; frozen copy used"
    spec = importlib.util.spec_from_file_location("mp_materials", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    out = []
    for key in ORDER:
        a, b = mod.ALLOYS[key], MATS[key]
        T = np.array([300.0, 800.0, 1200.0])
        dk = np.max(np.abs(a.k(T) - b.k(T)) / a.k(T))
        dc = np.max(np.abs(a.c(T) - b.c(T)) / a.c(T))
        out.append(f"{key}: max |dk|/k {dk:.1e}, |dc|/c {dc:.1e}, Ts {a.Ts - b.Ts:+.1f} K, Tl {a.Tl - b.Tl:+.1f} K")
    return "; ".join(out)


if __name__ == "__main__":
    for key in ORDER:
        m = MATS[key]
        print(f"{m.name:22s} k(300K)={float(m.k(300)):6.1f} k(Ts)={float(m.k(m.Ts - 1)):6.1f} "
              f"E0={m.E0 / 1e9:.0f} GPa sy0={m.sy0 / 1e6:.0f} MPa eps_th(Tsol)={float(m.eps_th(m.Tsol_C())):.4f} "
              f"H(Tl+50)-H(293)={(m.H(m.Tl + 50) - m.H(293)) / 1e3:.0f} kJ/kg")
    print(check_against_meltpool())
