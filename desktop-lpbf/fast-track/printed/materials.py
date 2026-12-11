"""Materials for the FT-1 printing study (PR 294, 2026-12-11): the metal the parts are drawn in, and the printed
candidates. Every number here is either from the maker's public datasheet (key `src`, see ../printed/README.md
§Sources) or an assumption marked `assumed`, with the range the FEA was run over.

Units: E in MPa, rho in kg/m3, k in W/(m K), T in deg C. `knock(T)` is the short-term modulus at T over the modulus at
23 C (from DMA curves' shape, assumed); `creep10h` is the 10 h creep modulus over the short-term modulus at the
service temperature (assumed, from the polymer family's published creep curves). `alpha1070` is the absorptivity of
the part's surface at 1070 nm (assumed: black or carbon-filled ~0.9, natural or white unfilled ~0.2-0.4, bare
machined aluminium ~0.1-0.15).
"""
from __future__ import annotations

import numpy as np


def _interp(pts):
    T = np.array([p[0] for p in pts], float)
    f = np.array([p[1] for p in pts], float)
    return lambda t: float(np.interp(t, T, f))


MATS = {
    # ---- metal ----
    "6061-T6": dict(process="machined", E_xy=68900, E_z=68900, nu=0.33, rho=2700, k=167, alpha1070=0.15,
                    HDT045=None, Tg=None, knock=_interp([(20, 1.0), (100, 0.97), (200, 0.90)]), creep10h=1.0,
                    src="ASM / MatWeb 6061-T6", color="bare"),
    "AlSi10Mg (DMLS, stress relieved)": dict(process="metal PBF", E_xy=70000, E_z=70000, nu=0.33, rho=2670, k=130,
                    alpha1070=0.3, HDT045=None, Tg=None, knock=_interp([(20, 1.0), (200, 0.88)]), creep10h=1.0,
                    src="EOS AlSi10Mg datasheet (stress relieved ~70 GPa, k 120-180 W/mK)", color="as-built grey"),
    # ---- FDM, desktop-capable (the lab's Bambu Lab H2D: 350 C nozzle, 65 C chamber) ----
    "PA6-CF (FDM)": dict(process="FDM, in-house H2D", E_xy=4430, E_z=2170, nu=0.35, rho=1090, k=0.35, alpha1070=0.9,
                         HDT045=186, Tg=68, knock=_interp([(20, 1.0), (40, 0.85), (60, 0.65), (80, 0.48), (120, 0.40)]),
                         creep10h=0.65, src="Bambu Lab PA6-CF TDS (E 4.43 / 2.17 GPa XY / Z, HDT 186 C, Tg 68 C, "
                         "2.35 % water at saturation); knock and creep assumed", color="black"),
    "PPA-CF (FDM)": dict(process="FDM, in-house H2D", E_xy=11800, E_z=4300, nu=0.35, rho=1250, k=0.4, alpha1070=0.9,
                         HDT045=227, Tg=85, knock=_interp([(20, 1.0), (60, 0.9), (85, 0.6), (100, 0.45), (150, 0.35)]),
                         creep10h=0.75, src="Bambu Lab PPA-CF TDS (E 11.8 / 4.3 GPa, HDT 227 C, Tg 85 C); knock and "
                         "creep assumed", color="black"),
    "PPS-CF (FDM)": dict(process="FDM, in-house H2D", E_xy=8230, E_z=2850, nu=0.35, rho=1260, k=0.4, alpha1070=0.9,
                         HDT045=264, Tg=100, knock=_interp([(20, 1.0), (80, 0.92), (100, 0.6), (150, 0.4)]),
                         creep10h=0.8, src="Bambu Lab PPS-CF TDS (E 8.23 / 2.85 GPa, HDT 264 C, Tg 100 C, 0.05 % "
                         "water); knock and creep assumed", color="black"),
    "PC (FDM)": dict(process="FDM, in-house H2D", E_xy=2110, E_z=1450, nu=0.37, rho=1200, k=0.28, alpha1070=0.25,
                     HDT045=112, Tg=145, knock=_interp([(20, 1.0), (60, 0.95), (100, 0.88), (130, 0.70), (145, 0.30)]),
                     creep10h=0.85, src="Bambu Lab PC TDS (E 2.11 / 1.45 GPa, HDT 112 C at 0.45 MPa, Tg 145 C); "
                     "knock and creep assumed", color="clear or natural"),
    "PETG (FDM)": dict(process="FDM, in-house", E_xy=1810, E_z=1540, nu=0.38, rho=1280, k=0.2, alpha1070=0.25,
                       HDT045=69, Tg=66, knock=_interp([(20, 1.0), (50, 0.9), (60, 0.6), (70, 0.1)]), creep10h=0.7,
                       src="Bambu Lab PETG HF TDS (E 1.81 / 1.54 GPa, HDT 69 C, Tg 66 C); knock assumed", color="any"),
    # ---- FDM, high-temperature printer (service) ----
    "ULTEM 9085 (FDM)": dict(process="FDM, service (Stratasys F900/Fortus)", E_xy=2520, E_z=2410, nu=0.36, rho=1270,
                             k=0.21, alpha1070=0.4, HDT045=178, Tg=177,
                             knock=_interp([(20, 1.0), (80, 0.95), (150, 0.85), (175, 0.5)]), creep10h=0.9,
                             src="Stratasys ULTEM 9085 resin TDS (E 2.52 / 2.41 GPa XZ / ZX, HDT 178 C, Tg 177 C); "
                             "knock and creep assumed", color="tan or black"),
    "ULTEM 1010 (FDM)": dict(process="FDM, service", E_xy=3040, E_z=3000, nu=0.36, rho=1290, k=0.24, alpha1070=0.4,
                             HDT045=217, Tg=209, knock=_interp([(20, 1.0), (150, 0.9), (190, 0.75), (205, 0.4)]),
                             creep10h=0.9, src="Stratasys ULTEM 1010 resin TDS (E 3.04 / 3.00 GPa, HDT 217 C, Tg 209 C, "
                             "k 0.24 W/mK); knock assumed", color="amber"),
    "PEKK (FDM, Antero 800NA)": dict(process="FDM, service", E_xy=2640, E_z=2770, nu=0.38, rho=1280, k=0.30,
                                     alpha1070=0.4, HDT045=158, Tg=156,
                                     knock=_interp([(20, 1.0), (120, 0.9), (150, 0.6), (175, 0.15)]), creep10h=0.85,
                                     src="Stratasys Antero 800NA TDS (E 2.64 / 2.77 GPa, HDT 158 C, Tg 156 C, k 0.30 "
                                     "W/mK); knock assumed", color="natural"),
    # ---- SLA / powder bed polymer (service or a lab SLA printer) ----
    "Rigid 10K (SLA)": dict(process="SLA", E_xy=10000, E_z=10000, nu=0.3, rho=1650, k=0.4, alpha1070=0.3,
                            HDT045=218, Tg=None, knock=_interp([(20, 1.0), (60, 0.85), (100, 0.65), (150, 0.4)]),
                            creep10h=0.75, src="Formlabs Rigid 10K TDS (E 10 GPa, HDT 218 / 110 C at 0.45 / 1.82 MPa); "
                            "density, knock and creep assumed", color="white"),
    "PA12 (MJF)": dict(process="MJF, service", E_xy=1700, E_z=1800, nu=0.4, rho=1010, k=0.3, alpha1070=0.9,
                       HDT045=175, Tg=55, knock=_interp([(20, 1.0), (40, 0.8), (60, 0.55), (80, 0.42), (120, 0.35)]),
                       creep10h=0.6, src="HP 3D HR PA12 TDS (E 1.7 / 1.8 GPa, HDT 175 / 95 C); Tg, knock and creep "
                       "assumed", color="grey or dyed black"),
}

# where each grade could be printed, for the time-and-cost table
IN_HOUSE = {"PA6-CF (FDM)", "PPA-CF (FDM)", "PPS-CF (FDM)", "PC (FDM)", "PETG (FDM)"}


def ortho(mat, T=23.0, creep=False, build_axis=3):
    """Engineering constants for CalculiX (*ELASTIC, TYPE=ENGINEERING CONSTANTS), with local axis 3 the build
    direction. Transversely isotropic: E1 = E2 = E_xy, E3 = E_z. Knocked down for temperature and, if creep, for a
    10 h load."""
    m = MATS[mat]
    f = m["knock"](T) * (m["creep10h"] if creep else 1.0)
    E1 = E2 = m["E_xy"] * f
    E3 = m["E_z"] * f
    nu = m["nu"]
    G12 = E1 / (2 * (1 + nu))
    G13 = G23 = min(E1, E3) / (2 * (1 + nu))
    return dict(E1=E1, E2=E2, E3=E3, nu12=nu, nu13=nu, nu23=nu, G12=G12, G13=G13, G23=G23, rho=m["rho"])
