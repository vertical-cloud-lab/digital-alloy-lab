"""Thermophysical and optical inputs for the copper DED melt-pool model (issue 469).

Every value carries a source tag; the sources are listed in README.md (section "Inputs")
and in ../../survey/physics.md. Values marked "estimate" are this model's assumptions.

Temperatures are in K, conductivity W/m K, specific heat J/kg K, density kg/m^3,
latent heat J/kg.

Conductivity of the dilute/concentrated alloys (CuNi, NAB) is not tabulated to the melting
range in any open source we found, so k(T) is built from the Wiedemann-Franz law,
k = L0 T / rho_e(T) + k_lattice, with rho_e(T) = rho_e(293 K) (1 + TCR (T - 293)).
rho_e(293 K) comes from the alloy's %IACS (Copper Development Association datasheets);
the TCR values are estimates (see README). At 293 K this reproduces the datasheet k
within about 10%. For pure Cu, CuCrZr and the Al alloys, tabulated data are used.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

L0 = 2.44e-8  # Sommerfeld value of the Lorenz number, W Ohm / K^2
IACS_RHO = 1.7241e-8  # Ohm m at 100 % IACS


def wf_k(T, iacs_pct, tcr, k_lat, rho_liq=None, Tl=None):
    """Wiedemann-Franz conductivity (W/m K) for an alloy, solid branch (estimate)."""
    rho0 = IACS_RHO * 100.0 / iacs_pct
    rho = rho0 * (1.0 + tcr * (np.asarray(T, float) - 293.0))
    return L0 * np.asarray(T, float) / rho + k_lat


@dataclass
class Alloy:
    name: str
    key: str
    Ts: float  # solidus, K
    Tl: float  # liquidus, K
    Tb: float  # boiling point of the matrix element, K
    rho: float  # solid density at room temperature
    L: float  # latent heat of fusion
    kT: tuple  # (T array, k array) solid branch up to Tl
    k_liq: float  # liquid conductivity near the liquidus
    cT: tuple  # (T array, c array) solid branch
    c_liq: float
    # absorptance: {source: ((start polished, start oxidized), (pool low, base, high))}
    A: dict = field(default_factory=dict)
    note: str = ""

    # --- property functions -------------------------------------------------
    def k(self, T):
        T = np.asarray(T, float)
        ks = np.interp(T, *self.kT)
        # linear blend through the mushy range to the liquid value
        fl = np.clip((T - self.Ts) / max(self.Tl - self.Ts, 1e-9), 0.0, 1.0)
        return np.where(T < self.Ts, ks, (1 - fl) * np.interp(self.Ts, *self.kT) + fl * self.k_liq)

    def c(self, T):
        T = np.asarray(T, float)
        return np.where(T < self.Tl, np.interp(T, *self.cT), self.c_liq)

    def sensible_h(self, T, T0=293.0, n=200):
        """Specific sensible enthalpy (J/kg) from T0 to T (solid branch extended)."""
        Ts = np.linspace(T0, T, n)
        return np.trapezoid(self.c(Ts), Ts)

    def k_avg(self, T0, T1=None, n=400):
        """Kirchhoff (integral) average of the solid-branch conductivity over [T0, T1]."""
        T1 = self.Tl if T1 is None else T1
        Ts = np.linspace(T0, T1, n)
        return np.trapezoid(np.interp(Ts, *self.kT), Ts) / (T1 - T0)

    def c_avg(self, T0, T1=None):
        T1 = self.Tl if T1 is None else T1
        return self.sensible_h(T1, T0) / (T1 - T0)

    def alpha_avg(self, T0, T1=None):
        return self.k_avg(T0, T1) / (self.rho * self.c_avg(T0, T1))

    def melt_enthalpy(self, T0):
        """J/kg to take powder from T0 to fully liquid at the liquidus."""
        return self.sensible_h(self.Tl, T0) + self.L


# ---------------------------------------------------------------------------
# Tabulated data
# ---------------------------------------------------------------------------
# Pure Cu: k from Ho, Powell & Liley, J. Phys. Chem. Ref. Data 1 (1972) 279,
# doi:10.1063/1.3253100 (recommended values); liquid ~165 W/m K near Tm (same source /
# Wiedemann-Franz with liquid resistivity ~21 uOhm cm). c from NIST-JANAF / NIST WebBook
# Shomate fit for Cu (https://webbook.nist.gov/cgi/cbook.cgi?ID=C7440508&Mask=2).
# Tm = 1357.77 K (ITS-90 fixed point); L = 13.26 kJ/mol = 208.7 kJ/kg (NIST WebBook).
_T_cu = np.array([293, 400, 500, 600, 800, 1000, 1200, 1358.0])
_k_cu = np.array([401, 393, 386, 379, 366, 352, 339, 330.0])
_c_cu = np.array([385, 397, 408, 417, 433, 451, 473, 492.0])

# CuCrZr (CuCr1Zr, aged): k 310-330 / 315 / 324 / 333 / 336 W/m K at 20 / 100 / 200 / 300 / 400 C
# (Deutsches Kupferinstitut datasheet, https://kupfer.de/wp-content/uploads/2019/11/CuCr1Zr.pdf);
# above 400 C precipitates redissolve toward the solution-annealed state (170 W/m K at 20 C,
# same datasheet), so k is taken to fall to ~255 W/m K at the solidus (estimate, Wiedemann-Franz).
_T_crz = np.array([293, 373, 473, 573, 673, 800, 1000, 1200, 1343.0])
_k_cucrzr = np.array([320, 315, 324, 333, 336, 325, 300, 275, 255.0])

# Alloy solid-branch temperature grid for Wiedemann-Franz curves
_T_a = np.linspace(293, 1550, 30)

ALLOYS: dict[str, Alloy] = {}


def _add(a: Alloy):
    ALLOYS[a.key] = a


# Absorptance per laser source: ((start: polished solid, oxidized/rough solid),
#                                 (pool: low, base, high = powder-assisted)).
# Anchors (physics.md): polished Cu 2.7 % / 41 % / 46 % at 1070 / 515 / 450 nm (Johnson & Christy
# 1972 optical constants, doi:10.1103/PhysRevB.6.4370); bulk Cu 4.0 / 54.5 / 65.2 % (Spisz et al. 1969,
# NASA TN D-5353); molten Cu ~15 % at 1070 nm (Helm et al. 2020, doi:10.1007/s40194-020-00849-8);
# Cu powder 27-32 % at 1064 nm and 72-77 % at 515 nm (Gruber et al. 2021, doi:10.3390/ma14133642;
# Jadhav et al. 2019, doi:10.3390/ma12152469); polished Al 5.0 / 8.2 / 7.8 % (Rakic 1995,
# doi:10.1364/AO.34.004755); polished Ni 22 / 38 / 43 % (Johnson & Christy 1974,
# doi:10.1103/PhysRevB.9.5056). CuNi, NAB and CuCrZr values are estimates between these anchors.
# Arc thermal efficiency (low, base, high): GTAW ~0.67 and PAW ~0.47 (DuPont & Marder 1995,
# Weld. J. 74, 406s), TWI/EN 1011-1 factors 0.6 for TIG and plasma; no absorptance switching.
ARC_ETA = {"GTAW": (0.60, 0.67, 0.80), "PTA": (0.47, 0.55, 0.65)}

_add(Alloy(
    name="Pure Cu (C10100/C10200)", key="Cu",
    Ts=1352.8, Tl=1362.8, Tb=2835.0, rho=8960.0, L=208.7e3,
    kT=(_T_cu, _k_cu), k_liq=165.0, cT=(_T_cu, _c_cu), c_liq=517.0,
    A={"IR1070": ((0.03, 0.10), (0.10, 0.15, 0.30)), "G515": ((0.41, 0.55), (0.40, 0.45, 0.70)),
       "B450": ((0.46, 0.65), (0.45, 0.55, 0.75))},
    note="Tm 1357.8 K spread +-5 K for the enthalpy solver",
))

_add(Alloy(
    name="CuCrZr (C18150)", key="CuCrZr",
    Ts=1343.0, Tl=1353.0, Tb=2835.0, rho=8890.0, L=208.7e3,
    kT=(_T_crz, _k_cucrzr), k_liq=160.0, cT=(_T_cu, _c_cu), c_liq=517.0,
    A={"IR1070": ((0.035, 0.10), (0.12, 0.17, 0.32)), "G515": ((0.41, 0.55), (0.40, 0.45, 0.70)),
       "B450": ((0.46, 0.65), (0.45, 0.55, 0.75))},
))

# CuNi 90/10 (C70600): solidus 1100 C, liquidus 1145-1150 C, density 8.9-8.94 g/cm3, c 377-380 J/kg K,
# k 40-45 (CDA) or 50.2 (DKI) W/m K at 20 C; resistivity 19 -> 22 uOhm cm from 20 -> 200 C
# (DKI CuNi10Fe1Mn datasheet, https://kupfer.de/wp-content/uploads/2019/11/CuNi10Fe1Mn.pdf), i.e. TCR
# 8.8e-4 /K, used with Wiedemann-Franz for k(T): about 48 W/m K at 20 C rising to ~100 at the solidus.
_add(Alloy(
    name="CuNi 90/10 (C70600)", key="CuNi90",
    Ts=1373.0, Tl=1423.0, Tb=2835.0, rho=8940.0, L=217.6e3,
    kT=(_T_a, wf_k(_T_a, 9.07, 8.8e-4, 10.0)), k_liq=95.0,
    cT=(np.array([293, 600, 900, 1200, 1423.0]), np.array([377, 420, 455, 490, 510.0])), c_liq=530.0,
    A={"IR1070": ((0.06, 0.15), (0.12, 0.20, 0.35)), "G515": ((0.38, 0.50), (0.35, 0.40, 0.60)),
       "B450": ((0.42, 0.55), (0.40, 0.45, 0.65))},
))

# CuNi 70/30 (C71500): 4.6-5.1 % IACS, k 29 W/m K at 20 C, solidus 1170 C, liquidus 1240 C,
# density 8.94-8.95 g/cm3, c 377 J/kg K (CDA, https://alloys.copper.org/alloy/C71500). TCR 1.5e-4 /K is an
# estimate (Cu-Ni resistance alloys have small TCRs; constantan ~8e-6 /K), so k rises roughly with T.
_add(Alloy(
    name="CuNi 70/30 (C71500)", key="CuNi70",
    Ts=1443.0, Tl=1513.0, Tb=2835.0, rho=8940.0, L=235.4e3,
    kT=(_T_a, wf_k(_T_a, 4.6, 1.5e-4, 10.0)), k_liq=70.0,
    cT=(np.array([293, 600, 900, 1200, 1513.0]), np.array([377, 425, 460, 500, 530.0])), c_liq=550.0,
    A={"IR1070": ((0.085, 0.20), (0.15, 0.22, 0.38)), "G515": ((0.38, 0.50), (0.35, 0.40, 0.60)),
       "B450": ((0.42, 0.55), (0.40, 0.45, 0.65))},
))

# NAB: C95800 solidus 1043 C, liquidus 1060 C, density 7.64 g/cm3, c 440 J/kg K, k 36 W/m K at 20 C
# (CDA values via https://www.concast.com/c95800.php). The DKI CuAl10Fe5Ni5-C datasheet
# (https://kupfer.de/wp-content/uploads/2019/11/CuAl10Fe5Ni5-C.pdf) gives a MEASURED rise
# 51 / 59 / 66 / 73 / 80 W/m K at 20 / 100 / 200 / 300 / 400 C and resistivity 21.5 -> 23.3 uOhm cm
# (20 -> 200 C, TCR 4.65e-4 /K). We follow DKI (Wiedemann-Franz fit, lattice term 17 W/m K, which
# reproduces 80 W/m K at 400 C) because it is the only k(T) curve; it gives ~118 W/m K at the solidus.
_add(Alloy(
    name="NAB (C95800)", key="NAB",
    Ts=1316.0, Tl=1333.0, Tb=2835.0, rho=7640.0, L=230.0e3,
    kT=(_T_a, wf_k(_T_a, 8.02, 4.65e-4, 17.0)), k_liq=75.0,
    cT=(np.array([293, 600, 900, 1200, 1333.0]), np.array([440, 470, 505, 540, 560.0])), c_liq=580.0,
    A={"IR1070": ((0.05, 0.15), (0.12, 0.18, 0.33)), "G515": ((0.38, 0.50), (0.35, 0.40, 0.60)),
       "B450": ((0.42, 0.55), (0.40, 0.45, 0.65))},
))

# AlSi10Mg: k 160-165 W/m K stress-relieved, 155-165 T6, 100-110 as built (EOS AlSi10Mg datasheet 01/2022);
# 150 W/m K is used for a DED deposit (estimate). Solidus/liquidus 557/596 C, L 423 kJ/kg: estimates.
# Liquid: pure-Al proxy k 89 W/m K, c 1127 J/kg K (Leitner et al. 2017, doi:10.1007/s11661-017-4053-6).
_T_al = np.array([293, 400, 500, 600, 700, 800, 869.0])
_add(Alloy(
    name="AlSi10Mg", key="AlSi10Mg",
    Ts=830.0, Tl=869.0, Tb=2743.0, rho=2670.0, L=423.0e3,
    kT=(_T_al, np.array([150, 155, 158, 160, 160, 158, 155.0])), k_liq=90.0,
    cT=(_T_al, np.array([900, 950, 990, 1030, 1070, 1110, 1130.0])), c_liq=1180.0,
    A={"IR1070": ((0.05, 0.10), (0.08, 0.12, 0.25)), "G515": ((0.08, 0.14), (0.08, 0.12, 0.25)),
       "B450": ((0.08, 0.14), (0.08, 0.12, 0.25))},
))

# Al 6061: k ~155-167 W/m K at 300 K (NIST cryogenic 6061-T6 fit; ASM), rising slowly with T (estimate);
# solidus/liquidus 582/652 C and L 389 kJ/kg are handbook values we could not re-check (estimate).
_T_61 = np.array([293, 400, 500, 600, 700, 800, 925.0])
_add(Alloy(
    name="Al 6061", key="Al6061",
    Ts=855.0, Tl=925.0, Tb=2743.0, rho=2700.0, L=389.0e3,
    kT=(_T_61, np.array([167, 177, 184, 190, 193, 195, 190.0])), k_liq=90.0,
    cT=(_T_61, np.array([896, 950, 990, 1030, 1070, 1110, 1150.0])), c_liq=1170.0,
    A={"IR1070": ((0.05, 0.10), (0.08, 0.12, 0.25)), "G515": ((0.08, 0.14), (0.08, 0.12, 0.25)),
       "B450": ((0.08, 0.14), (0.08, 0.12, 0.25))},
))

ORDER = ["Cu", "CuCrZr", "CuNi90", "CuNi70", "NAB", "AlSi10Mg", "Al6061"]


# ---------------------------------------------------------------------------
# Heat sources
# ---------------------------------------------------------------------------
@dataclass
class Source:
    key: str
    label: str
    kind: str  # "laser" or "arc"
    sigma: float  # Gaussian standard deviation of the heat flux, m (1/e^2 radius = 2 sigma)
    track_w: float  # target bead width, m
    layer_h: float  # layer height, m
    wall_t: float  # thin-wall thickness, m
    powers: tuple  # machine power levels to tabulate, W


SOURCES = {
    "IR1070": Source("IR1070", "IR fiber laser 1070 nm", "laser", 0.25e-3, 1.0e-3, 0.5e-3, 1.0e-3,
                     (500, 1000, 1500, 2000)),
    "G515": Source("G515", "Green laser 515 nm", "laser", 0.25e-3, 1.0e-3, 0.5e-3, 1.0e-3,
                   (500, 1000, 2000)),
    "B450": Source("B450", "Blue diode laser 450 nm", "laser", 0.25e-3, 1.0e-3, 0.5e-3, 1.0e-3,
                   (200, 500, 1000)),
    "GTAW": Source("GTAW", "GTAW arc", "arc", 1.5e-3, 4.0e-3, 1.5e-3, 4.0e-3, (1000, 2000, 4000)),
    "PTA": Source("PTA", "PTA arc", "arc", 1.0e-3, 4.0e-3, 1.5e-3, 4.0e-3, (1000, 2000, 4000)),
}


def coupling(alloy: Alloy, src: Source):
    """((start_polished, start_oxidized), (pool_low, pool_base, pool_high)) coupling fractions."""
    if src.kind == "arc":
        lo, base, hi = ARC_ETA[src.key]
        return (lo, hi), (lo, base, hi)
    return alloy.A[src.key]


if __name__ == "__main__":
    for key in ORDER:
        a = ALLOYS[key]
        print(f"{a.name:26s} k(293)={float(a.k(293)):6.1f} k(Ts)={float(a.k(a.Ts - 1)):6.1f} "
              f"k_avg(293..Tl)={a.k_avg(293):6.1f} alpha_avg={a.alpha_avg(293) * 1e6:6.1f} mm2/s "
              f"melt h={a.melt_enthalpy(293) / 1e3:6.0f} kJ/kg")
